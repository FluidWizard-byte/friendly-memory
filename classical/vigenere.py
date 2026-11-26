"""
Vigenere cipher and attack.

The key is a word; its letters give a repeating list of shifts
(VECTOR = 21, 4, 2, 19, 14, 17). Letter i is shifted by key letter i mod n:

    encrypt:  y_i = x_i + k_(i mod n)   (mod 26)
    decrypt:  x_i = y_i - k_(i mod n)   (mod 26)

Attack:
    1. Key length.  Split the ciphertext into L columns (every L-th letter).
       For the right L each column was shifted by ONE key letter, so it is a
       plain shift of English and its index of coincidence is about 0.066.
       For a wrong L the columns mix shifts and look random (about 0.04).
    2. Key letters. Each column is a shift cipher: try all 26 shifts and keep
       the one whose letter frequencies line up best with English.
"""

from classical.frequency import index_of_coincidence, letter_frequencies
from classical.text import ALPHABET, ENGLISH_FREQ, M, clean, to_numbers, to_text
from ui.parsers import letters, positive_integer
from ui.spec import Algorithm, Param, Tool


def key_to_shifts(key):
    """'VECTOR' -> [21, 4, 2, 19, 14, 17]."""
    shifts = to_numbers(clean(key))
    if not shifts:
        raise ValueError("The key must contain at least one letter A-Z.")
    return shifts


def encrypt(plaintext, key):
    """Shift letter i forward by key letter (i mod key length).

    >>> encrypt("here is how it works", "vector")
    'CITXWJCSYBHNJVML'
    """
    shifts = key_to_shifts(key)
    numbers = to_numbers(clean(plaintext))
    return to_text(x + shifts[i % len(shifts)] for i, x in enumerate(numbers))


def decrypt(ciphertext, key):
    """Shift letter i back by key letter (i mod key length).

    >>> decrypt("CITXWJCSYBHNJVML", "vector")
    'HEREISHOWITWORKS'
    """
    shifts = key_to_shifts(key)
    numbers = to_numbers(clean(ciphertext))
    return to_text(y - shifts[i % len(shifts)] for i, y in enumerate(numbers))



def columns(ciphertext, key_length):
    """Split the text into key_length columns.

    Column j holds the letters at positions j, j + L, j + 2L, ..., which
    were all encrypted with the same key letter.

    >>> columns("ABCDEFG", 3)
    ['ADG', 'BE', 'CF']
    """
    text = clean(ciphertext)
    return [text[j::key_length] for j in range(key_length)]


def average_ic(ciphertext, key_length):
    """Average index of coincidence of the columns for one key length."""
    cols = columns(ciphertext, key_length)
    return sum(index_of_coincidence(c) for c in cols) / len(cols)


