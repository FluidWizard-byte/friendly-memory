"""
Affine cipher and a frequency attack on it.

    encrypt:  y = (alpha * x + beta) mod 26
    decrypt:  x = alpha^-1 * (y - beta) mod 26

alpha must share no factor with 26 (otherwise two letters would encrypt to
the same letter), which leaves 12 choices of alpha, 26 of beta: 312 keys.


"""

from itertools import permutations
from typing import NamedTuple

from classical.frequency import english_score, most_common
from classical.text import ALPHABET, ENGLISH_FREQ, M, clean, to_numbers, to_text
from cryptomath.basics import find_mod_inverse, gcd, solve_linear_congruence
from ui.parsers import coprime_to, integer, letters
from ui.spec import Algorithm, Param, Tool

VALID_ALPHAS = [a for a in range(1, M) if gcd(a, M) == 1]


def check_alpha(alpha):
    """Raise ValueError if alpha has no inverse mod 26."""
    if gcd(alpha, M) != 1:
        raise ValueError(
            f"alpha = {alpha} is not valid. It must be one of {VALID_ALPHAS}."
        )


def encrypt(plaintext, alpha, beta):
    """Encrypt: each letter x becomes (alpha * x + beta) mod 26.

    >>> encrypt("affine", 9, 2)
    'CVVWPM'
    """
    check_alpha(alpha)
    numbers = to_numbers(clean(plaintext))
    return to_text(alpha * x + beta for x in numbers)


def decrypt(ciphertext, alpha, beta):
    """Decrypt: each letter y becomes alpha^-1 * (y - beta) mod 26.

    >>> decrypt("CVVWPM", 9, 2)
    'AFFINE'
    """
    check_alpha(alpha)
    inverse = find_mod_inverse(alpha, M)
    numbers = to_numbers(clean(ciphertext))
    return to_text(inverse * (y - beta) for y in numbers)


# ------------------------------------------------------------ frequency attack

# How many of the most common letters to compare on each side.
CIPHER_GUESSES = 6  # top 6 ciphertext letters
ENGLISH_GUESSES = 7  # E, T, A, O, I, N, S

# English letters from most to least common, as numbers; keep the top few.
ENGLISH_BY_FREQUENCY = sorted(range(M), key=lambda i: ENGLISH_FREQ[i], reverse=True)
COMMON_ENGLISH = ENGLISH_BY_FREQUENCY[:ENGLISH_GUESSES]


class Candidate(NamedTuple):
    """One possible answer: a key, the text it gives, and how English it looks."""

    score: float
    alpha: int
    beta: int
    plaintext: str


def keys_from_guess(cipher1, plain1, cipher2, plain2):
    """All valid keys that turn plain1 into cipher1 AND plain2 into cipher2.

    The two guesses give two equations (mod 26):
        cipher1 = alpha * plain1 + beta
        cipher2 = alpha * plain2 + beta
    Subtracting them removes beta:
        alpha * (plain1 - plain2) = cipher1 - cipher2
    Solve that for alpha, keep the alphas that are valid affine keys,
    then get beta back from the first equation.
    """
    keys = []
    for alpha in solve_linear_congruence(plain1 - plain2, cipher1 - cipher2, M):
        if gcd(alpha, M) == 1:
            beta = (cipher1 - alpha * plain1) % M
            keys.append((alpha, beta))
    return keys


def candidate_keys(common_cipher_letters):
    """Every key we get by guessing that two common ciphertext letters
    stand for two common English letters."""
    keys = set()
    for cipher1, cipher2 in permutations(common_cipher_letters, 2):
        for plain1, plain2 in permutations(COMMON_ENGLISH, 2):
            keys.update(keys_from_guess(cipher1, plain1, cipher2, plain2))
    return keys


def try_key(ciphertext, alpha, beta):
    """Decrypt with one key and score how English the result looks."""
    plaintext = decrypt(ciphertext, alpha, beta)
    return Candidate(english_score(plaintext), alpha, beta, plaintext)


