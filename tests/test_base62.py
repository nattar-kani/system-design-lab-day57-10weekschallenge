import pytest
from app.url_shortener.base62 import decode_base62, encode_base62

@pytest.mark.parametrize(
    ("number", "expected"),
    [(0, "0"), (1, "1"), (35, "z"), (36, "A"), (61, "Z"),
     (62, "10"), (63, "11"), (125, "21"), (1000, "g8")],
)
def test_encode(number, expected):
    assert encode_base62(number) == expected

@pytest.mark.parametrize("number", [0, 1, 10, 35, 36, 61, 62, 63, 125, 500, 1000, 999999])
def test_round_trip(number):
    assert decode_base62(encode_base62(number)) == number

def test_negative_number_rejected():
    with pytest.raises(ValueError):
        encode_base62(-1)

def test_invalid_code_rejected():
    with pytest.raises(ValueError):
        decode_base62("12@")

def test_empty_code_rejected():
    with pytest.raises(ValueError):
        decode_base62("")
