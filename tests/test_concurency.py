import threading
from conftest import post_event, get_stats, make_event

def test_concurrent_duplicate_processing():
    event = make_event("concurrent-1")
    threads = []

    for _ in range(5):
        t = threading.Thread(target=post_event, args=(event,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    stats = get_stats()
    assert stats["duplicate_dropped"] >= 4

def test_concurrent_unique_events():
    threads = []

    for i in range(5):
        ev = make_event(f"concurrent-u-{i}")
        t = threading.Thread(target=post_event, args=(ev,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    stats = get_stats()
    assert stats["unique_processed"] >= 5
