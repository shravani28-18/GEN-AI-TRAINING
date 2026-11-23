from app import rag


def test_english_question_is_not_translated(monkeypatch):
    def unexpected_call(prompt):
        raise AssertionError("English question should not call Gemini")

    monkeypatch.setattr(rag, "generate_response", unexpected_call)

    question = "newborn calf colostrum feeding"

    result = rag.translate_search_query(question, "English")

    assert result == question


def test_marathi_question_is_translated(monkeypatch):
    monkeypatch.setattr(
        rag,
        "generate_response",
        lambda prompt: "newborn calf colostrum feeding time",
    )

    result = rag.translate_search_query(
        "marathi calf question",
        "Marathi",
    )

    assert result == "newborn calf colostrum feeding time"


def test_translation_failure_uses_original_question(monkeypatch):
    def raise_error(prompt):
        raise RuntimeError("Simulated Gemini failure")

    monkeypatch.setattr(rag, "generate_response", raise_error)

    question = "hindi calf question"

    result = rag.translate_search_query(question, "Hindi")

    assert result == question


def test_invalid_translation_uses_original_question(monkeypatch):
    monkeypatch.setattr(
        rag,
        "generate_response",
        lambda prompt: "???",
    )

    question = "marathi animal question"

    result = rag.translate_search_query(question, "Marathi")

    assert result == question
