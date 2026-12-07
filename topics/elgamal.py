"""
ElGamal public-key encryption (based on discrete logarithms).

Setup: a large prime p and a primitive root alpha mod p.
Key generation: pick a secret a, publish beta = alpha^a mod p.
    Public key (p, alpha, beta), private key a.

Encrypt a number m < p: pick a fresh random k and send
    r = alpha^k mod p,   t = beta^k * m mod p
Decrypt:  m = t * (r^a)^-1 mod p,
because r^a = alpha^(k*a) = beta^k, which cancels the mask on m.

A "safe prime" p = 2q + 1 (q also prime) is used, so p - 1 = 2q and a
primitive root is easy to check: g is one when g^2 != 1 and g^q != 1.
"""

import random
from typing import NamedTuple

from cryptomath.basics import find_mod_inverse, mod_pow
from cryptomath.encoding import int_to_text, text_to_int
from cryptomath.primes import is_prime, random_prime
from cryptomath.roots import is_primitive_root
from ui.parsers import integer, positive_integer
from ui.spec import Algorithm, Param, Tool

_secure = random.SystemRandom()


class Keys(NamedTuple):
    p: int
    alpha: int
    beta: int
    a: int


def safe_prime(bits):
    """A prime p = 2q + 1 with q prime and p of `bits` bits."""
    if bits < 3:
        raise ValueError("Use at least 3 bits.")
    while True:
        q = random_prime(bits - 1)
        p = 2 * q + 1
        if is_prime(p):
            return p


def primitive_root_of_safe_prime(p):
    """The smallest primitive root of a safe prime p = 2q + 1."""
    q = (p - 1) // 2
    for g in range(2, p):
        if is_primitive_root(g, p, phi=p - 1, phi_factors=[2, q]):
            return g
    raise ValueError(f"{p} has no primitive root.")


def generate_keys(bits=128):
    """Make an ElGamal key pair with a `bits`-bit safe prime."""
    p = safe_prime(bits)
    alpha = primitive_root_of_safe_prime(p)
    a = _secure.randrange(2, p - 1)
    return Keys(p, alpha, mod_pow(alpha, a, p), a)


def encrypt_number(m, p, alpha, beta, k=None):
    """(r, t) = (alpha^k, beta^k * m) mod p, with a random k unless one is given."""
    if not 0 < m < p:
        raise ValueError("The message number must be between 1 and p - 1.")
    if k is None:
        k = _secure.randrange(2, p - 1)
    return mod_pow(alpha, k, p), mod_pow(beta, k, p) * m % p


def decrypt_number(r, t, a, p):
    """m = t * (r^a)^-1 mod p."""
    return t * find_mod_inverse(mod_pow(r, a, p), p) % p


# ------------------------------------------------------------ menu description


def show_keys(keys):
    return (
        f"Public key:\n  p = {keys.p}\n  alpha = {keys.alpha}\n  beta = {keys.beta}\n\n"
        f"Private key:\n  a = {keys.a}"
    )


def demo(text, bits):
    """Generate keys, encrypt the text, decrypt it again."""
    keys = generate_keys(bits)
    m = text_to_int(text)
    r, t = encrypt_number(m, keys.p, keys.alpha, keys.beta)
    return keys, m, r, t, int_to_text(decrypt_number(r, t, keys.a, keys.p))


def show_demo(result):
    keys, m, r, t, back = result
    return (
        show_keys(keys) + f"\n\nMessage as a number m = {m}\n"
        f"Ciphertext: r = {r}\n            t = {t}\n"
        f"Decrypted: {back!r}"
    )


def show_pair(pair):
    r, t = pair
    return f"r = {r}\nt = {t}"


P_PARAM = Param("p", "Enter the prime p", positive_integer)

ALGORITHM = Algorithm(
    name="ElGamal",
    summary="Public-key encryption whose security rests on discrete logarithms.",
    tools=[
        Tool(
            name="Full demo: keys, encrypt, decrypt",
            description="Makes a key pair, encrypts your message and decrypts it.\n"
            "The message must fit below p (about bits/8 characters).",
            params=[
                Param("text", "Enter a short message", str),
                Param("bits", "Bits in p", positive_integer),
            ],
            run=demo,
            show=show_demo,
            example={"text": "Meet at noon", "bits": "128"},
        ),
        Tool(
            name="Generate keys",
            description="A safe prime p, a primitive root alpha, a secret a, beta.",
            params=[Param("bits", "Bits in p", positive_integer)],
            run=generate_keys,
            show=show_keys,
            example={"bits": "64"},
        ),
        Tool(
            name="Encrypt a number (with a chosen k)",
            description="r = alpha^k mod p,  t = beta^k * m mod p.\n"
            "The example: p = 23, alpha = 5, secret a = 6, so beta = 8.",
            params=[
                Param("m", "Message number m", positive_integer),
                P_PARAM,
                Param("alpha", "Enter alpha", positive_integer),
                Param("beta", "Enter beta", positive_integer),
                Param("k", "Random k", positive_integer),
            ],
            run=encrypt_number,
            show=show_pair,
            example={"m": "10", "p": "23", "alpha": "5", "beta": "8", "k": "3"},
        ),
        Tool(
            name="Decrypt a number",
            description="m = t * (r^a)^-1 mod p.",
            params=[
                Param("r", "Enter r", integer),
                Param("t", "Enter t", integer),
                Param("a", "Private key a", positive_integer),
                P_PARAM,
            ],
            run=decrypt_number,
            example={"r": "10", "t": "14", "a": "6", "p": "23"},
        ),
    ],
)


if __name__ == "__main__":
    from ui.menu import launch, run_algorithm

    launch(run_algorithm, ALGORITHM)