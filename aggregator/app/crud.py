from psycopg2.extras import Json
from .db import get_conn
from .stats import inc_stat

def process_event(event):
    conn = get_conn()
    conn.autocommit = False

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO processed_events
                (topic, event_id, timestamp, source, payload)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (topic, event_id) DO NOTHING
                """,
                (
                    event.topic,
                    event.event_id,
                    event.timestamp,
                    event.source,
                    Json(event.payload),
                )
            )

            if cur.rowcount == 1:
                inc_stat("unique_processed")
            else:
                inc_stat("duplicate_dropped")

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()