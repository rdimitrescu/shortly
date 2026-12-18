import os

REQUEST_QUEUE_HOST = os.getenv("REQUEST_QUEUE_HOST", "localhost")
REQUEST_QUEUE_PORT = int(os.getenv("REQUEST_QUEUE_PORT", "6379"))

BATCH_BUFFER_HOST = os.getenv("BATCH_BUFFER_HOST", "localhost")
BATCH_BUFFER_PORT = int(os.getenv("BATCH_BUFFER_PORT", "6380"))

DEAD_LETTER_HOST = os.getenv("DEAD_LETTER_HOST", "localhost")
DEAD_LETTER_PORT = int(os.getenv("DEAD_LETTER_PORT", "6381"))

API_HOST = os.getenv("API_HOST", "localhost")
API_PORT = int(os.getenv("API_PORT", "8000"))

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://dev:password@localhost:5432/shortly_db",
)
