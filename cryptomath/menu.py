"""
Menu description for the cryptomath library.

"""
from cryptomath import factoring, primes
from cryptomath.basics import (
    extended_gcd,
    find_mod_inverse,
    gcd,
    mod_pow,
    solve_linear_congruence,
)
from cryptomath.matrix import matrix_inverse_mod
from cryptomath.roots import find_primitive_root, is_primitive_root
from ui.parsers import integer, matrix, modulus, one_of, positive_integer
from ui.spec import Algorithm, Param, Tool


def show_extended_gcd(result):
    g, x, y = result
    return f"gcd = {g}\nx = {x}\ny = {y}"


def show_solutions(solutions):
    if not solutions:
        return "No solutions."
    return ", ".join(str(x) for x in solutions)


A = Param("a", "Enter a", integer)
B = Param("b", "Enter b", integer)
N = Param("n", "Enter the modulus n", modulus)

BASICS = Algorithm(
    name="Cryptomath basics",
    summary="The modular arithmetic used by almost every other module.",
    tools=[
        Tool(
            name="gcd(a, b)",
            description="Greatest common divisor, by the Euclidean algorithm.",
            params=[A, B],
            run=gcd,
            example={"a": "252", "b": "105"},
        ),
        Tool(
            name="extendedgcd(a, b)",
            description="Finds g = gcd(a, b) and whole numbers x, y\n"
            "with a*x + b*y = g.",
            params=[A, B],
            run=extended_gcd,
            show=show_extended_gcd,
            example={"a": "240", "b": "46"},
        ),
        Tool(
            name="findModInverse(a, n)",
            description="Finds x with a*x = 1 (mod n). Exists only if gcd(a, n) = 1.",
            params=[A, N],
            run=find_mod_inverse,
            example={"a": "9", "n": "26"},
        ),
        Tool(
            name="Solve a*x = b (mod n)",
            description="Lists every x in 0..n-1 with a*x = b (mod n).\n"
            "There may be no solution, one, or several.",
            params=[A, B, N],
            run=solve_linear_congruence,
            show=show_solutions,
            example={"a": "4", "b": "6", "n": "10"},
        ),
        Tool(
            name="mod_pow(base, exp, n)",
            description="Computes base^exp mod n by square-and-multiply.\n"
            "Fast even for very large numbers.",
            params=[
                Param("base", "Enter the base", integer),
                Param("exp", "Enter the exponent", integer),
                N,
            ],
            run=mod_pow,
            example={"base": "3", "exp": "1000000", "n": "1000000007"},
        ),
    ],
)
def show_matrix(rows):
    width = max(len(str(x)) for row in rows for x in row)
    return "\n".join("  " + "  ".join(f"{x:{width}}" for x in row) for row in rows)


def show_primitive_root(result):
    return (
        "Yes, it is a primitive root." if result else "No, it is not a primitive root."
    )


EXTRAS = Algorithm(
    name="Cryptomath extras",
    summary="Matrix inverse mod n and primitive roots.",
    tools=[
        Tool(
            name="Inverse of a matrix mod n",
            description="Type the matrix as rows separated by ';', e.g. 1 2; 3 4.\n"
            "The inverse exists when gcd(det, n) = 1.",
            params=[Param("matrix", "Enter the matrix", matrix), N],
            run=matrix_inverse_mod,
            show=show_matrix,
            example={"matrix": "1 2; 3 4", "n": "7"},
        ),
        Tool(
            name="Verify a primitive root",
            description="Checks whether g is a primitive root mod n: its powers\n"
            "must reach every number coprime to n.",
            params=[Param("g", "Enter g", integer), N],
            run=is_primitive_root,
            show=show_primitive_root,
            example={"g": "5", "n": "23"},
        ),
        Tool(
            name="Find the smallest primitive root",
            description="Finds the smallest primitive root mod n, if there is one.",
            params=[N],
            run=find_primitive_root,
            example={"n": "23"},
        ),
    ],
)

def show_prime(result):
    return "Prime (probably, for the random tests)." if result else "Composite."


NUMBER = Param("n", "Enter n", integer)


PRIMES = Algorithm(
    name="Primes",
    summary="Primality tests and random primes.",
    tools=[
        Tool(
            name="is_prime(n)",
            description="Tests n with one of four methods:\n"
            "  trial            divide by every odd number up to sqrt(n); exact, slow\n"
            "  fermat           a^(n-1) = 1 (mod n)? fooled by Carmichael numbers\n"
            "  miller-rabin     a stronger Fermat test; the default for big n\n"
            "  solovay-strassen compares a^((n-1)/2) with the Jacobi symbol",
            params=[
                NUMBER,
                Param("method", "Method", one_of(list(primes.METHODS))),
            ],
            run=primes.is_prime,
            show=show_prime,
            example={"n": "2305843009213693951", "method": "miller-rabin"},
        ),
        Tool(
            name="random_prime(b)",
            description="A random prime with exactly b bits (2^(b-1) <= p < 2^b).",
            params=[Param("bits", "Number of bits", positive_integer)],
            run=primes.random_prime,
            example={"bits": "128"},
        ),
    ],
)

def factor_with_method(n, method):
    """One factor with the chosen method, plus the full factorization."""
    f = factoring.factor(n, method)
    return n, f, factoring.factorize(n)


def show_factor(result):
    n, f, all_primes = result
    return (
        f"Found the factor {f}:  {n} = {f} x {n // f}\n"
        f"Full factorization:  {' x '.join(str(p) for p in all_primes)}"
    )


FACTORING = Algorithm(
    name="Factoring",
    summary="Find the factors of a composite number with one of four methods.",
    tools=[
        Tool(
            name="factor(n, m)",
            description="Methods:\n"
            "  fermat  fast when the two factors are close together\n"
            "  rho     Pollard rho; fast when n has a smallish factor\n"
            "  p-1     Pollard p-1; fast when p-1 has only small prime factors\n"
            "  squfof  Shanks's square forms (continued fractions)",
            params=[
                Param("n", "Enter a composite n", integer),
                Param("method", "Method", one_of(list(factoring.METHODS))),
            ],
            run=factor_with_method,
            show=show_factor,
            example={"n": "1000036000099", "method": "fermat"},
        ),
    ],
)
if __name__ == "__main__":
    from ui.menu import launch, run_algorithm

    launch(run_algorithm, BASICS)