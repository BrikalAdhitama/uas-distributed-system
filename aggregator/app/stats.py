from .db import get_conn

def inc_stat(key: str):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE stats SET value = value + 1 WHERE key = %s",
                (key,)
            )
        conn.commit()
    finally:
        conn.close()