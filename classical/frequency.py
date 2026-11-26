"""
Letter frequency analysis.

In English, E, T and A are common while J, Q, X and Z are rare. Simple
ciphers such as affine keep that pattern visible, which is the basis of
most attacks on classical ciphers.

"""

from classical.text import ALPHABET, ENGLISH_FREQ, M, clean, to_numbers
from ui.parsers import letters
from ui.spec import Algorithm, Param, Tool


def letter_counts(text):
    """Return 26 counts: counts[0] = number of A's, ..., counts[25] = Z's.

    >>> letter_counts("Hello")[11]
    2
    """
    counts = [0] * M
    for x in to_numbers(clean(text)):
        counts[x] += 1
    return counts


def letter_frequencies(text):
    """Return 26 fractions that add up to 1 """
    counts = letter_counts(text)
    total = sum(counts)
    if total == 0:
        raise ValueError("The text contains no letters.")
    return [c / total for c in counts]


def most_common(text, n):
    """The n most frequent letters as numbers, most frequent first.

    >>> most_common("HELLO WORLD", 2)
    [11, 14]
    """
    counts = letter_counts(text)
    return sorted(range(M), key=lambda i: counts[i], reverse=True)[:n]


def english_score(text):
    """How English-like the letter frequencies are (higher = more English).

    Dot product of the text's frequencies with English frequencies
    """
    w = letter_frequencies(text)
    return sum(w[i] * ENGLISH_FREQ[i] for i in range(M))


def index_of_coincidence(text):
    """Chance that two letters picked at random from the text are the same.

    A letter that appears c times can be picked twice in c*(c-1) ways;
    divide by the n*(n-1) ways to pick any two letters.
   

    >>> round(index_of_coincidence("AAB"), 4)
    0.3333
    """
    counts = letter_counts(text)
    n = sum(counts)
    if n < 2:
        return 0.0
    return sum(c * (c - 1) for c in counts) / (n * (n - 1))


# ------------------------------------------------------------ menu description


def show_table(counts):
    """Format letter_counts() as a table, most common letter first."""
    total = sum(counts)
    rows = sorted(range(M), key=lambda i: counts[i], reverse=True)
    lines = [f"{total} letters\n", "Letter  Count  Text %  English %"]
    for i in rows:
        percent = 100 * counts[i] / total
        bar = "#" * round(percent)
        lines.append(
            f"  {ALPHABET[i]}    {counts[i]:5}  {percent:5.1f}   "
            f"{100 * ENGLISH_FREQ[i]:5.1f}    {bar}"
        )
    return "\n".join(lines)


ALGORITHM = Algorithm(
    name="Letter frequency",
    summary="Counts how often each letter appears and compares it with English.",
    tools=[
        Tool(
            name="Count letter frequencies",
            description="Enter any text. Only the letters A-Z are counted.",
            params=[Param("text", "Enter text", letters)],
            run=letter_counts,
            show=show_table,
            example={"text": "Meet me by the old oak tree at seven this evening."},
        ),
    ],
)


if __name__ == "__main__":
    from ui.menu import launch, run_algorithm

    launch(run_algorithm, ALGORITHM)