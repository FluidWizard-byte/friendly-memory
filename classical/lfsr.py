"""
LFSR stream cipher and known-plaintext attack (all math mod 2).

Cipher:
- Key: m initial bits and m tap weights c_0..c_(m-1).
- Keystream: x_(n+m) = sum_{i=0}^{m-1} c_i * x_(n+i) mod 2.
- Encrypt/decrypt: XOR message bits with keystream.
- Encoding: UTF-8 bytes (8 bits/byte); ciphertext displayed as hex.

Known-plaintext attack:
- Plaintext XOR ciphertext recovers keystream bits.
- For a candidate length m, m consecutive windows of m bits form an m x m
  system M * c = b mod 2, where b has bits x_(m+1)..x_(2m).
- Solve for taps c when M is invertible mod 2; pick the smallest m that
  reproduces the known keystream (requires at least 2m known bits).
"""

from cryptomath.matrix import mat_vec_mod, matrix_inverse_mod
from ui.parsers import bit_string, hex_string, positive_integer
from ui.spec import Algorithm, Param, Tool


def keystream(taps, initial, length):
    """The first `length` bits from the LFSR with these taps and start bits.

    >>> keystream("10100", "01000", 12)   # x_(n+5) = x_n + x_(n+2)
    '010000100101'
    """
    if len(taps) != len(initial):
        raise ValueError("The taps and the starting bits must have the same length.")
    if "1" not in initial:
        raise ValueError("The starting bits must not all be 0 (the stream would be 0).")
    m = len(taps)
    stream = [int(b) for b in initial]
    c = [int(b) for b in taps]
    while len(stream) < length:
        n = len(stream) - m
        stream.append(sum(c[j] * stream[n + j] for j in range(m)) % 2)
    return "".join(str(b) for b in stream[:length])


def text_to_bits(text):
    return "".join(format(byte, "08b") for byte in text.encode("utf-8"))


def bits_to_text(bits):
    data = bytes(int(bits[i : i + 8], 2) for i in range(0, len(bits), 8))
    return data.decode("utf-8", errors="replace")


def bits_to_hex(bits):
    return "".join(
        format(int(bits[i : i + 8], 2), "02X") for i in range(0, len(bits), 8)
    )


def hex_to_bits(text):
    return "".join(
        format(int(text[i : i + 2], 16), "08b") for i in range(0, len(text), 2)
    )


def xor_bits(a, b):
    return "".join("1" if x != y else "0" for x, y in zip(a, b))


def encrypt(plaintext, taps, initial):
    """XOR the message bits with the LFSR stream; return the ciphertext in hex."""
    message = text_to_bits(plaintext)
    return bits_to_hex(xor_bits(message, keystream(taps, initial, len(message))))


def decrypt(ciphertext, taps, initial):
    """XOR again with the same stream and turn the bits back into text."""
    data = hex_to_bits(ciphertext)
    return bits_to_text(xor_bits(data, keystream(taps, initial, len(data))))


def find_recurrence(stream, max_length=16):
    """Smallest LFSR (m, taps) that generates the given keystream bits.

    For each m, solve the m x m system above mod 2.
    """
    x = [int(b) for b in stream]
    for m in range(1, max_length + 1):
        if 2 * m > len(x):
            break
        matrix = [x[row : row + m] for row in range(m)]
        target = x[m : 2 * m]
        try:
            inverse = matrix_inverse_mod(matrix, 2)
        except ValueError:
            continue  # not invertible: m is not the length (or too few bits)
        taps = "".join(str(c) for c in mat_vec_mod(inverse, target, 2))
        if keystream(taps, stream[:m], len(stream)) == stream:
            return m, taps
    raise ValueError("No recurrence found: know more plaintext or allow a longer m.")


def known_plaintext_attack(known_plaintext, ciphertext, max_length=16):
    """Recover the LFSR from the start of the message, then decrypt

    Returns (m, taps, initial, plaintext).
    """
    known = text_to_bits(known_plaintext)
    data = hex_to_bits(ciphertext)
    if len(known) > len(data):
        raise ValueError("The known plaintext is longer than the ciphertext.")
    stream = xor_bits(known, data[: len(known)])
    m, taps = find_recurrence(stream, max_length)
    initial = stream[:m]
    return m, taps, initial, decrypt(ciphertext, taps, initial)


# ------------------------------------------------------------ menu description


def show_attack(result):
    m, taps, initial, plaintext = result
    terms = " + ".join(
        "x_n" if j == 0 else f"x_(n+{j})" for j, bit in enumerate(taps) if bit == "1"
    )
    return (
        f"LFSR length m = {m}\n"
        f"Taps c_0..c_(m-1) = {taps}   i.e.  x_(n+{m}) = {terms}\n"
        f"Starting bits = {initial}\n\n"
        f"Decrypted message: {plaintext}"
    )


EXAMPLE_TAPS, EXAMPLE_START = "10100", "01000"
EXAMPLE_MESSAGE = "Meet me at noon."
EXAMPLE_CIPHERTEXT = encrypt(EXAMPLE_MESSAGE, EXAMPLE_TAPS, EXAMPLE_START)

TAPS = Param(
    "taps",
    "Taps c_0..c_(m-1)",
    bit_string,
    help="e.g. 10100 for x_(n+5) = x_n + x_(n+2)",
)
START = Param("initial", "Starting bits (same length)", bit_string)

ALGORITHM = Algorithm(
    name="LFSR stream cipher",
    summary="A linear feedback shift register makes a stream of bits that is\n"
    "XORed with the message, like a one-time pad.",
    tools=[
        Tool(
            name="Show the keystream",
            description="Prints the first bits produced by an LFSR.",
            params=[TAPS, START, Param("length", "How many bits", positive_integer)],
            run=keystream,
            example={"taps": EXAMPLE_TAPS, "initial": EXAMPLE_START, "length": "62"},
        ),
        Tool(
            name="Encrypt",
            description="Text -> bits (UTF-8), XOR with the stream, shown in hex.",
            params=[Param("plaintext", "Enter plaintext", str), TAPS, START],
            run=encrypt,
            example={
                "plaintext": EXAMPLE_MESSAGE,
                "taps": EXAMPLE_TAPS,
                "initial": EXAMPLE_START,
            },
        ),
        Tool(
            name="Decrypt",
            description="XOR the hex ciphertext with the same stream.",
            params=[
                Param("ciphertext", "Enter ciphertext (hex)", hex_string),
                TAPS,
                START,
            ],
            run=decrypt,
            example={
                "ciphertext": EXAMPLE_CIPHERTEXT,
                "taps": EXAMPLE_TAPS,
                "initial": EXAMPLE_START,
            },
        ),
        Tool(
            name="Attack: known plaintext",
            description="You know how the message starts. That gives keystream bits,\n"
            "and solving a system of equations mod 2 recovers the LFSR.",
            params=[
                Param("known_plaintext", "Known start of the message", str),
                Param("ciphertext", "Enter ciphertext (hex)", hex_string),
                Param("max_length", "Longest LFSR to try", positive_integer),
            ],
            run=known_plaintext_attack,
            show=show_attack,
            example={
                "known_plaintext": "Meet",
                "ciphertext": EXAMPLE_CIPHERTEXT,
                "max_length": "16",
            },
        ),
    ],
)


if __name__ == "__main__":
    from ui.menu import launch, run_algorithm

    launch(run_algorithm, ALGORITHM)