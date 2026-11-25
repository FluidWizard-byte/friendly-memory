"""
Shared text rules for every classical cipher in the portfolio.

    * Input is cleaned: everything except the letters A-Z is removed and the rest is uppercased
    * Output is one unbroken run of uppercase letters
    
"""

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
M = len(ALPHABET)  

# Approximate relative frequency of each letter in English text (A..Z).
ENGLISH_FREQ = [
    0.082, 0.015, 0.028, 0.043, 0.127, 0.022, 0.020, 0.061, 0.070,  # A-I
    0.002, 0.008, 0.040, 0.024, 0.067, 0.075, 0.019, 0.001, 0.060,  # J-R
    0.063, 0.091, 0.028, 0.010, 0.023, 0.001, 0.020, 0.001,         # S-Z
]


def clean(text):
    """Uppercase the text and keep only the letters A-Z.

    >>> clean("Hello, World! 123")
    'HELLOWORLD'
    """
    return "".join(ch for ch in text.upper() if "A" <= ch <= "Z")


def to_numbers(text):
    """Turn cleaned text into numbers, A = 0 ... Z = 25.

    >>> to_numbers("ABZ")
    [0, 1, 25]
    """
    return [ord(ch) - ord("A") for ch in text]


def to_text(numbers):
    """Turn numbers back into letters, reducing each one mod 26 first.

    >>> to_text([0, 1, 25, 26, -1])
    'ABZAZ'
    """
    return "".join(ALPHABET[n % M] for n in numbers)