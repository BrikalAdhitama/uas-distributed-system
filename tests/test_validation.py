import requests
from conftest import BASE_URL, post_event, make_event

def test_invalid_payload_rejected():
    r = requests.post(f"{BASE_URL}/publish", json={"foo": "bar"})
    assert r.status_code >= 400

def test_missing_event_id():
    ev = make_event("x")
    del ev["event_id"]
    r = post_event(ev)
    assert r.status_code >= 400