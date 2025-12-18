from conftest import BASE_URL, make_event, post_event, get_stats

def test_batch_publish_via_loop():
    for i in range(5):
        r = post_event(make_event(f"b{i}"))
        assert r.status_code == 200

def test_batch_with_duplicates_via_loop():
    post_event(make_event("batch-dup"))
    post_event(make_event("batch-dup"))
    stats = get_stats()
    assert stats["duplicate_dropped"] >= 1