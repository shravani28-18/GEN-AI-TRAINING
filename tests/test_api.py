from fastapi.testclient import TestClient

from app import rag
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_ask_endpoint_with_fake_llm(monkeypatch):
    fake_results = [
        {
            "text": "Feed dry and green fodder daily.",
            "metadata": {
                "source": "NDDB Handbook",
                "page": 5,
            },
        }
    ]

    monkeypatch.setattr(
        rag,
        "search_similar",
        lambda query, top_k: fake_results,
    )

    monkeypatch.setattr(
        rag,
        "generate_response",
        lambda prompt: "Feed dry and green fodder daily.",
    )

    response = client.post(
        "/ask",
        json={"question": "How should I feed dairy animals?"},
    )

    assert response.status_code == 200
    assert "answer" in response.json()
    assert "citations" in response.json()


def test_ask_endpoint_rejects_empty_question():
    response = client.post(
        "/ask",
        json={"question": "   "},
    )

    assert response.status_code == 400

def test_ask_endpoint_returns_cached_response(monkeypatch):
    from app import main

    main.response_cache.clear()

    call_count = 0

    def fake_answer_question(question):
        nonlocal call_count
        call_count += 1

        return {
            "answer": "Give dry and green fodder.",
            "citations": [
                {"source": "NDDB Handbook", "page": 5}
            ],
        }

    monkeypatch.setattr(
        main,
        "answer_question",
        fake_answer_question,
    )

    question = "How should I feed dairy animals?"

    first_response = client.post(
        "/ask",
        json={"question": question},
    )

    second_response = client.post(
        "/ask",
        json={"question": question},
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200
    assert first_response.json() == second_response.json()
    assert call_count == 1

    main.response_cache.clear()


def test_ask_endpoint_rejects_oversized_question():
    response = client.post(
        "/ask",
        json={"question": "a" * 1001},
    )

    assert response.status_code == 422
