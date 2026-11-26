"""
cryptomath.roots -- primitive roots.

g is a primitive root mod n when its powers g, g^2, g^3, ... run through
every number coprime to n before returning to 1; in other words the
multiplicative order of g is phi(n). Primitive roots are the bases used in
Diffie-Hellman and ElGamal.

    prime_factors(n)              distinct primes dividing n (trial division)
    euler_phi(n)                  how many of 1..n are coprime to n
    multiplicative_order(g, n)    smallest k > 0 with g^k = 1 (mod n)
    is_primitive_root(g, n)       the handout's "verify a is a primitive root"
    find_primitive_root(n)        the smallest primitive root mod n

"""

from cryptomath.basics import gcd, mod_pow


def prime_factors(n):
    """Distinct prime factors of n, smallest first, by trial division.

    Fine for numbers up to about 10^12; later stages give faster methods.

    >>> prime_factors(360)
    [2, 3, 5]
    """
    if n < 1:
        raise ValueError("n must be at least 1.")
    factors = []
    d = 2
    while d * d <= n:
        if n % d == 0:
            factors.append(d)
            while n % d == 0:
                n //= d
        d += 1 if d == 2 else 2  
    if n > 1:
        factors.append(n)
    return factors


def euler_phi(n, factors=None):
    """Euler's phi: phi(n) = n * product of (1 - 1/p) over primes p dividing n.

    >>> euler_phi(26)
    12
    """
    if factors is None:
        factors = prime_factors(n)
    result = n
    for p in factors:
        result = result // p * (p - 1)
    return result


def multiplicative_order(g, n):
    """Smallest k > 0 with g^k = 1 (mod n). Slow for large n: tries each k.

    >>> multiplicative_order(2, 7)
    3
    """
    if gcd(g, n) != 1:
        raise ValueError(f"{g} and {n} share a factor, so {g} has no order mod {n}.")
    value, k = g % n, 1
    while value != 1:
        value = value * g % n
        k += 1
    return k


def is_primitive_root(g, n, phi=None, phi_factors=None):
    """True if g is a primitive root mod n.

    phi and its prime factors can be passed in when they are already known
    (ElGamal uses safe primes p = 2q + 1, where phi = 2q is easy to factor).

    >>> is_primitive_root(3, 7)
    True
    >>> is_primitive_root(2, 7)
    False
    """
    if n < 2:
        raise ValueError("n must be at least 2.")
    if gcd(g, n) != 1:
        return False
    if phi is None:
        phi = euler_phi(n)
    if phi_factors is None:
        phi_factors = prime_factors(phi)
    return all(mod_pow(g, phi // q, n) != 1 for q in phi_factors)


def find_primitive_root(n):
    """The smallest primitive root mod n, or ValueError if n has none.

    >>> find_primitive_root(23)
    5
    """
    phi = euler_phi(n)
    phi_factors = prime_factors(phi)
    for g in range(1, n):
        if is_primitive_root(g, n, phi, phi_factors):
            return g
    raise ValueError(f"{n} has no primitive root.")