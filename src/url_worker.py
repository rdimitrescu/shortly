from codegen.hash import *
from codegen.validate import *
from repository import *
SHORTLY_URL = "https://shortly.com/"
EXAMPLE_URL = "https://example.com/"

def get_hash(url:str) -> str:
    try:
        url = validate_url(url)
        hash_result = hash_url(url)
    except ValueError as error:
        print("HASH FAILED:", error)
    else:
        print("HASH_SUCCESFUL:", hash_url(url))

    return SHORTLY_URL + hash_result

def run_worker() -> None:
    try:
        url = validate_url(EXAMPLE_URL)
        key = hash_url(EXAMPLE_URL)
        db_block_insert([{"long_url": EXAMPLE_URL, "url_hash": key}])
        print(db_single_read(key))
    except ValueError as error:
        print("Enter FAILED:", error)

if __name__ == "__main__":
    run_worker()