def guess_key_length(ciphertext, max_length=12):
    """Return (scores, guess).

    scores maps each length 1..max_length to its average IC. A multiple of
    the true length scores just as high (a 6-letter key also looks right
    at 12), so the guess is the SMALLEST length within 90% of the best score.
    """
    text = clean(ciphertext)
    max_length = min(max_length, len(text) // 2)
    if max_length < 1:
        raise ValueError("The ciphertext is too short to attack.")
    scores = {length: average_ic(text, length) for length in range(1, max_length + 1)}
    best = max(scores.values())
    guess = min(length for length in scores if scores[length] >= 0.9 * best)
    return scores, guess


def best_shift(text):
    """The shift s that makes the text's frequencies line up with English.

    W = the text's letter frequencies. For each s, compare W with English
    shifted by s using a dot product:
        score(s) = sum over i of  W[i] * ENGLISH[(i - s) mod 26]
    With the real shift, common letters meet common letters and the score
    is largest.
    """
    w = letter_frequencies(text)
    scores = [sum(w[i] * ENGLISH_FREQ[(i - s) % M] for i in range(M)) for s in range(M)]
    return scores.index(max(scores))


def find_key(ciphertext, key_length):
    """Recover the key one letter at a time: one column per key letter."""
    if key_length > len(clean(ciphertext)):
        raise ValueError("The key length is longer than the ciphertext.")
    return "".join(ALPHABET[best_shift(col)] for col in columns(ciphertext, key_length))


def attack(ciphertext, max_length=12):
    """Full attack. Returns (key_length, key, plaintext)."""
    _, key_length = guess_key_length(ciphertext, max_length)
    key = find_key(ciphertext, key_length)
    return key_length, key, decrypt(ciphertext, key)


# ------------------------------------------------------------ menu description


def show_lengths(result):
    """Format guess_key_length() as a table with a bar per length."""
    scores, guess = result
    lines = ["Length  Avg IC   (English ~0.066, random ~0.038)"]
    for length, score in scores.items():
        bar = "#" * round(score * 500)
        mark = "  <-- best guess" if length == guess else ""
        lines.append(f"{length:6}  {score:.4f}  {bar}{mark}")
    return "\n".join(lines)


def find_key_and_decrypt(ciphertext, key_length):
    """Step 2 on its own: find the key for a known length, then decrypt."""
    key = find_key(ciphertext, key_length)
    return key, decrypt(ciphertext, key)


def show_key(result):
    key, plaintext = result
    return f"Key: {key}\nPlaintext: {plaintext}"


def show_attack(result):
    key_length, key, plaintext = result
    return f"Key length: {key_length}\nKey: {key}\nPlaintext: {plaintext}"

EXAMPLE_PLAINTEXT = (
    "Civil servants have tried to disguise their gait for as long as they have "
    "been able to apply for government grants. Early walks were simple: a clerk "
    "might kick his left leg slightly higher on every third step, trusting that "
    "a rival department would not spot the wobble. These methods worked only while "
    "the stride itself stayed unpublished. Once a colleague noticed the knee-bend, "
    "developing a counter-walk took minutes, because the underlying silliness of "
    "the posture still showed through."
)

EXAMPLE_CIPHERTEXT = encrypt(EXAMPLE_PLAINTEXT, "CRYPTO")

KEY = Param("key", "Enter key word", letters, help="letters only, e.g. VECTOR")
CIPHERTEXT = Param("ciphertext", "Enter ciphertext", letters)
MAX_LENGTH = Param(
    "max_length",
    "Longest key length to try",
    positive_integer,
    help="12 is enough for most keys",
)

ALGORITHM = Algorithm(
    name="Vigenere cipher",
    summary="Each letter is shifted by the matching letter of a repeating key word.\n"
    "Only letters A-Z are used; spaces and punctuation are removed.",
    tools=[
        Tool(
            name="Encrypt",
            description="Shifts letter i forward by key letter (i mod key length),\n"
            "with A = 0, B = 1, ... Z = 25.",
            params=[Param("plaintext", "Enter plaintext", letters), KEY],
            run=encrypt,
            example={"plaintext": "here is how it works", "key": "vector"},
        ),
        Tool(
            name="Decrypt",
            description="Shifts each letter back by the matching key letter.",
            params=[CIPHERTEXT, KEY],
            run=decrypt,
            example={"ciphertext": "CITXWJCSYBHNJVML", "key": "vector"},
        ),
        Tool(
            name="Attack step 1: find the key length",
            description="Tries each key length L, splits the ciphertext into L\n"
            "columns and measures how English-like the columns are.\n"
            "Needs a long ciphertext (a few hundred letters).",
            params=[CIPHERTEXT, MAX_LENGTH],
            run=guess_key_length,
            show=show_lengths,
            example={"ciphertext": EXAMPLE_CIPHERTEXT, "max_length": "12"},
        ),
        Tool(
            name="Attack step 2: find the key (length known)",
            description="Each column is a shift cipher. Tries all 26 shifts per\n"
            "column and keeps the one that best matches English.",
            params=[CIPHERTEXT, Param("key_length", "Key length", positive_integer)],
            run=find_key_and_decrypt,
            show=show_key,
            example={"ciphertext": EXAMPLE_CIPHERTEXT, "key_length": "6"},
        ),
        Tool(
            name="Full attack (both steps)",
            description="Finds the key length, then the key, then decrypts.",
            params=[CIPHERTEXT, MAX_LENGTH],
            run=attack,
            show=show_attack,
            example={"ciphertext": EXAMPLE_CIPHERTEXT, "max_length": "12"},
        ),
    ],
)


if __name__ == "__main__":
    from ui.menu import launch, run_algorithm

    launch(run_algorithm, ALGORITHM)