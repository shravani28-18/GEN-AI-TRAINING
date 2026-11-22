from types import SimpleNamespace

import pytest

from app import llm


def test_generate_response_logs_token_usage(monkeypatch, caplog):
    fake_usage = SimpleNamespace(
        prompt_token_count=100,
        candidates_token_count=50,
        total_token_count=150,
    )

    fake_response = SimpleNamespace(
        text="Test animal care response",
        usage_metadata=fake_usage,
    )

    class FakeModels:
        def generate_content(self, **kwargs):
            return fake_response

    class FakeClient:
        def __init__(self, api_key):
            self.models = FakeModels()

    monkeypatch.setattr(llm, "GEMINI_API_KEY", "fake-test-key")
    monkeypatch.setattr(llm.genai, "Client", FakeClient)

    with caplog.at_level("INFO", logger="pashuseva.llm"):
        result = llm.generate_response("Test prompt")

    assert result == "Test animal care response"
    assert "input_tokens=100" in caplog.text
    assert "output_tokens=50" in caplog.text
    assert "total_tokens=150" in caplog.text
    assert "latency_ms=" in caplog.text


def test_generate_response_logs_api_failure(monkeypatch, caplog):
    class FakeClient:
        def __init__(self, api_key):
            self.models = SimpleNamespace(
                generate_content=lambda **kwargs: (
                    _raise_api_error()
                )
            )

    def fake_client(api_key):
        return FakeClient(api_key)

    def raise_error():
        raise RuntimeError("Simulated API failure")

    def _raise_api_error():
        return raise_error()

    monkeypatch.setattr(llm, "GEMINI_API_KEY", "fake-test-key")
    monkeypatch.setattr(llm.genai, "Client", fake_client)

    with caplog.at_level("ERROR", logger="pashuseva.llm"), pytest.raises(RuntimeError, match="Simulated API failure"):
            llm.generate_response("Test prompt")

    assert "Gemini request failed" in caplog.text
    assert "latency_ms=" in caplog.text

