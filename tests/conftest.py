import requests
import threading
import time

BASE_URL = "http://localhost:8080"

def post_event(event):
    return requests.post(f"{BASE_URL}/publish", json=event)

def get_stats():
    return requests.get(f"{BASE_URL}/stats").json()

def make_event(eid, topic="test"):
    return {
        "topic": topic,
        "event_id": eid,
        "timestamp": "2025-01-01T10:00:00Z",
        "source": "pytest",
        "payload": {"msg": eid}
    }
