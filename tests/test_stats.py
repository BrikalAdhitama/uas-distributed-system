import time
from conftest import get_stats, post_event, make_event

def test_stats_consistency_keys():
    stats = get_stats()
    assert "unique_processed" in stats
    assert "duplicate_dropped" in stats

def test_repeated_stats_call_stable():
    s1 = get_stats()
    time.sleep(0.5)
    s2 = get_stats()
    assert s2["unique_processed"] >= s1["unique_processed"]

def test_multiple_topics():
    post_event(make_event("topic-a-1", topic="A"))
    post_event(make_event("topic-b-1", topic="B"))
    stats = get_stats()
    assert stats["unique_processed"] >= 2
