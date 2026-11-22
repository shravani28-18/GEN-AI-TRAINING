
import hashlib
import json
from pathlib import Path
from time import perf_counter

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from app.cache import response_cache
from app.graph import run_graph
from app.llm import generate_response
from app.monitoring import request_monitor
from app.rag import answer_question
from app.smart_search import search_records
from app.vectorstore import search_similar

# Project folder path
BASE_DIR = Path(__file__).resolve().parent.parent

# PashuSeva records file
DATA_FILE = BASE_DIR / "data" / "records.json"


# Create FastAPI application
app = FastAPI(
    title="PashuSeva API",
    description="Smart Animal Care Information API",
    version="1.0.0"
)



@app.middleware("http")
async def monitor_requests(request: Request, call_next):
    start_time = perf_counter()
    status_code = 500

    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    finally:
        latency_ms = (perf_counter() - start_time) * 1000
        request_monitor.record_request(status_code, latency_ms)

# Load records from JSON
def load_data():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


# Health Check API
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "PashuSeva API is running"
    }


# Get all records with limit
@app.get("/records")
def get_all_records(limit: int = 10):
    records = load_data()

    if limit < 1:
        raise HTTPException(
            status_code=400,
            detail="Limit must be at least 1"
        )

    return records[:limit]


# Get one record by ID
@app.get("/records/{record_id}")
def get_record(record_id: int):
    records = load_data()

    if record_id < 1 or record_id > len(records):
        raise HTTPException(
            status_code=404,
            detail="Record not found"
        )

    return records[record_id - 1]


# Smart Search API
@app.get("/search")
def search_api(q: str):
    results = search_records(q)

    return {
        "query": q,
        "total_results": len(results),
        "results": results
    }


# Semantic Search API
@app.get("/search/semantic")
def semantic_search_api(q: str, top_k: int = 5):

    query = q.strip()

    if not query:
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty"
        )

    if top_k < 1 or top_k > 20:
        raise HTTPException(
            status_code=400,
            detail="top_k must be between 1 and 20"
        )

    try:
        results = search_similar(query, top_k)

        return {
            "query": query,
            "total_results": len(results),
            "results": results
        }

    except Exception:  # noqa: BLE001
        raise HTTPException(
            status_code=500,
            detail="Semantic search failed. Please try again later."
        )


# Question Request Model
class QuestionRequest(BaseModel):
    question: str = Field(max_length=1000)


# Chat Request Model
class ChatRequest(BaseModel):
    question: str = Field(max_length=1000)

class AgentRequest(BaseModel):
    question: str = Field(max_length=1000)
    animal_profile: dict | None = None
    approved: bool = False
    thread_id: str = "pashuseva-user"
# Chat Response Model
class ChatResponse(BaseModel):
    answer: str
    confidence: str
    follow_up: str | None = None


# Ask a Question API
@app.post("/questions")
def ask_question(request: QuestionRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    results = search_records(question)

    if not results:
        return {
            "question": question,
            "answer": "No matching information found.",
            "results": []
        }

    return {
        "question": question,
        "answer": results[0]["recommendation"],
        "quantity_or_schedule": results[0]["quantity_or_schedule"],
        "source": results[0]["source_doc"],
        "results": results
    }


# Chat API
@app.post("/chat", response_model=ChatResponse)
def chat_api(request: ChatRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    # Search relevant PashuSeva records
    results = search_records(question)

    # If no relevant records are found
    if not results:
        return ChatResponse(
            answer=(
                "Sorry, this information is currently not available "
                "in PashuSeva records. Please consult a qualified "
                "veterinarian for animal health concerns."
            ),
            confidence="low",
            follow_up="Would you like to ask about animal feeding?"
        )

    # Prepare context from search results
    context = "\n\n".join([
        f"Topic: {record['topic']}\n"
        f"Animal: {record['animal_type']}\n"
        f"Recommendation: {record['recommendation']}\n"
        f"Quantity or Schedule: {record['quantity_or_schedule']}\n"
        f"Source: {record['source_doc']}"
        for record in results
    ])

    # Load system prompt
    system_prompt = (BASE_DIR / "prompts" / "system.txt").read_text(
        encoding="utf-8"
    )

    # Load task prompt
    task_prompt = (BASE_DIR / "prompts" / "task1.txt").read_text(
        encoding="utf-8"
    )

    # Prepare final prompt
    prompt = (
        system_prompt
        + "\n\n"
        + task_prompt.format(
            question=question,
            context=context
        )
    )

    # Generate answer using Gemini
    response = generate_response(prompt)

    # Parse Gemini JSON response
    try:
        data = json.loads(response)

        return ChatResponse(
            answer=data["answer"],
            confidence=data["confidence"],
            follow_up=data.get("follow_up")
        )

    except (json.JSONDecodeError, KeyError, TypeError):
        return ChatResponse(
            answer=response,
            confidence="low",
            follow_up="Would you like to ask another animal care question?"
        )

@app.post("/ask")
def ask_api(request: QuestionRequest):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:
        cache_key = hashlib.sha256(
            question.casefold().encode("utf-8")
        ).hexdigest()

        cached_result = response_cache.get(cache_key)

        if cached_result is not None:
            print("RAG response cache hit")
            return json.loads(cached_result)

        result = answer_question(question)

        response_data = {
            "question": question,
            **result
        }

        response_cache.set(
            cache_key,
            json.dumps(response_data, ensure_ascii=False)
        )

        return response_data

    except Exception:  # noqa: BLE001
        print("RAG request failed")
        raise HTTPException(
            status_code=500,
            detail="Unable to generate an answer. Please try again."
        )


# LangGraph Agent API
@app.post("/agent")
def agent_api(request: AgentRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:
        result = run_graph(
            question=question,
            animal_profile=request.animal_profile,
            approved=request.approved,
            thread_id=request.thread_id
        )

        return {
            "question": question,
            "answer": result.get("answer", ""),
            "tool": result.get("tool"),
            "tool_result": result.get("tool_result"),
            "approval_required": result.get("tool") == "approval_required"
        }

    except Exception as error:  # noqa: BLE001
        print(f"Agent error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Agent failed. Please try again."
        )




# API Monitoring Metrics
@app.get("/metrics")
def get_metrics():
    return {
        "api_requests": request_monitor.stats(),
        "cache": response_cache.stats()
    }
