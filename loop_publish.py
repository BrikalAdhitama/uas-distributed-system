import requests
import uuid

URL = "http://localhost:8080/publish"

TOTAL = 20000
DUP_RATE = 0.3  # 30% duplikat

sent_ids = []

for i in range(TOTAL):
    # bikin duplikat tiap ~30%
    if sent_ids and i % int(1 / DUP_RATE) == 0:
        event_id = sent_ids[-1]
    else:
        event_id = str(uuid.uuid4())
        sent_ids.append(event_id)

    payload = {
        "topic": "perf-test",
        "event_id": event_id,
        "timestamp": "2025-01-01T10:00:00Z",
        "source": "loop-script",
        "payload": {"index": i}
    }

    r = requests.post(URL, json=payload)
    if r.status_code != 200:
        print("Error:", r.status_code)

    if i % 1000 == 0:
        print(f"sent {i}")

print("DONE")