def frequency_attack(ciphertext, top=5):
    """Ciphertext-only attack using letter frequencies.

    Step 1: find the most common letters in the ciphertext.
    Step 2: guess which common English letters they stand for and
            solve for the key each guess gives.
    Step 3: try every key and keep the results that look most like English.

    Returns (common_cipher_letters, best_candidates).
    """
    text = clean(ciphertext)
    if len(text) < 2:
        raise ValueError("The ciphertext needs at least 2 letters.")

    common_cipher_letters = most_common(text, CIPHER_GUESSES)  # step 1
    keys = candidate_keys(common_cipher_letters)  # step 2
    candidates = [try_key(text, alpha, beta) for alpha, beta in keys]  # step 3

    candidates.sort(reverse=True)  # highest score first
    return common_cipher_letters, candidates[:top]


# ------------------------------------------------------------ menu description

ALPHA = Param("alpha", "Enter alpha", coprime_to(M), help=f"one of {VALID_ALPHAS}")
BETA = Param(
    "beta",
    "Enter beta",
    lambda raw: integer(raw) % M,
    help="any whole number; it is taken mod 26",
)


def show_attack(result):
    """Format the attack's result as a short report."""
    common_cipher_letters, candidates = result
    lines = [
        "Most common ciphertext letters: "
        + ", ".join(ALPHABET[c] for c in common_cipher_letters),
        "Guessing they stand for "
        + ", ".join(ALPHABET[p] for p in COMMON_ENGLISH)
        + " gives these best keys:",
        "",
        "  alpha  beta  score   start of decryption",
    ]
    for c in candidates:
        lines.append(f"  {c.alpha:5}  {c.beta:4}  {c.score:.4f}  {c.plaintext[:40]}")
    best = candidates[0]
    lines += [
        "",
        f"Best guess: alpha = {best.alpha}, beta = {best.beta}",
        best.plaintext,
    ]
    return "\n".join(lines)


EXAMPLE_PLAINTEXT = (
    "We packed far too much spam for the camping trip. By the second night we had "
    "eaten spam fried in a pan, spam cut into cubes and dropped into soup, and spam "
    "pressed between two slices of bread that had gone flat in the bottom of the bag. "
    "On the third morning my brother opened the last tin, looked at it for a long "
    "moment, and announced that he was going to walk to the nearest town to buy "
    "anything at all that was not spam."
)
EXAMPLE_CIPHERTEXT = encrypt(EXAMPLE_PLAINTEXT, 5, 8)

ALGORITHM = Algorithm(
    name="Affine cipher",
    summary="Each letter x becomes (alpha * x + beta) mod 26.\n"
    "Only letters A-Z are used; spaces and punctuation are removed.",
    tools=[
        Tool(
            name="Encrypt",
            description="Encrypts with y = (alpha * x + beta) mod 26.\n"
            "alpha must share no factor with 26 so the message can be decrypted.",
            params=[Param("plaintext", "Enter plaintext", letters), ALPHA, BETA],
            run=encrypt,
            example={"plaintext": "affine", "alpha": "9", "beta": "2"},
        ),
        Tool(
            name="Decrypt",
            description="Decrypts with x = alpha^-1 * (y - beta) mod 26,\n"
            "where alpha^-1 is the inverse of alpha mod 26.",
            params=[Param("ciphertext", "Enter ciphertext", letters), ALPHA, BETA],
            run=decrypt,
            example={"ciphertext": "CVVWPM", "alpha": "9", "beta": "2"},
        ),
        Tool(
            name="Attack: letter frequencies",
            description="Ciphertext-only attack. The most common ciphertext letters\n"
            "probably stand for common English letters (E, T, A, O, I, N, S).\n"
            "Each guess of two letters gives two equations, which are solved\n"
            "for alpha and beta. Every key found is tried and ranked by how\n"
            "English the result looks. Works best with 60+ letters.",
            params=[Param("ciphertext", "Enter ciphertext", letters)],
            run=frequency_attack,
            show=show_attack,
            example={"ciphertext": EXAMPLE_CIPHERTEXT},
        ),
    ],
)


if __name__ == "__main__":
    from ui.menu import launch, run_algorithm

    launch(run_algorithm, ALGORITHM)