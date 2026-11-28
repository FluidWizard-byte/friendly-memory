"""
Simplified DES-type cipher.

Blocks are 12 bits, split into a left half L and a right half R (6 bits
each). The key K has 9 bits; round i uses K_i, the 8 bits of K starting
at bit i (wrapping round to the start).

One round:   L_i = R_(i-1)
             R_i = L_(i-1) XOR f(R_(i-1), K_i)

The round function f(R, K_i):
    1. expand R from 6 to 8 bits: E(r1 r2 r3 r4 r5 r6) = r1 r2 r4 r3 r4 r3 r5 r6
    2. XOR with the 8-bit round key
    3. first 4 bits -> S-box S1, last 4 bits -> S-box S2 (3 bits out each)
An S-box reads its 4 input bits as: first bit = row (0 or 1),
last three bits = column (0..7).

Decryption runs the same rounds with the keys in reverse order on the
block with its halves swapped.

Bits are written as strings of '0' and '1'.
"""

from ui.parsers import bits
from ui.spec import Algorithm, Param, Tool

BLOCK_BITS = 12
KEY_BITS = 9
ROUNDS = 4

S1 = [
    ["101", "010", "001", "110", "011", "100", "111", "000"],
    ["001", "100", "110", "010", "000", "111", "101", "011"],
]
S2 = [
    ["100", "000", "110", "101", "111", "001", "011", "010"],
    ["101", "011", "000", "111", "110", "010", "001", "100"],
]


def xor(a, b):
    """XOR of two equal-length bit strings.

    >>> xor("1100", "1010")
    '0110'
    """
    return "".join("1" if x != y else "0" for x, y in zip(a, b))


def expand(r):
    """E(r1 r2 r3 r4 r5 r6) = r1 r2 r4 r3 r4 r3 r5 r6.

    >>> expand("011001")
    '01010101'
    """
    return r[0] + r[1] + r[3] + r[2] + r[3] + r[2] + r[4] + r[5]


def sbox(box, four_bits):
    """Look up 4 bits in an S-box: first bit = row, last three = column.

    >>> sbox(S1, "1010")
    '110'
    """
    row = int(four_bits[0])
    column = int(four_bits[1:], 2)
    return box[row][column]


def f(r, round_key):
    """The round function: expand, XOR with the round key, two S-boxes.

    >>> f("100110", "01100101")
    '000100'
    """
    mixed = xor(expand(r), round_key)
    return sbox(S1, mixed[:4]) + sbox(S2, mixed[4:])


def round_key(key, i):
    """K_i: the 8 bits of the 9-bit key starting at bit i (1-based, wrapping).

    >>> round_key("010011001", 4)
    '01100101'
    """
    doubled = key + key 
    return doubled[i - 1 : i - 1 + 8]


def feistel(block, keys):
    """Run one Feistel round per key and return L_n R_n."""
    left, right = block[:6], block[6:]
    for k in keys:
        left, right = right, xor(left, f(right, k))
    return left + right


def swap_halves(block):
    return block[6:] + block[:6]


def encrypt(plaintext, key, rounds=ROUNDS):
    """Encrypt a 12-bit block with a 9-bit key."""
    keys = [round_key(key, i) for i in range(1, rounds + 1)]
    return feistel(plaintext, keys)


def decrypt(ciphertext, key, rounds=ROUNDS):
    """Decrypt: swap halves, run the rounds with reversed keys, swap back."""
    keys = [round_key(key, i) for i in range(rounds, 0, -1)]
    return swap_halves(feistel(swap_halves(ciphertext), keys))


def trace(plaintext, key, rounds=ROUNDS):
    """Encrypt and record every round, for the menu."""
    left, right = plaintext[:6], plaintext[6:]
    lines = [f"Start:    L0 = {left}  R0 = {right}"]
    for i in range(1, rounds + 1):
        k = round_key(key, i)
        out = f(right, k)
        left, right = right, xor(left, out)
        lines.append(
            f"Round {i}:  K{i} = {k}  f = {out}  L{i} = {left}  R{i} = {right}"
        )
    lines.append(f"\nCiphertext: {left + right}")
    return "\n".join(lines)


# ------------------------------------------------------------ menu description

BLOCK = Param("plaintext", "Enter 12 plaintext bits", bits(BLOCK_BITS))
KEY = Param("key", "Enter the 9-bit key", bits(KEY_BITS))

ALGORITHM = Algorithm(
    name="Simplified DES",
    summary="A 12-bit Feistel cipher with a 9-bit key, 4 rounds and two S-boxes.",
    tools=[
        Tool(
            name="Encrypt (showing every round)",
            description="Encrypts a 12-bit block and prints each round's key,\n"
            "f output and halves.",
            params=[BLOCK, KEY],
            run=trace,
            example={"plaintext": "011100100110", "key": "010011001"},
        ),
        Tool(
            name="Decrypt",
            description="Runs the rounds with the keys in reverse order.",
            params=[
                Param("ciphertext", "Enter 12 ciphertext bits", bits(BLOCK_BITS)),
                KEY,
            ],
            run=decrypt,
            example={"ciphertext": "100001001111", "key": "010011001"},
        ),
    ],
)


if __name__ == "__main__":
    from ui.menu import launch, run_algorithm

    launch(run_algorithm, ALGORITHM)