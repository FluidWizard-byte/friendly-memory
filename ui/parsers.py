"""
Parsers turn the text a user typed into a checked value.

"""

from classical.text import clean
from cryptomath.basics import gcd


def integer(raw):
    """Any whole number, e.g. '7' or ' -3 '."""
    try:
        return int(raw.strip())
    except ValueError:
        raise ValueError("Please enter a whole number.") from None


def positive_integer(raw):
    """A whole number of at least 1."""
    n = integer(raw)
    if n < 1:
        raise ValueError("Please enter a number of at least 1.")
    return n


def modulus(raw):
    """A whole number of at least 2, for use as a modulus."""
    n = integer(raw)
    if n < 2:
        raise ValueError("The modulus must be at least 2.")
    return n


def letters(raw):
    """Text for classical ciphers: returns only A-Z, uppercased."""
    text = clean(raw)
    if not text:
        raise ValueError("The text must contain at least one letter A-Z.")
    return text


def coprime_to(m):
    """Build a parser that accepts whole numbers sharing no factor with m."""

    def parse(raw):
        n = integer(raw)
        if gcd(n, m) != 1:
            raise ValueError(f"{n} shares a factor with {m}. Try again.")
        return n

    return parse