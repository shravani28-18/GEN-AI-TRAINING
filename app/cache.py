import time
from collections import OrderedDict
from threading import Lock


class ResponseCache:
    """Thread-safe in-memory cache with TTL and maximum size."""

    def __init__(self, ttl_seconds: int = 600, max_size: int = 100):
        self.ttl_seconds = ttl_seconds
        self.max_size = max_size
        self._cache = OrderedDict()
        self._lock = Lock()
        self.hits = 0
        self.misses = 0

    def get(self, key: str):
        with self._lock:
            item = self._cache.get(key)

            if item is None:
                self.misses += 1
                return None

            value, expires_at = item

            if time.monotonic() >= expires_at:
                del self._cache[key]
                self.misses += 1
                return None

            self._cache.move_to_end(key)
            self.hits += 1
            return value

    def set(self, key: str, value: str):
        with self._lock:
            self._cache[key] = (
                value,
                time.monotonic() + self.ttl_seconds
            )
            self._cache.move_to_end(key)

            while len(self._cache) > self.max_size:
                self._cache.popitem(last=False)

    def clear(self):
        with self._lock:
            self._cache.clear()
            self.hits = 0
            self.misses = 0

    def stats(self):
        with self._lock:
            total = self.hits + self.misses
            hit_rate = (self.hits / total * 100) if total else 0

            return {
                "hits": self.hits,
                "misses": self.misses,
                "hit_rate_percent": round(hit_rate, 2),
                "entries": len(self._cache),
            }


response_cache = ResponseCache()
