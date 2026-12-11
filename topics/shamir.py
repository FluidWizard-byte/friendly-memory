"""
Shamir secret sharing: split a secret into w shares so that any t of them
recover it, while t - 1 shares reveal nothing.

Split: choose a random polynomial of degree t - 1 whose constant term is
the secret,
    f(x) = s + a_1 x + a_2 x^2 + ... + a_(t-1) x^(t-1)   (mod p),
and hand out the points (1, f(1)), (2, f(2)), ..., (w, f(w)).

Recover: t points fix a polynomial of degree t - 1, so f(0) = s can be
rebuilt by Lagrange interpolation:
    s = sum over shares i of  y_i * product over j != i of  x_j / (x_j - x_i)
with all divisions done by modular inverses mod p.

Why t - 1 shares reveal nothing: for EVERY possible secret there is exactly
one polynomial through those t - 1 points and (0, secret).

The prime p = 2^127 - 1 holds secrets up to 15 characters of text.
"""

import random

from cryptomath.basics import find_mod_inverse
from cryptomath.encoding import int_to_text, text_to_int
from ui.parsers import positive_integer
from ui.spec import Algorithm, Param, Tool

PRIME = 2**127 - 1
_secure = random.SystemRandom()


def evaluate(coefficients, x, p):
    """f(x) mod p for f = c_0 + c_1 x + ..., using Horner's rule."""
    value = 0
    for c in reversed(coefficients):
        value = (value * x + c) % p
    return value


def split(secret, threshold, shares, p=PRIME, rng=_secure):
    """Return `shares` points (x, f(x)); any `threshold` of them give the secret."""
    if not 1 <= threshold <= shares:
        raise ValueError("Need 1 <= threshold <= number of shares.")
    if shares >= p:
        raise ValueError("Too many shares for this prime.")
    if not 0 <= secret < p:
        raise ValueError("The secret is too big for the prime.")
    coefficients = [secret] + [rng.randrange(p) for _ in range(threshold - 1)]
    return [(x, evaluate(coefficients, x, p)) for x in range(1, shares + 1)]


def recover(points, p=PRIME):
    """Rebuild f(0) from points by Lagrange interpolation mod p.

    >>> recover(split(1234, 3, 5)[1:4])
    1234
    """
    xs = [x for x, _ in points]
    if len(set(xs)) != len(xs):
        raise ValueError("Each share must have a different x.")
    secret = 0
    for i, (x_i, y_i) in enumerate(points):
        numerator, denominator = 1, 1
        for j, (x_j, _) in enumerate(points):
            if j != i:
                numerator = numerator * x_j % p
                denominator = denominator * (x_j - x_i) % p
        secret = (secret + y_i * numerator * find_mod_inverse(denominator, p)) % p
    return secret


def split_text(secret, threshold, shares):
    """Split a short text secret (up to 15 characters)."""
    number = text_to_int(secret)
    if number >= PRIME:
        raise ValueError("The secret is too long: use at most 15 characters.")
    return split(number, threshold, shares)


def recover_text(points):
    return int_to_text(recover(points))


# ------------------------------------------------------------ menu description


def parse_shares(raw):
    """Shares typed as x:y pairs separated by commas, e.g. '1:9271, 3:4410'."""
    try:
        points = []
        for item in raw.split(","):
            x, y = item.split(":")
            points.append((int(x), int(y)))
    except ValueError:
        raise ValueError("Type shares as x:y pairs separated by commas.") from None
    if not points:
        raise ValueError("Enter at least one share.")
    return points


def show_shares(points):
    return "\n".join(f"  share {x}:  {x}:{y}" for x, y in points)


EXAMPLE_SHARES = split_text("open sesame", 3, 5)
EXAMPLE_INPUT = ", ".join(f"{x}:{y}" for x, y in EXAMPLE_SHARES[1:4])

ALGORITHM = Algorithm(
    name="Shamir secret sharing",
    summary="Split a secret into w shares; any t of them recover it.",
    tools=[
        Tool(
            name="Split a secret",
            description="Makes w shares of a short text (up to 15 characters).\n"
            "Any t shares recover it; fewer reveal nothing.",
            params=[
                Param("secret", "Secret text", str),
                Param("threshold", "Shares needed (t)", positive_integer),
                Param("shares", "Shares to make (w)", positive_integer),
            ],
            run=split_text,
            show=show_shares,
            example={"secret": "open sesame", "threshold": "3", "shares": "5"},
        ),
        Tool(
            name="Recover a secret",
            description="Enter at least t shares as x:y pairs separated by commas.\n"
            "The example uses shares 2, 3 and 4 of 'open sesame'.",
            params=[Param("points", "Shares", parse_shares)],
            run=recover_text,
            example={"points": EXAMPLE_INPUT},
        ),
    ],
)


if __name__ == "__main__":
    from ui.menu import launch, run_algorithm

    launch(run_algorithm, ALGORITHM)