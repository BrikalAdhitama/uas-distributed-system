from conftest import post_event, get_stats, make_event

def test_duplicate_event_dropped():
    post_event(make_event("dup-1"))
    post_event(make_event("dup-1"))
    stats = get_stats()
    assert stats["duplicate_dropped"] >= 1

def test_unique_event_processed():
    post_event(make_event("uniq-1"))
    stats = get_stats()
    assert stats["unique_processed"] >= 1

def test_multiple_duplicates():
    for _ in range(5):
        post_event(make_event("dup-many"))
    stats = get_stats()
    assert stats["duplicate_dropped"] >= 4
