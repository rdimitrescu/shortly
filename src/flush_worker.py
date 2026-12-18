from repository import db_block_insert
from check_connection import check_redis_connection
import redis
import time
import json
from config import BATCH_BUFFER_HOST, BATCH_BUFFER_PORT, DEAD_LETTER_HOST, DEAD_LETTER_PORT

FLUSH_INTERVAL = 1
BATCH_SIZE = 5000
SLEEP_INTERVAL = 0.1

# Checks if the batch_buffer is ready to write or not
def flush_worker_loop():
    batch_buffer = redis.Redis(BATCH_BUFFER_HOST, BATCH_BUFFER_PORT, decode_responses=True)
    dead_letter = redis.Redis(DEAD_LETTER_HOST, DEAD_LETTER_PORT, decode_responses=True)

    if check_redis_connection(batch_buffer, dead_letter) == False:
        return

    while True:
        after_flush_time = time.monotonic()
        while time.monotonic() - after_flush_time < FLUSH_INTERVAL and batch_buffer.llen("batch_buffer") < BATCH_SIZE:
            time.sleep(SLEEP_INTERVAL)

        items = batch_buffer.rpop("batch_buffer", BATCH_SIZE)
        if not items:
            continue

        try:
            db_block_insert([json.loads(i) for i in items])
        except Exception as e:
            dead_letter.lpush("dead_letter", *items)
            print(f"Flush failed: {e}")

if __name__ == "__main__":
    flush_worker_loop()