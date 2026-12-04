from codegen.hash_alphabet import *
import base62

# Create two sets of pairs (a, b) called rounds,these are globally hardcoded
# a must be odd AND not divisible by 31
# b can be any number in [0, HASH_SPACE)
ROUNDS = [
    (46_472_160_077, 36_902_473_389),
    (45_940_622_251, 47_516_379_313),
]

def reverse_digits(n: int) -> int:
    reversed_n = 0
    for _ in range(HASH_SIZE):
        n, digit = divmod(n, HASH_ALPHABET_LEN)
        reversed_n = reversed_n * HASH_ALPHABET_LEN + digit
    return reversed_n

def encode_url(id: int) -> str:
    n = id
    for a, b in ROUNDS:
        # Spread the number across the range
        n = (a * n + b) % HASH_SPACE
        # Reverse the digits so the next round mixes the top digits too
        n = reverse_digits(n)

    # Return encoded string filled to be HASH_SIZE long
    return base62.encode(n, charset=HASH_ALPHABET).rjust(HASH_SIZE, HASH_ALPHABET[0])

def decode_url(encoded_url: str) -> int:
    id = base62.decode(encoded_url, charset=HASH_ALPHABET)
    for a, b in reversed(ROUNDS):
        id = reverse_digits(encoded_url)
        id =  ((id - b) * pow(a, -1, HASH_SPACE)) % HASH_SPACE

    return id