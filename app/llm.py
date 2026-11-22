import logging
import os
import time

from dotenv import load_dotenv
from google import genai

from app.monitoring import request_monitor

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger("pashuseva.llm")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def generate_response(prompt: str) -> str:
    """Generate a Gemini response and log latency and token usage."""

    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is missing in .env file")

    start_time = time.perf_counter()

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        latency_ms = (time.perf_counter() - start_time) * 1000
        usage = getattr(response, "usage_metadata", None)

        input_tokens = getattr(usage, "prompt_token_count", None)
        output_tokens = getattr(usage, "candidates_token_count", None)
        total_tokens = getattr(usage, "total_token_count", None)

        request_monitor.record_tokens(
            input_tokens=input_tokens or 0,
            output_tokens=output_tokens or 0,
            total_tokens=total_tokens or 0,
        )

        logger.info(
            "Gemini request completed | latency_ms=%.2f | "
            "input_tokens=%s | output_tokens=%s | total_tokens=%s",
            latency_ms,
            input_tokens,
            output_tokens,
            total_tokens
        )

        return response.text or ""

    except Exception:
        latency_ms = (time.perf_counter() - start_time) * 1000
        logger.exception(
            "Gemini request failed | latency_ms=%.2f",
            latency_ms
        )
        raise

