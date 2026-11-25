"""
cryptomath.basics -- the core modular-arithmetic functions.

    gcd(a, b)                         greatest common divisor
    extended_gcd(a, b)                (g, x, y) with a*x + b*y = g
    find_mod_inverse(a, n)            x with a*x = 1 (mod n)
    solve_linear_congruence(a, b, n)  every x with a*x = b (mod n)
    mod_pow(base, exp, n)             base**exp mod n, fast

"""


def gcd(a, b):
    """Greatest common divisor, by the Euclidean algorithm.

    Uses gcd(a, b) = gcd(b, a mod b) until the second number is 0.

    >>> gcd(252, 105)
    21
    >>> gcd(-84, 36)
    12
    """
    a, b = abs(a), abs(b)
    while b != 0:
        a, b = b, a % b
    return a


def extended_gcd(a, b):
    """Extended Euclidean algorithm: return (g, x, y) with a*x + b*y = g = gcd(a, b).

    >>> extended_gcd(240, 46)
    (2, -9, 47)
    """
    prev_remainder, remainder = a, b
    prev_coef_a, coef_a = 1, 0  # a*1 + b*0 = a
    prev_coef_b, coef_b = 0, 1  # a*0 + b*1 = b

    while remainder != 0:
        quotient = prev_remainder // remainder
        # new row = (row two up) - quotient * (row one up), for every column
        prev_remainder, remainder = remainder, prev_remainder - quotient * remainder
        prev_coef_a, coef_a = coef_a, prev_coef_a - quotient * coef_a
        prev_coef_b, coef_b = coef_b, prev_coef_b - quotient * coef_b

    if prev_remainder < 0:  # negative inputs: flip signs so the gcd is positive
        prev_remainder, prev_coef_a, prev_coef_b = (
            -prev_remainder,
            -prev_coef_a,
            -prev_coef_b,
        )
    return prev_remainder, prev_coef_a, prev_coef_b


def find_mod_inverse(a, n):
    """Return x in 0..n-1 with a*x = 1 (mod n).

    From a*x + n*y = 1, reducing mod n gives a*x = 1. This only exists
    when gcd(a, n) = 1; otherwise ValueError is raised.

    >>> find_mod_inverse(9, 26)
    3
    """
    if n <= 1:
        raise ValueError("The modulus must be greater than 1.")
    g, x, _ = extended_gcd(a % n, n)
    if g != 1:
        raise ValueError(f"{a} has no inverse mod {n} because gcd({a}, {n}) = {g}.")
    return x % n


def solve_linear_congruence(a, b, n):
    """Return every x in 0..n-1 with a*x = b (mod n), smallest first.

    Let d = gcd(a, n). If d does not divide b there is no solution.
    Otherwise divide a, b and n by d; the smaller congruence has one
    solution x0, and the full list is x0, x0 + n/d, x0 + 2n/d, ... (d of them).

    >>> solve_linear_congruence(4, 6, 10)
    [4, 9]
    >>> solve_linear_congruence(4, 5, 10)
    []
    """
    if n <= 1:
        raise ValueError("The modulus must be greater than 1.")
    a, b = a % n, b % n
    d = gcd(a, n)
    if b % d != 0:
        return []
    step = n // d
    if step == 1:  
        return list(range(n))
    x0 = (b // d) * find_mod_inverse(a // d, step) % step
    return [x0 + k * step for k in range(d)]


def mod_pow(base, exp, n):
    """Return base**exp mod n by square-and-multiply.

    Reads the exponent's bits from right to left. The base is squared at
    every step and multiplied into the result when the bit is 1, so about
    2*log2(exp) multiplications are needed instead of exp of them.
    A negative exponent uses the inverse of base.

    >>> mod_pow(3, 13, 7)
    3
    >>> mod_pow(2, 10, 1000)
    24
    """
    if n <= 0:
        raise ValueError("The modulus must be positive.")
    if n == 1:
        return 0
    if exp < 0:
        base, exp = find_mod_inverse(base, n), -exp
    result = 1
    base %= n
    while exp > 0:
        if exp & 1:  # lowest bit is 1
            result = result * base % n
        base = base * base % n
        exp >>= 1  # move to the next bit
    return result

