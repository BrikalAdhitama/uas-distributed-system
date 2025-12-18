import requests
import uuid
import random
from datetime import datetime
import os

TARGET = os.getenv("TARGET_URL")
IDS = []

TOTAL = 20000
DUP_RATE = 0.3

for i in range(TOTAL):
    if random.random() < DUP_RATE and IDS:
        eid = random.choice(IDS)
    else:
        eid = str(uuid.uuid4())
        IDS.append(eid)

    event = {
        "topic": "sensor.temp",
        "event_id": eid,
        "timestamp": datetime.utcnow().isoformat(),
        "source": "publisher",
        "payload": {
            "value": random.randint(20, 40)
        }
    }

    requests.post(TARGET, json=event)