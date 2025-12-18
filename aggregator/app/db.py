import psycopg2
import os
import time
from psycopg2 import OperationalError

DATABASE_URL = os.getenv("DATABASE_URL")

def wait_for_db():
    for _ in range(10):
        try:
            conn = psycopg2.connect(DATABASE_URL)
            conn.close()
            return
        except OperationalError:
            time.sleep(1)
    raise RuntimeError("Database not ready")

def get_conn():
    return psycopg2.connect(DATABASE_URL)