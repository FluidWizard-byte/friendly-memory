"""
RSA public-key encryption.

Key generation:
    1. pick two random primes p and q of `bits` bits each
    2. n = p * q,  phi = (p - 1)(q - 1)
    3. e = 65537 (must share no factor with phi)
    4. d = e^-1 mod phi
Public key (n, e); private key d (with p and q kept secret).

    encrypt:  c = m^e mod n
    decrypt:  m = c^d mod n

It works because e*d = 1 + k*phi, and m^phi = 1 (mod n) by Euler's
theorem, so (m^e)^d = m * (m^phi)^k = m (mod n).
"""

from typing import NamedTuple

from cryptomath.basics import find_mod_inverse, gcd, mod_pow
from cryptomath.encoding import int_to_text, text_to_int
from cryptomath.primes import random_prime
from ui.parsers import integer, positive_integer
from ui.spec import Algorithm, Param, Tool

DEFAULT_E = 65537


class Keys(NamedTuple):
    n: int
    e: int
    d: int
    p: int
    q: int


def generate_keys(bits=512, e=DEFAULT_E):
    """Make an RSA key pair from two random `bits`-bit primes."""
    if bits < 16:
        raise ValueError("Use at least 16 bits per prime.")
    while True:
        p = random_prime(bits)
        q = random_prime(bits)
        phi = (p - 1) * (q - 1)
        if p != q and gcd(e, phi) == 1:
            return Keys(p * q, e, find_mod_inverse(e, phi), p, q)


def encrypt_number(m, e, n):
    """c = m^e mod n. The message number must be smaller than n."""
    if not 0 <= m < n:
        raise ValueError("The message is too long for this key: it must be below n.")
    return mod_pow(m, e, n)


def decrypt_number(c, d, n):
    """m = c^d mod n."""
    return mod_pow(c, d, n)


def encrypt_text(text, e, n):
    """Encrypt a short text: turn it into a number, then c = m^e mod n."""
    return encrypt_number(text_to_int(text), e, n)


def decrypt_text(c, d, n):
    """Decrypt to a number, then turn the number back into text."""
    return int_to_text(decrypt_number(c, d, n))


# ------------------------------------------------------------ menu description


def show_keys(keys):
    return (
        f"p = {keys.p}\nq = {keys.q}\n\n"
        f"Public key:\n  n = {keys.n}\n  e = {keys.e}\n\n"
        f"Private key:\n  d = {keys.d}"
    )


def demo(text, bits):
    """Generate keys, encrypt the text, decrypt it again."""
    keys = generate_keys(bits)
    c = encrypt_text(text, keys.e, keys.n)
    return keys, text_to_int(text), c, decrypt_text(c, keys.d, keys.n)


def show_demo(result):
    keys, m, c, back = result
    return (
        show_keys(keys) + f"\n\nMessage as a number m = {m}\n"
        f"Ciphertext c = m^e mod n = {c}\n"
        f"Decrypted: c^d mod n = {back!r}"
    )


TEXT_PARAM = Param("text", "Enter a short message", str)
N = Param("n", "Enter n", positive_integer)

ALGORITHM = Algorithm(
    name="RSA",
    summary="Public-key encryption: anyone can encrypt with (n, e);\n"
    "only the holder of d can decrypt.",
    tools=[
        Tool(
            name="Full demo: keys, encrypt, decrypt",
            description="Makes a key pair, encrypts your message and decrypts it.",
            params=[TEXT_PARAM, Param("bits", "Bits per prime", positive_integer)],
            run=demo,
            show=show_demo,
            example={"text": "Meet at noon", "bits": "256"},
        ),
        Tool(
            name="Generate keys",
            description="Two random primes of the given size, then n, e and d.",
            params=[Param("bits", "Bits per prime", positive_integer)],
            run=generate_keys,
            show=show_keys,
            example={"bits": "64"},
        ),
        Tool(
            name="Encrypt a message",
            description="c = m^e mod n, where m is the message as a number.\n"
            "The message number must be smaller than n.",
            params=[TEXT_PARAM, Param("e", "Enter e", positive_integer), N],
            run=encrypt_text,
            example={"text": "A", "e": "17", "n": "3233"},  # p = 61, q = 53
        ),
        Tool(
            name="Decrypt a message",
            description="m = c^d mod n, then m is turned back into text.",
            params=[
                Param("c", "Enter the ciphertext c", integer),
                Param("d", "Enter d", positive_integer),
                N,
            ],
            run=decrypt_text,
            example={"c": "2790", "d": "2753", "n": "3233"},
        ),
    ],
)


if __name__ == "__main__":
    from ui.menu import launch, run_algorithm

    launch(run_algorithm, ALGORITHM)