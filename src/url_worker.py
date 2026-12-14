from codegen.encoder import *
from codegen.validate import *
from repository import *
import redis
import json
import os
import time

REQUEST_QUEUE_HOST = os.getenv("REQUEST_QUEUE_HOST", "localhost")
REQUEST_QUEUE_PORT = int(os.getenv("REQUEST_QUEUE_PORT", "6379"))
BATCH_BUFFER_HOST = os.getenv("BATCH_BUFFER_HOST", "localhost")
BATCH_BUFFER_PORT = int(os.getenv("BATCH_BUFFER_PORT", "6380"))

def reply_to_queue(request_queue, request_id, result, response):
    reply = {"request_id": request_id, "result": result, "response": response}
    request_queue.lpush("reply_response", json.dumps(reply))

# The main URL worker loop
# First, before the loop, it gets assigned a unique batch of IDs
# Then it starts the loop:
# 1. It listens to the request queue for urls that need to be encoded
# 2. Runs validation:
#   2.1. On fail it puts an fail response to the request queue -> CONTINUE
# 3. It checks if the url has already been encoded in the cache/postgres
#   3.1. On success it sends the already found key to request queue -> CONTINUE
# 4. It runs encoding
# 5. It appendand also add this Insert workers to the Batch Buffer
#   5.1 On success it returns a success message -> CONTINUE
#   5.2 On error it writes all the links to deadletter -> CONTINUE
# 6. When it runs out of ID's, it interogates the database for a new batch
def url_worker_loop() -> None:
    request_queue = redis.Redis(REQUEST_QUEUE_HOST, REQUEST_QUEUE_PORT, decode_responses=True)
    batch_buffer = redis.Redis(BATCH_BUFFER_HOST , BATCH_BUFFER_PORT, decode_responses=True)

    connection_attempts = 0
    while True:
        try:
            request_queue.ping()
            batch_buffer.ping()
            break
        except redis.ConnectionError:
            connection_attempts += 1
            if connection_attempts > 10:
                print("Could not connect to Redis")
                return
            time.sleep(1)

    id_block_start = db_reserve_id_block()
    id = id_block_start
    while True:
        try:
            if id >= id_block_start + 1000:
                id_block_start = db_reserve_id_block()
                id = id_block_start

            # Read and json parse a request
            request_result = request_queue.brpop("add_requests", timeout=1)
            if request_result is None:
                # loop over the request queue to see if there any new ones coming in
                continue
            _, raw_request = request_result
            job = json.loads(raw_request)
            request_id, url = job["request_id"], job["url"]

            try:
                url = validate_url(url)
            except ValueError as error:
                reply_to_queue(request_queue, request_id, "fail", str(error))
                continue

            # Check if the url already has a code in place
            read_result = db_single_url_read(url)
            if read_result is not None:
                reply_to_queue(request_queue, request_id, "success", read_result.url_hash)
                continue

            encoded_url = encode_url(id)

            # Write back response
            reply_to_queue(request_queue, request_id, "success", encoded_url)

            batch_buffer.lpush("batch_buffer", json.dumps({"id": id, "url": url, "encoded_url": encoded_url}))

            id += 1
        except:
            break

if __name__ == "__main__":
    url_worker_loop()