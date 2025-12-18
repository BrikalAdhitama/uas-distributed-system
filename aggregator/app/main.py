from fastapi import FastAPI
from .schemas import Event
from .db import wait_for_db, get_conn
from .models import CREATE_EVENTS_TABLE, CREATE_STATS_TABLE
from .worker import start_workers, submit_event

app = FastAPI()

@app.on_event("startup")
def startup():
    wait_for_db()
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute(CREATE_EVENTS_TABLE)
        cur.execute(CREATE_STATS_TABLE)
        cur.execute(
            """
            INSERT INTO stats (key, value)
            VALUES ('unique_processed', 0),
                   ('duplicate_dropped', 0)
            ON CONFLICT DO NOTHING
            """
        )
    conn.commit()
    conn.close()
    start_workers()

@app.post("/publish")
def publish(event: Event):
    submit_event(event)
    return {"status": "queued"}

@app.get("/events")
def get_events(topic: str):
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute(
            "SELECT topic, event_id, timestamp, source, payload FROM processed_events WHERE topic=%s",
            (topic,)
        )
        rows = cur.fetchall()
    conn.close()
    return rows

@app.get("/stats")
def stats():
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("SELECT key, value FROM stats")
        data = dict(cur.fetchall())
    conn.close()
    return data