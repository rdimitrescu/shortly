# Shortly - URL shortener

## System diagram

![Architecture diagram](docs/diagrams/architecture.png)

## Docker Run

Run everything from the project root.

### 1. Start fresh
```bash
source .venv/bin/activate
docker compose down              # stops containers and wipes all data
docker compose up -d --build     # builds containers
docker compose ps                # check that all containers are running
```

### 2. Send URLs
```bash
python tests/scripts/populate_api.py      # through the API, prints the status codes it got back
python tests/scripts/populate_queue.py    # straight into the request queue, skips the API
```
The workers start processing as soon as jobs arrive.

### 3. Watch what it's doing
```bash
# worker output and errors
docker compose logs -f url_worker

# jobs still waiting
docker compose exec request_queue redis-cli LLEN add_requests

# API output and errors
docker compose logs -f add_url_api

# replies waiting to be picked up by the API (one reply:<request_id> key each)
docker compose exec request_queue redis-cli --scan --pattern 'reply:*'

# number of links waiting to be inserted into Postgres
docker compose exec batch_buffer redis-cli LLEN batch_buffer

# live feed of every command that reaches the queue (Ctrl+C to stop)
docker compose exec request_queue redis-cli MONITOR

# rows already in Postgres
docker compose exec db psql -U dev -d shortly_db -c "SELECT * FROM link_entries;"
```

## Testing

### Layout

- `tests/`: test files. Each `test_*.py` file contains one or more test functions.
  - `test_hash.py`: unit tests for URL validation, hashing and the encoder. Need nothing running.
  - `test_add_api.py`: integration tests for `POST /urls`.
- `tests/test_data/`: input data used by the tests (e.g. `valid_urls.txt`, `invalid_urls.txt`).
- `tests/scripts/`: helper scripts, not tests (`populate_api.py` sends URLs through the API, `populate_queue.py` fills the request queue directly).

### Setup

From the project root (`shortly/`), run:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`test_add_api.py` also needs the containers running (the API is one of them), otherwise its tests are skipped:
```bash
docker compose up -d --build
```

### Running tests

From the project root (`shortly/`), run:
```bash
pytest
```

Options:
- `-v`: show each test and its result
- `-s`: show `print()` output (hidden by default), which is where failed test cases print their status messages
- `-rs`: show why tests were skipped
- `tests/test_hash.py`: run a single file

Options can be combined, e.g. `pytest -v -s tests/test_hash.py`.

