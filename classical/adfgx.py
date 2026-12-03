"""
ADFGX cipher .

Step 1, substitution. A 5 x 5 square holds the alphabet with I and J
sharing a cell. Rows and columns are labelled A, D, F, G, X, so each
plaintext letter becomes two letters its row label and column label.

Step 2, transposition. Write those letters in rows under a keyword, sort
the columns into alphabetical order of the keyword's letters, and read the
columns from top to bottom.

Decryption undo the steps in reverse
"""

from classical.text import clean
from ui.parsers import letters
from ui.spec import Algorithm, Param, Tool

LABELS = "ADFGX"
SQUARE_ALPHABET = "ABCDEFGHIKLMNOPQRSTUVWXYZ"  # no j


def build_square(square_key):
    """25 letters: the keyword's letters (J as I, no repeats), then the rest.

    >>> build_square("cipher")[:8]
    'CIPHERAB'
    """
    square = ""
    for ch in clean(square_key).replace("J", "I") + SQUARE_ALPHABET:
        if ch not in square:
            square += ch
    return square


def show_square(square):
    """The square as a labelled grid."""
    lines = ["    " + "  ".join(LABELS)]
    for r in range(5):
        lines.append(f"  {LABELS[r]} " + "  ".join(square[5 * r : 5 * r + 5]))
    return "\n".join(lines)


def column_order(keyword):
    """Order to read the columns: by keyword letter, ties left to right.

    >>> column_order("CARGO")   # A, C, G, O, R
    [1, 0, 3, 4, 2]
    """
    return sorted(range(len(keyword)), key=lambda i: (keyword[i], i))


def check_transposition_key(keyword):
    key = clean(keyword)
    if not key:
        raise ValueError("The transposition keyword needs at least one letter.")
    return key


def encrypt(plaintext, square_key, transposition_key):
    """Substitute each letter by its two labels, then transpose by columns."""
    square = build_square(square_key)
    key = check_transposition_key(transposition_key)
    pairs = ""
    for ch in clean(plaintext).replace("J", "I"):
        position = square.index(ch)
        pairs += LABELS[position // 5] + LABELS[position % 5]
    width = len(key)
    return "".join(pairs[col::width] for col in column_order(key))


def decrypt(ciphertext, square_key, transposition_key):
    """Undo the transposition, then turn each pair of labels into a letter."""
    square = build_square(square_key)
    key = check_transposition_key(transposition_key)
    text = clean(ciphertext)
    if any(ch not in LABELS for ch in text) or len(text) % 2:
        raise ValueError("ADFGX ciphertext uses only A, D, F, G, X, in pairs.")
    width, total = len(key), len(text)

    lengths = [len(range(c, total, width)) for c in range(width)]
    columns, start = [""] * width, 0
    for col in column_order(key):
        columns[col] = text[start : start + lengths[col]]
        start += lengths[col]
    pairs = "".join(columns[i % width][i // width] for i in range(total))
    return "".join(
        square[5 * LABELS.index(pairs[i]) + LABELS.index(pairs[i + 1])]
        for i in range(0, total, 2)
    )


# ------------------------------------------------------------ menu description

SQUARE_KEY = Param("square_key", "Keyword for the 5 x 5 square", letters)
TRANSPOSITION_KEY = Param("transposition_key", "Transposition keyword", letters)

ALGORITHM = Algorithm(
    name="ADFGX cipher",
    summary="A 5 x 5 square turns each letter into two of A, D, F, G, X;\n"
    "a keyword then scrambles the columns. I and J share a cell.",
    tools=[
        Tool(
            name="Encrypt",
            description="Substitutes each letter by its row and column labels,\n"
            "then reads the columns in alphabetical order of the keyword.",
            params=[
                Param("plaintext", "Enter plaintext", letters),
                SQUARE_KEY,
                TRANSPOSITION_KEY,
            ],
            run=encrypt,
            example={
                "plaintext": "attack at dawn",
                "square_key": "cipher",
                "transposition_key": "cargo",
            },
        ),
        Tool(
            name="Decrypt",
            description="Rebuilds the columns, reads the rows, and turns each\n"
            "pair of labels back into a letter (J comes back as I).",
            params=[
                Param("ciphertext", "Enter ciphertext", letters),
                SQUARE_KEY,
                TRANSPOSITION_KEY,
            ],
            run=decrypt,
            example={
                "ciphertext": "DDDDDDGFGXGADDXGAGDGDDGF",
                "square_key": "cipher",
                "transposition_key": "cargo",
            },
        ),
        Tool(
            name="Show the square",
            description="Prints the 5 x 5 square built from a keyword.",
            params=[SQUARE_KEY],
            run=build_square,
            show=show_square,
            example={"square_key": "cipher"},
        ),
    ],
)


if __name__ == "__main__":
    from ui.menu import launch, run_algorithm

    launch(run_algorithm, ALGORITHM)

