import time
import redis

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