"""
Menu description for the cryptomath library.

"""
from cryptomath.basics import (
    extended_gcd,
    find_mod_inverse,
    gcd,
    mod_pow,
    solve_linear_congruence,
)
from cryptomath.matrix import matrix_inverse_mod
from cryptomath.roots import find_primitive_root, is_primitive_root
from ui.parsers import integer, matrix, modulus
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

if __name__ == "__main__":
    from ui.menu import launch, run_algorithm

    launch(run_algorithm, BASICS)