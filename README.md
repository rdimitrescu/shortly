# Shortly - URL shortener

## System diagram

![Architecture diagram](docs/diagrams/architecture.png)

## Docker Run

Run everything from the project root.

### 1. Start fresh
```bash
source .venv/bin/activate
docker compose down          # stops containers and wipes all data
docker compose up -d         # starts Postgres + the three Redis instances
docker compose ps            # check that all four are running
```

### 2. Fill the request queue
```bash
python tests/scripts/populate_queue.py
```

### 3. Run the URL worker
```bash
PYTHONPATH=src python src/url_worker.py
```
The worker keeps waiting for new jobs and never exits on its own. Stop it with `Ctrl+C`.

### 4. Watch what it's doing (in a second terminal)
```bash
# jobs still waiting
docker compose exec request_queue redis-cli LLEN add_requests

# replies sent back to the API
docker compose exec request_queue redis-cli LRANGE reply_response 0 -1

# links waiting to be inserted into Postgres
docker compose exec batch_buffer redis-cli LRANGE batch_buffer 0 -1

# live feed of every command that reaches the queue (Ctrl+C to stop)
docker compose exec request_queue redis-cli MONITOR

# rows already in Postgres
docker compose exec db psql -U dev -d shortly_db -c "SELECT * FROM link_entries;"
```
## Testing

### Layout

- `tests/`: test files. Each `test_*.py` file contains one or more test functions.
- `tests/test_data/`: input data used by the tests (e.g. `valid_urls.txt`, `invalid_urls.txt`).

### Setup

From the project root (`shortly/`), run:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Running tests

All commands are run from the project root (`shortly/`).

Run all tests (summary only):
```bash
pytest
```

Show each test and its result:
```bash
pytest -v
```

Show `print()` output from the tests (hidden by default), only failed testcases print status messages:
```bash
pytest -s
```

Flags can be combined, and you can run a single file:
```bash
pytest -v -s tests/test_hash.py
```
