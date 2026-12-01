"""
Arithmetic in the finite field GF(2^8), as used by AES.

An element is a byte b7 b6 ... b0, read as the polynomial
b7 x^7 + ... + b1 x + b0 with 0 or 1.

    add       XOR (coefficients are added mod 2, so 1 + 1 = 0)
    multiply  multiply the polynomials, then reduce modulo the AES
              polynomial m(x) = x^8 + x^4 + x^3 + x + 1  (0x11B)
    inverse   the b with a * b = 1 (every non-zero byte has one)

m(x) is irreducible, these 256 bytes form a field.
"""

AES_POLYNOMIAL = 0x11B


def gf_add(a, b):
    """Addition in GF(2^8) is XOR.

    >>> hex(gf_add(0x57, 0x83))
    '0xd4'
    """
    return a ^ b


def xtime(a):
    """Multiply by x (shift left), reducing by m(x) if the result has 9 bits."""
    a <<= 1
    if a & 0x100:
        a ^= AES_POLYNOMIAL
    return a


def gf_multiply(a, b):
    """Multiply two bytes in GF(2^8).

    For every 1 bit of b, add (XOR) the matching shifted copy of a.

    >>> hex(gf_multiply(0x57, 0x83))
    '0xc1'
    """
    result = 0
    while b:
        if b & 1:
            result ^= a
        a = xtime(a)
        b >>= 1
    return result


def gf_power(a, n):
    """a^n in GF(2^8) by square-and-multiply."""
    result = 1
    while n:
        if n & 1:
            result = gf_multiply(result, a)
        a = gf_multiply(a, a)
        n >>= 1
    return result


def gf_inverse(a):
    """Multiplicative inverse. The non-zero bytes form a group of order 255,
    so a^255 = 1 and a^254 = a^-1.

    >>> hex(gf_inverse(0x53))
    '0xca'
    """
    if a == 0:
        return 0
    return gf_power(a, 254)