from codegen.validate import *
from codegen.hash_alphabet import HASH_ALPHABET, HASH_SIZE
from config import API_HOST, API_PORT
from check_connection import check_api_connection
import pytest
import httpx
import time
import uuid

API_URL = f"http://{API_HOST}:{API_PORT}"
FLUSH_WAIT_SECONDS = 5

def is_valid_code(code:str) -> bool:
    return len(code) == HASH_SIZE and all(char in HASH_ALPHABET for char in code)

def test_invalid_urls_api():
    succeses = 0
    total_tested = 0
    with httpx.Client(base_url=API_URL, timeout=15) as client:
        if not check_api_connection(client):
            pytest.skip(f"API not reachable at {API_URL}")

        with open("tests/test_data/invalid_urls.txt", encoding="utf-8") as invalid_urls:
            for line in invalid_urls:
                bad_url = line.strip()
                if not bad_url or bad_url[0] == '#':
                    continue

                # All url's tested are invalid so they must return 422 error code, if not it means they pass trough
                response = client.post("/urls", json={"url": bad_url})
                if response.status_code == 422:
                    succeses += 1
                else:
                    print("FAIL: API DIDN'T REJECT INVALID URL:", bad_url, "with status code", response.status_code)
                total_tested += 1

    assert succeses == total_tested, f"{total_tested - succeses} invalid URLs got through the API"

def test_valid_urls_api():
    succeses = 0
    total_tested = 0
    seen_urls = set()
    code_map = {}
    collisions = 0
    with httpx.Client(base_url=API_URL, timeout=15) as client:
        if not check_api_connection(client):
            pytest.skip(f"API not reachable at {API_URL}")

        with open("tests/test_data/valid_urls.txt", encoding="utf-8") as valid_urls:
            for line in valid_urls:
                good_url = line.strip()
                if not good_url or good_url[0] == '#':
                    continue

                normalized_url = validate_url(good_url)
                # Test skips duplicates as it only focuses in checking wether valid links return 200
                if normalized_url in seen_urls:
                    continue
                seen_urls.add(normalized_url)

                response = client.post("/urls", json={"url": good_url})
                total_tested += 1
                if response.status_code != 200:
                    print("FAIL: API DIDN'T ACCEPT VALID URL:", good_url, "with status code", response.status_code)
                    continue

                code = response.json()["response"]
                if not is_valid_code(code):
                    print("FAIL: API RETURNED A BAD CODE:", code, "for", good_url)
                    continue

                # Check if there are any collision for different urls
                if code in code_map and code_map[code] != normalized_url:
                    collisions += 1
                    print("FAIL: SAME CODE", code, "FOR", code_map[code], "AND", normalized_url)
                code_map[code] = normalized_url
                succeses += 1

    assert succeses == total_tested, f"{total_tested - succeses} valid URLs were not accepted by the API"
    assert collisions == 0, f"Failed: {collisions} codes were given to different URLs"

def test_duplicate_url_api():
    url = f"https://example.com/test-{uuid.uuid4().hex}"
    with httpx.Client(base_url=API_URL, timeout=15) as client:
        if not check_api_connection(client):
            pytest.skip(f"API not reachable at {API_URL}")

        first_response = client.post("/urls", json={"url": url})
        assert first_response.status_code == 200, f"First request failed with status code {first_response.status_code}"

        # Make sure the response gets to postgres, before checking they get the same code
        time.sleep(FLUSH_WAIT_SECONDS)

        second_response = client.post("/urls", json={"url": url})
        assert second_response.status_code == 200, f"Second request failed with status code {second_response.status_code}"

    first_code = first_response.json()["response"]
    second_code = second_response.json()["response"]
    assert first_code == second_code, f"Same URL got two codes: {first_code} and {second_code}"

@pytest.mark.parametrize("body", [{}, {"link": "https://example.com"}, {"url": 123}, {"url": None}])
def test_malformed_body_api(body:dict):
    with httpx.Client(base_url=API_URL, timeout=15) as client:
        if not check_api_connection(client):
            pytest.skip(f"API not reachable at {API_URL}")
        response = client.post("/urls", json=body)

    assert response.status_code == 422, f"Malformed body {body} got status code {response.status_code}"
