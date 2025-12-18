import requests
from conftest import BASE_URL, post_event, make_event

def test_stats_endpoint_available():
    r = requests.get(f"{BASE_URL}/stats")
    assert r.status_code == 200

def test_publish_single_event():
    r = post_event(make_event("basic-1"))
    assert r.status_code == 200
