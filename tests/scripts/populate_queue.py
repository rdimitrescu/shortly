import redis
import os
import gzip
import json

def populate_queue(req_amount:int) -> None:
    queue = redis.Redis(host="localhost", port=6379, decode_responses=True)
    try:
        queue.ping()
    except ConnectionError as error:
        return

    data_path = "tests/test_data/1m_urls.txt.gz"
    if os.path.exists(data_path) == False:
        print("FAIL: CANNOT SOLVE FOR FILE: ", data_path)
        raise FileNotFoundError

    with gzip.open(data_path, "rt", encoding="utf-8") as f:
        request_id = 0
        for url in f:
            queue.lpush("add_requests", json.dumps({"request_id": request_id, "url": url}))
            request_id += 1

            if request_id >= req_amount:
                break

if __name__ == "__main__":
    populate_queue(100000)
