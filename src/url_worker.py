from codegen.encoder import *
from codegen.validate import *
from repository import *
import time

# The main URL worker loop
# First, before the loop, it gets assigned a unique batch of IDs
# Then it starts the loop:
# 1. It listens to the request queue for urls that need to be encoded
# 2. Runs validation:
#   2.1. On fail it puts an fail response to the request queue -> CONTINUE
# 3. It checks if the url has already been encoded in the cache/postgres
#   3.1. On success it sends the already found key to request queue -> CONTINUE
# 4. It runs encoding:
# 5. It appends to the Batch Buffer, and flushes the buffer if full/time passed
#   5.1 On success it returns a success message -> CONTINUE
#   5.2 On error it writes all the links to deadletter -> CONTINUE
# 6. When it runs out of ID's, it interogates the database for a new batch
def url_worker_loop() -> None:
    while True:
        try:
            pass
        except:
            break

if __name__ == "__main__":
    url_worker_loop()