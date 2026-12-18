import time
import redis
import httpx

def check_redis_connection(*clients: redis.Redis) -> bool:
    for _ in range(10):
        try:
            for client in clients:
                client.ping()
            return True
        except redis.ConnectionError:
            time.sleep(1)
    print("Could not connect to Redis")
    return False

def check_api_connection(client: httpx.Client) -> bool:
    try:
        client.get("/openapi.json")
        return True
    except httpx.TransportError:
        return False