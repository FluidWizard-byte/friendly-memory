"""
cryptomath.primes -- primality tests and random primes.

Three tests for "is n prime?", plus the Solovay-Strassen test:

    trial_division(n)          certain answer, but slow for big n
    fermat_test(n, rounds)     a^(n-1) = 1 (mod n) for random a
    miller_rabin(n, rounds)    a stronger version of Fermat's test
    solovay_strassen(n, rounds) compares a^((n-1)/2) with the Jacobi symbol
    is_prime(n, method)        one entry point
    random_prime(bits)         a random prime with exactly `bits` bits

Fermat, Miller-Rabin and Solovay-Strassen are probabilistic: "composite" is
always right, "prime" is right with very high probability.
"""

import random

from cryptomath.basics import mod_pow

# A secure source of randomness (from the operating system).
_secure = random.SystemRandom()

SMALL_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]


def trial_division(n):
    """Prime test by dividing by every odd number up to sqrt(n).

    Always correct, but about sqrt(n)/2 divisions: hopeless for RSA sizes.

    >>> trial_division(97), trial_division(91)
    (True, False)
    """
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def fermat_test(n, rounds=20, rng=_secure):
    """Fermat test: if n is prime, a^(n-1) = 1 (mod n) for every a not divisible by n.

    A random a breaking that rule proves n composite. Weakness: Carmichael
    numbers (561 = 3 * 11 * 17, ...) pass for every a coprime to them.

    >>> fermat_test(97)
    True
    """
    if n < 4:
        return n in (2, 3)
    for _ in range(rounds):
        a = rng.randrange(2, n - 1)
        if mod_pow(a, n - 1, n) != 1:
            return False  # a is a witness: n is certainly composite
    return True


def miller_rabin(n, rounds=20, rng=_secure):
    """Miller-Rabin test.

    Write n - 1 = 2^s * d with d odd. For a prime n, the sequence
    a^d, a^(2d), a^(4d), ..., a^(n-1) (mod n) either starts at 1 or reaches
    -1 at some point, because the only square roots of 1 mod a prime are
    1 and -1. A random a that breaks this proves n composite.

    >>> miller_rabin(561)
    False
    """
    if n < 4:
        return n in (2, 3)
    if n % 2 == 0:
        return False
    s, d = 0, n - 1
    while d % 2 == 0:
        s, d = s + 1, d // 2
    for _ in range(rounds):
        a = rng.randrange(2, n - 1)
        x = mod_pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False  
    return True


def jacobi(a, n):
    """Jacobi symbol (a / n) for odd n > 0. Returns -1, 0 or 1.

    Computed with quadratic reciprocity, without factoring n:
      * pull out factors of 2:  (2 / n) = -1 when n = 3 or 5 (mod 8), else 1
      * flip: (a / n) = (n / a), with a minus sign when a = n = 3 (mod 4)

    >>> jacobi(2, 7), jacobi(3, 7), jacobi(7, 21)
    (1, -1, 0)
    """
    if n <= 0 or n % 2 == 0:
        raise ValueError("n must be a positive odd number.")
    a %= n
    result = 1
    while a != 0:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                result = -result
        a, n = n, a  # quadratic reciprocity
        if a % 4 == 3 and n % 4 == 3:
            result = -result
        a %= n
    return result if n == 1 else 0


def solovay_strassen(n, rounds=20, rng=_secure):
    """Solovay-Strassen test.

    Euler's criterion: for a prime n, a^((n-1)/2) = (a / n) (mod n), where
    (a / n) is the Jacobi symbol. For a composite n at least half of all a
    break this, so each round at least halves the chance of a wrong answer.

    >>> solovay_strassen(561)
    False
    """
    if n < 4:
        return n in (2, 3)
    if n % 2 == 0:
        return False
    for _ in range(rounds):
        a = rng.randrange(2, n - 1)
        symbol = jacobi(a, n)
        if symbol == 0 or mod_pow(a, (n - 1) // 2, n) != symbol % n:
            return False
    return True


METHODS = {
    "trial": trial_division,
    "fermat": fermat_test,
    "miller-rabin": miller_rabin,
    "solovay-strassen": solovay_strassen,
}


def is_prime(n, method="miller-rabin"):
    """Test n for primality with the chosen method (see METHODS).

    Small primes are checked first: this answers small n directly and
    rejects most composites with one cheap division.

    >>> is_prime(2**61 - 1)
    True
    """
    if method not in METHODS:
        raise ValueError(f"Unknown method. Choose one of: {', '.join(METHODS)}.")
    if n < 2:
        return False
    for p in SMALL_PRIMES:
        if n % p == 0:
            return n == p
    return METHODS[method](n)


def random_prime(bits, rng=_secure):
    """A random prime with exactly `bits` bits, i.e. 2^(bits-1) <= p < 2^bits.

    Picks random odd numbers in that range (with the top bit set) until one
    passes Miller-Rabin. By the prime number theorem about 1 in every
    0.35 * bits odd numbers is prime.
    """
    if bits < 2:
        raise ValueError("A prime needs at least 2 bits.")
    if bits == 2:
        return rng.choice([2, 3])
    while True:
        candidate = rng.getrandbits(bits) | (1 << (bits - 1)) | 1
        if is_prime(candidate):
            return candidate