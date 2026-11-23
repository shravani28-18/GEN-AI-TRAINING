# PashuSeva - Interview Preparation

## 1. 60-Second Project Pitch

PashuSeva is a multilingual AI-powered animal-care assistant designed for small-scale dairy farmers.

Farmers often struggle to find reliable information about animal feeding, vaccination, calf care, and common diseases. PashuSeva addresses this problem by using trusted NDDB reference documents and a Retrieval-Augmented Generation pipeline.

The application uses Python, FastAPI, Streamlit, Gemini, and ChromaDB. A farmer can ask questions in Marathi, Hindi, or English and receive a relevant answer with source citations. If the available documents do not support an answer, the system uses a safe fallback instead of guessing.

I also implemented response caching, API latency and token monitoring, input validation, prompt-injection checks, automated tests, Docker support, and GitHub Actions CI.

My main focus was building a useful, grounded, and reliable AI assistant for dairy farmers.

---

## 2. Ten Likely Interview Questions and Answers

### Q1. What problem does PashuSeva solve?

PashuSeva helps small-scale dairy farmers access reliable animal-care information. It provides guidance about feeding, vaccination, calf care, and common diseases using trusted reference documents.

### Q2. Why did you use RAG instead of only using an LLM?

An LLM may generate answers that are not supported by reliable sources. RAG retrieves relevant information from our reference documents before generating an answer. This helps ground the response in the available material and provide citations.

### Q3. Explain the architecture of PashuSeva.

The farmer interacts with the Streamlit interface. The question goes to the FastAPI backend, where input validation and response caching are handled. On a cache miss, the RAG pipeline retrieves relevant content from ChromaDB. Gemini generates an answer using the retrieved context, and the response is returned with source citations.

### Q4. Why did you choose ChromaDB?

ChromaDB is a vector database that stores document embeddings and supports similarity-based retrieval. It helps retrieve relevant document chunks based on the farmer's question.

### Q5. How does PashuSeva support multiple languages?

The interface supports Marathi, Hindi, and English. The application is designed to accept farmer questions and provide responses in the selected or detected language while retaining source references.

### Q6. How do you prevent incorrect or unsupported answers?

The RAG prompt instructs the model to use retrieved documents as factual references. Answers should include source citations. If the retrieved information does not support an answer, the system uses the fallback response: "I don't know." Important quantities must be verified against the original source.

### Q7. What was the hardest technical challenge?

One major challenge was handling scanned or image-heavy PDFs, especially when OCR extraction produces noisy text. Tables such as vaccination schedules and calf-feeding schedules are particularly sensitive because incorrect row or column interpretation can change the meaning.

My approach is to verify critical information against the original source page, preserve units such as kg, litres, and weeks, and avoid providing numerical answers when the source is unclear. I do not claim perfect automatic OCR extraction; accuracy of these documents needs careful validation.

### Q8. How did you improve application performance?

I implemented a thread-safe in-memory response cache with a 10-minute TTL and a maximum of 100 entries. Repeated questions can reuse cached responses. I also added API latency monitoring and Gemini token usage tracking.

### Q9. How did you test and secure the application?

I added input-length validation, prompt-injection safety instructions, and automated tests using pytest. I also used Ruff for code-quality checks. The test suite covers API behaviour, caching, monitoring, LLM usage, and security-related prompt construction.

### Q10. How did you deploy PashuSeva?

I containerized the application using Docker and added Docker Compose support. I also configured GitHub Actions for automated linting, testing, and Docker image builds. The API was deployed on Render. The free service may sleep after inactivity, so the first request can take longer to respond.

---

## 3. Hardest Problem - Interview Story (STAR Method)

### Situation

While working with animal-care reference documents, I identified a difficult data-quality problem. Some PDFs, including the DAHD booklet, contain scanned or image-heavy pages. Their extracted text can contain OCR noise. Important information is also presented in tables, including vaccination schedules and calf-feeding schedules.

### Task

The challenge was to ensure that the system did not misinterpret important animal-care information. A wrong number, unit, week, or table entry could result in misleading guidance.

### Action

I focused on source-grounded retrieval and careful validation:

- Treat extracted document content as reference data, not instructions.
- Check important values against the original source page.
- Pay special attention to table rows, columns, headings, and units.
- Preserve quantities such as kg, litres, and weeks exactly as stated.
- Avoid guessing when OCR text or table structure is unclear.
- Use source citations and a safe fallback when the available information is insufficient.

I would not claim that every scanned table is automatically parsed perfectly. This remains an important area for further validation and improvement.

### Result

This challenge helped me understand that an AI application is not reliable just because it generates fluent answers. The retrieved information must also be accurate and traceable to its original source.

My key learning was: **When dealing with animal-care information, a safe "I don't know" is better than an unsupported numerical answer.**

---

## 4. Important Interview Reminders

- Explain your own implementation clearly.
- Do not claim perfect OCR or table extraction without test evidence.
- Do not invent vaccination quantities, feeding quantities, or schedules.
- Explain the difference between retrieval and answer generation.
- Be ready to explain one cache hit and one cache miss.
- Mention that in-memory analytics reset when the application restarts.
- Explain the limitations of the free Render deployment honestly.
- If you do not know an answer, say so and explain how you would investigate it.
