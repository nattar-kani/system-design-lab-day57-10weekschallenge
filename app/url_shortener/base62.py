ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
BASE = len(ALPHABET)

def encode_base62(number: int) -> str:
    if not isinstance(number, int) or isinstance(number, bool):
        raise TypeError("number must be an integer")
    if number < 0:
        raise ValueError("number cannot be negative")
    if number == 0:
        return "0"
    encoded = ""
    while number:
        number, remainder = divmod(number, BASE)
        encoded = ALPHABET[remainder] + encoded
    return encoded

def decode_base62(code: str) -> int:
    if not isinstance(code, str):
        raise TypeError("code must be a string")
    if not code:
        raise ValueError("code cannot be empty")
    number = 0
    for char in code:
        if char not in ALPHABET:
            raise ValueError(f"invalid Base62 character: {char}")
        number = number * BASE + ALPHABET.index(char)
    return number
