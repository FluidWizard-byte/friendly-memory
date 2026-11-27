"""
cryptomath.factoring -- splitting a composite number into factors.

    integer_sqrt(n)            floor(sqrt(n)) for any size of n
    fermat_factor(n)           good when the two factors are close together
    pollard_rho(n)             good when n has a smallish factor
    pollard_p_minus_1(n, B)    good when p - 1 has only small prime factors
    squfof(n)                  Shanks's square forms (continued fractions)
    factor(n, method)          factor n using m method
    factorize(n, method)       the full prime factorization, smallest first

Each method may fail on some inputs (it then raises ValueError)
"""

import random

from cryptomath.basics import gcd, mod_pow
from cryptomath.primes import is_prime

_rng = random.Random()


def integer_sqrt(n):
    """floor(sqrt(n)) by Newton's method, exact for numbers of any size.

    >>> integer_sqrt(99), integer_sqrt(100)
    (9, 10)
    """
    if n < 0:
        raise ValueError("Cannot take the square root of a negative number.")
    if n < 2:
        return n
    x = 1 << ((n.bit_length() + 1) // 2) 
    while True:
        y = (x + n // x) // 2
        if y >= x:
            return x
        x = y


def is_square(n):
    """True if n is a perfect square."""
    return n >= 0 and integer_sqrt(n) ** 2 == n


def check_composite(n):
    """Raise ValueError unless n is a composite number."""
    if n < 4 or is_prime(n):
        raise ValueError(f"{n} is not composite, so there is nothing to factor.")


def fermat_factor(n, max_steps=1_000_000):
    """Fermat's method: find x, y with n = x^2 - y^2 = (x - y)(x + y).

    Start at x = ceil(sqrt(n)) and increase x until x^2 - n is a square y^2.
    Fast when the two factors are close; slow when they are far apart.

    >>> fermat_factor(5959)
    59
    """
    check_composite(n)
    if n % 2 == 0:
        return 2
    x = integer_sqrt(n)
    if x * x < n:
        x += 1
    for _ in range(max_steps):
        y_squared = x * x - n
        if is_square(y_squared):
            return x - integer_sqrt(y_squared)
        x += 1
    raise ValueError("Fermat's method gave up: the factors are too far apart.")


def pollard_rho(n, max_tries=20, rng=_rng):
    """Pollard's rho: walk x -> x^2 + c (mod n) until the walk repeats mod p.

    The sequence mod an unknown factor p must cycle after about sqrt(p)
    steps. Floyd's method moves a "tortoise" one step and a "hare" two
    steps; when they meet mod p, gcd(tortoise - hare, n) reveals p.

    >>> pollard_rho(8051) in (83, 97)
    True
    """
    check_composite(n)
    if n % 2 == 0:
        return 2
    for _ in range(max_tries):
        c = rng.randrange(1, n)
        tortoise = hare = rng.randrange(0, n)
        d = 1
        while d == 1:
            tortoise = (tortoise * tortoise + c) % n
            hare = (hare * hare + c) % n
            hare = (hare * hare + c) % n
            d = gcd(tortoise - hare, n)
        if d != n:
            return d
    raise ValueError("Pollard rho failed; try again or use another method.")


def pollard_p_minus_1(n, bound=100_000):
    """Pollard's p - 1 method.

    Compute a = 2^(2 * 3 * 4 * ... * B) mod n. If some prime factor p of n
    has p - 1 made only of small primes (all at most B), then p - 1 divides
    that exponent, so a = 1 (mod p) by Fermat's little theorem and
    gcd(a - 1, n) is a multiple of p.

    >>> pollard_p_minus_1(547 * 200087)   # 546 = 2*3*7*13, 200086 = 2*100043
    547
    """
    check_composite(n)
    a = 2
    for j in range(2, bound + 1):
        a = mod_pow(a, j, n)
        d = gcd(a - 1, n)
        if 1 < d < n:
            return d
        if d == n:
            break  
    raise ValueError(
        "Pollard p - 1 failed: no factor p has p - 1 built from small primes."
    )


_SQUFOF_MULTIPLIERS = [1, 3, 5, 7, 11, 15, 21, 33, 35, 55, 77, 105, 165, 231, 385, 1155]


def squfof(n):
    """Shanks's square forms factorization (SQUFOF).

    Expands sqrt(k*n) as a continued fraction. Its denominators Q_i satisfy
    P_i^2 - k*n = -Q_(i-1) * Q_i. When some Q_i (at an even step) is a
    perfect square r^2, a second run from that point ends with a Q that
    shares a factor with n, found with one gcd.
    Works best for n up to about 10^20.

    >>> squfof(11111)
    41
    """
    check_composite(n)
    if n % 2 == 0:
        return 2
    if is_square(n):
        return integer_sqrt(n)
    for k in _SQUFOF_MULTIPLIERS:
        d = k * n
        p0 = integer_sqrt(d)
        if p0 * p0 == d:
            continue
        # Forward cycle: look for a square Q at an even step.
        p_prev, p = p0, p0
        q_prev, q = 1, d - p0 * p0
        limit = 3 * 2 * integer_sqrt(2 * integer_sqrt(d))
        root = None
        for i in range(2, limit):
            b = (p0 + p) // q
            p_prev, p = p, b * q - p
            q_prev, q = q, q_prev + b * (p_prev - p)
            if i % 2 == 0 and is_square(q):
                root = integer_sqrt(q)
                break
        if root is None:
            continue
        # Reverse cycle: start from the square root and run until P repeats.
        b = (p0 - p) // root
        p = b * root + p
        q_prev, q = root, (d - p * p) // root
        while True:
            b = (p0 + p) // q
            p_prev, p = p, b * q - p
            q_prev, q = q, q_prev + b * (p_prev - p)
            if p == p_prev:
                break
        f = gcd(n, q_prev)
        if 1 < f < n:
            return f
    raise ValueError("SQUFOF failed for every multiplier; try another method.")


METHODS = {
    "fermat": fermat_factor,
    "rho": pollard_rho,
    "p-1": pollard_p_minus_1,
    "squfof": squfof,
}


def factor(n, method="rho"):
    if method not in METHODS:
        raise ValueError(f"Unknown method. Choose one of: {', '.join(METHODS)}.")
    return METHODS[method](n)


def factorize(n, method="rho"):
    """Full prime factorization of n (with repeats), smallest first.

    >>> factorize(360)
    [2, 2, 2, 3, 3, 5]
    """
    if n < 2:
        raise ValueError("n must be at least 2.")
    primes = []
    for p in (2, 3, 5, 7, 11, 13):
        while n % p == 0:
            primes.append(p)
            n //= p
    pieces = [n] if n > 1 else []
    while pieces:
        piece = pieces.pop()
        if is_prime(piece):
            primes.append(piece)
        else:
            f = factor(piece, method)
            pieces += [f, piece // f]
    return sorted(primes)