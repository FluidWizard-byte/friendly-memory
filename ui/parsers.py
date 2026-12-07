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

def matrix(raw):
    """A square matrix typed as rows separated by ';', e.g. '1 2; 3 4'."""
    try:
        rows = [
            [int(x) for x in row.replace(",", " ").split()] for row in raw.split(";")
        ]
    except ValueError:
        raise ValueError(
            "Use whole numbers, rows separated by ';', e.g. 1 2; 3 4"
        ) from None
    if not rows or any(len(row) != len(rows) for row in rows):
        raise ValueError("The matrix must be square, e.g. 1 2; 3 4")
    return rows

def one_of(options):
    """Build a parser that accepts one of the given words (case-insensitive)."""

    def parse(raw):
        word = raw.strip().lower()
        if word not in options:
            raise ValueError(f"Please type one of: {', '.join(options)}.")
        return word

    return parse

def bits(length):
    """Build a parser for a string of exactly `length` zeros and ones."""

    def parse(raw):
        text = raw.strip().replace(" ", "")
        if len(text) != length or any(ch not in "01" for ch in text):
            raise ValueError(f"Please enter exactly {length} bits (0s and 1s).")
        return text

    return parse

def hex_block(bit_count):
    """Build a parser for exactly bit_count bits written in hexadecimal."""
    digits = bit_count // 4

    def parse(raw):
        text = raw.strip().replace(" ", "").upper()
        if len(text) != digits or any(ch not in "0123456789ABCDEF" for ch in text):
            raise ValueError(f"Please enter exactly {digits} hex digits (0-9, A-F).")
        return text

    return parse

def bit_string(raw):
    """Any non-empty string of 0s and 1s (spaces are ignored)."""
    text = raw.strip().replace(" ", "")
    if not text or any(ch not in "01" for ch in text):
        raise ValueError("Please enter only 0s and 1s, e.g. 10100.")
    return text


def hex_string(raw):
    """Any non-empty hex string with an even number of digits (whole bytes)."""
    text = raw.strip().replace(" ", "").upper()
    if not text or len(text) % 2 or any(ch not in "0123456789ABCDEF" for ch in text):
        raise ValueError("Please enter hex digits (0-9, A-F), two per byte.")
    return text