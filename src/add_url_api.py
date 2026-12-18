from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from config import REQUEST_QUEUE_HOST, REQUEST_QUEUE_PORT
import redis.asyncio as redis
import uuid
import json

app = FastAPI()
request_queue = redis.Redis(host=REQUEST_QUEUE_HOST, port=REQUEST_QUEUE_PORT, decode_responses=True)

class url_request(BaseModel):
    url: str

@app.post("/urls")
async def add_url(request: url_request):
    request_id = str(uuid.uuid4())
    field = json.dumps({"request_id": request_id, "url": request.url})
    await request_queue.lpush("add_requests", field)

    result = await request_queue.brpop(f"reply:{request_id}", timeout=10)
    if result is None:
        raise HTTPException(503, "Try again")
    _, raw_reply = result
    json_reply = json.loads(raw_reply)
    if json_reply["result"] == "fail":
        raise HTTPException(status_code=422, detail=json_reply["response"])
    return json_reply