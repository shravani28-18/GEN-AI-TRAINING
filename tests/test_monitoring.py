from app.monitoring import RequestMonitor


def test_monitor_tracks_successful_requests():
    monitor = RequestMonitor()

    monitor.record_request(200, 100.0)
    monitor.record_request(201, 200.0)

    stats = monitor.stats()

    assert stats["total_requests"] == 2
    assert stats["successful_requests"] == 2
    assert stats["failed_requests"] == 0
    assert stats["average_latency_ms"] == 150.0


def test_monitor_tracks_failed_requests():
    monitor = RequestMonitor()

    monitor.record_request(500, 50.0)
    monitor.record_request(422, 150.0)

    stats = monitor.stats()

    assert stats["total_requests"] == 2
    assert stats["successful_requests"] == 0
    assert stats["failed_requests"] == 2
    assert stats["average_latency_ms"] == 100.0

def test_monitor_tracks_token_usage():
    monitor = RequestMonitor()

    monitor.record_tokens(100, 40, 140)

    stats = monitor.stats()

    assert stats["input_tokens"] == 100
    assert stats["output_tokens"] == 40
    assert stats["total_tokens"] == 140
