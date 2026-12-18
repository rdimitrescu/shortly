import sys
sys.path.insert(0, "src")

from config import API_HOST, API_PORT
from check_connection import check_api_connection
from concurrent.futures import ThreadPoolExecutor
import httpx
import os
import gzip

def send_url(client:httpx.Client, url:str) -> str:
    try:
        response = client.post("/urls", json={"url": url.strip()})
        return str(response.status_code)
    except httpx.HTTPError:
        return "no response"

def populate_api(req_amount:int, concurrency:int) -> None:
    limits = httpx.Limits(max_connections=concurrency, max_keepalive_connections=concurrency)
    client = httpx.Client(base_url=f"http://{API_HOST}:{API_PORT}", timeout=15, limits=limits)
    if not check_api_connection(client):
        return

    data_path = "tests/test_data/1m_urls.txt.gz"
    if os.path.exists(data_path) == False:
        print("FAIL: CANNOT SOLVE FOR FILE: ", data_path)
        raise FileNotFoundError

    pending_requests = []
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        with gzip.open(data_path, "rt", encoding="utf-8") as f:
            request_id = 0
            for url in f:
                pending_requests.append(pool.submit(send_url, client, url))
                request_id += 1

                if request_id >= req_amount:
                    break

    statuses = {}
    for request in pending_requests:
        status = request.result()
        statuses[status] = statuses.get(status, 0) + 1

    print("Sent", request_id, "requests, status codes:", statuses)

if __name__ == "__main__":
    populate_api(100000, concurrency=1000)
