import threading
import queue
from .crud import process_event

EVENT_QUEUE = queue.Queue()
WORKER_COUNT = 4

def worker_loop():
    while True:
        event = EVENT_QUEUE.get()
        if event is None:
            break
        process_event(event)
        EVENT_QUEUE.task_done()

def start_workers():
    for _ in range(WORKER_COUNT):
        t = threading.Thread(target=worker_loop, daemon=True)
        t.start()

def submit_event(event):
    EVENT_QUEUE.put(event)