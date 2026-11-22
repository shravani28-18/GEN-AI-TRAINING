import time

from app.cache import ResponseCache


def test_cache_stores_and_retrieves_response():
    cache = ResponseCache()

    cache.set("cow-feed", "Give dry and green fodder.")

    assert cache.get("cow-feed") == "Give dry and green fodder."


def test_cache_returns_none_for_missing_key():
    cache = ResponseCache()

    assert cache.get("unknown") is None


def test_cache_expires_after_ttl():
    cache = ResponseCache(ttl_seconds=1)

    cache.set("cow-feed", "Cached answer")
    time.sleep(1.1)

    assert cache.get("cow-feed") is None


def test_cache_respects_maximum_size():
    cache = ResponseCache(max_size=2)

    cache.set("question-1", "answer-1")
    cache.set("question-2", "answer-2")
    cache.set("question-3", "answer-3")

    assert cache.get("question-1") is None
    assert cache.get("question-2") == "answer-2"
    assert cache.get("question-3") == "answer-3"


def test_cache_tracks_hit_rate():
    cache = ResponseCache()

    cache.set("cow-feed", "Cached answer")
    cache.get("cow-feed")
    cache.get("unknown")

    stats = cache.stats()

    assert stats["hits"] == 1
    assert stats["misses"] == 1
    assert stats["hit_rate_percent"] == 50.0
