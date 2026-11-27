"""
cryptomath.encoding -- turning text into a number and back.

Public-key systems (RSA, ElGamal) work on numbers, so a message is first
turned into number, its UTF-8 bytes are read as one big base-256 number.

    text_to_int("Hi") = 0x4869 = 18537
"""


def text_to_int(text):
    """'Hi' -> 18537 (the bytes 0x48 0x69 read as one number).

    >>> text_to_int("Hi")
    18537
    """
    return int.from_bytes(text.encode("utf-8"), "big")


def int_to_text(number):
    """18537 -> 'Hi'. Raises ValueError if the bytes are not valid UTF-8.

    >>> int_to_text(18537)
    'Hi'
    """
    if number < 0:
        raise ValueError("The number must not be negative.")
    length = max(1, (number.bit_length() + 7) // 8)
    try:
        return number.to_bytes(length, "big").decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("That number does not decode to readable text.") from None