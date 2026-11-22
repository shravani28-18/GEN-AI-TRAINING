from threading import Lock


class RequestMonitor:
    """Thread-safe API request metrics collector."""

    def __init__(self):
        self._lock = Lock()
        self.total_requests = 0
        self.successful_requests = 0
        self.failed_requests = 0
        self.total_latency_ms = 0.0
        self.input_tokens = 0
        self.output_tokens = 0
        self.total_tokens = 0

    def record_request(self, status_code: int, latency_ms: float):
        with self._lock:
            self.total_requests += 1
            self.total_latency_ms += latency_ms

            if status_code < 400:
                self.successful_requests += 1
            else:
                self.failed_requests += 1


    def record_tokens(
        self,
        input_tokens: int = 0,
        output_tokens: int = 0,
        total_tokens: int = 0,
    ):
        with self._lock:
            self.input_tokens += input_tokens or 0
            self.output_tokens += output_tokens or 0
            self.total_tokens += total_tokens or 0

    def stats(self):
        with self._lock:
            average_latency = (
                self.total_latency_ms / self.total_requests
                if self.total_requests
                else 0.0
            )

            return {
                "total_requests": self.total_requests,
                "successful_requests": self.successful_requests,
                "failed_requests": self.failed_requests,
                "average_latency_ms": round(average_latency, 2),
                "input_tokens": self.input_tokens,
                "output_tokens": self.output_tokens,
                "total_tokens": self.total_tokens,
            }


request_monitor = RequestMonitor()

