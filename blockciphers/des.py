"""
DES: 64-bit blocks, 56-bit key, 16 Feistel rounds; 1-indexed bits (left = 1).

Pipeline:
1. Initial permutation IP on the 64-bit block.
2. 16 rounds: L_i = R_(i-1), R_i = L_(i-1) XOR f(R_(i-1), K_i).
3. Swap halves (R16 L16) and apply inverse permutation IP^-1.

Round function f(R, K):
- Expand 32-bit R to 48 bits (E), XOR with 48-bit K_i.
- Map each 6-bit chunk b1..b6 through its S-box (6 -> 4 bits):
  row = b1 b6, col = b2 b3 b4 b5.
- Permute the 32 combined S-box bits (P).

Key schedule (16 round keys; reverse order decrypts):
- PC-1 drops parity bits (every 8th bit) to get 56 bits, split into C and D.
- Per round, rotate C and D left by 1 or 2 bits, then apply PC-2 (56 -> 48 bits).
"""
from ui.parsers import hex_block
from ui.spec import Algorithm, Param, Tool

IP = [
    58, 50, 42, 34, 26, 18, 10, 2, 60, 52, 44, 36, 28, 20, 12, 4,
    62, 54, 46, 38, 30, 22, 14, 6, 64, 56, 48, 40, 32, 24, 16, 8,
    57, 49, 41, 33, 25, 17, 9, 1, 59, 51, 43, 35, 27, 19, 11, 3,
    61, 53, 45, 37, 29, 21, 13, 5, 63, 55, 47, 39, 31, 23, 15, 7,
]  

IP_INV = [
    40, 8, 48, 16, 56, 24, 64, 32, 39, 7, 47, 15, 55, 23, 63, 31,
    38, 6, 46, 14, 54, 22, 62, 30, 37, 5, 45, 13, 53, 21, 61, 29,
    36, 4, 44, 12, 52, 20, 60, 28, 35, 3, 43, 11, 51, 19, 59, 27,
    34, 2, 42, 10, 50, 18, 58, 26, 33, 1, 41, 9, 49, 17, 57, 25,
]  

E = [
    32, 1, 2, 3, 4, 5, 4, 5, 6, 7, 8, 9, 8, 9, 10, 11, 12, 13,
    12, 13, 14, 15, 16, 17, 16, 17, 18, 19, 20, 21, 20, 21, 22, 23, 24, 25,
    24, 25, 26, 27, 28, 29, 28, 29, 30, 31, 32, 1,
]  

P = [
    16, 7, 20, 21, 29, 12, 28, 17, 1, 15, 23, 26, 5, 18, 31, 10,
    2, 8, 24, 14, 32, 27, 3, 9, 19, 13, 30, 6, 22, 11, 4, 25,
] 
S_BOXES = [
    [  # S1
        [14, 4, 13, 1, 2, 15, 11, 8, 3, 10, 6, 12, 5, 9, 0, 7],
        [0, 15, 7, 4, 14, 2, 13, 1, 10, 6, 12, 11, 9, 5, 3, 8],
        [4, 1, 14, 8, 13, 6, 2, 11, 15, 12, 9, 7, 3, 10, 5, 0],
        [15, 12, 8, 2, 4, 9, 1, 7, 5, 11, 3, 14, 10, 0, 6, 13],
    ],
    [  # S2
        [15, 1, 8, 14, 6, 11, 3, 4, 9, 7, 2, 13, 12, 0, 5, 10],
        [3, 13, 4, 7, 15, 2, 8, 14, 12, 0, 1, 10, 6, 9, 11, 5],
        [0, 14, 7, 11, 10, 4, 13, 1, 5, 8, 12, 6, 9, 3, 2, 15],
        [13, 8, 10, 1, 3, 15, 4, 2, 11, 6, 7, 12, 0, 5, 14, 9],
    ],
    [  # S3
        [10, 0, 9, 14, 6, 3, 15, 5, 1, 13, 12, 7, 11, 4, 2, 8],
        [13, 7, 0, 9, 3, 4, 6, 10, 2, 8, 5, 14, 12, 11, 15, 1],
        [13, 6, 4, 9, 8, 15, 3, 0, 11, 1, 2, 12, 5, 10, 14, 7],
        [1, 10, 13, 0, 6, 9, 8, 7, 4, 15, 14, 3, 11, 5, 2, 12],
    ],
    [  # S4
        [7, 13, 14, 3, 0, 6, 9, 10, 1, 2, 8, 5, 11, 12, 4, 15],
        [13, 8, 11, 5, 6, 15, 0, 3, 4, 7, 2, 12, 1, 10, 14, 9],
        [10, 6, 9, 0, 12, 11, 7, 13, 15, 1, 3, 14, 5, 2, 8, 4],
        [3, 15, 0, 6, 10, 1, 13, 8, 9, 4, 5, 11, 12, 7, 2, 14],
    ],
    [  # S5
        [2, 12, 4, 1, 7, 10, 11, 6, 8, 5, 3, 15, 13, 0, 14, 9],
        [14, 11, 2, 12, 4, 7, 13, 1, 5, 0, 15, 10, 3, 9, 8, 6],
        [4, 2, 1, 11, 10, 13, 7, 8, 15, 9, 12, 5, 6, 3, 0, 14],
        [11, 8, 12, 7, 1, 14, 2, 13, 6, 15, 0, 9, 10, 4, 5, 3],
    ],
    [  # S6
        [12, 1, 10, 15, 9, 2, 6, 8, 0, 13, 3, 4, 14, 7, 5, 11],
        [10, 15, 4, 2, 7, 12, 9, 5, 6, 1, 13, 14, 0, 11, 3, 8],
        [9, 14, 15, 5, 2, 8, 12, 3, 7, 0, 4, 10, 1, 13, 11, 6],
        [4, 3, 2, 12, 9, 5, 15, 10, 11, 14, 1, 7, 6, 0, 8, 13],
    ],
    [  # S7
        [4, 11, 2, 14, 15, 0, 8, 13, 3, 12, 9, 7, 5, 10, 6, 1],
        [13, 0, 11, 7, 4, 9, 1, 10, 14, 3, 5, 12, 2, 15, 8, 6],
        [1, 4, 11, 13, 12, 3, 7, 14, 10, 15, 6, 8, 0, 5, 9, 2],
        [6, 11, 13, 8, 1, 4, 10, 7, 9, 5, 0, 15, 14, 2, 3, 12],
    ],
    [  # S8
        [13, 2, 8, 4, 6, 15, 11, 1, 10, 9, 3, 14, 5, 0, 12, 7],
        [1, 15, 13, 8, 10, 3, 7, 4, 12, 5, 6, 11, 0, 14, 9, 2],
        [7, 11, 4, 1, 9, 12, 14, 2, 0, 6, 10, 13, 15, 3, 5, 8],
        [2, 1, 14, 7, 4, 10, 8, 13, 15, 12, 9, 0, 3, 5, 6, 11],
    ],
]

PC1 = [
    57, 49, 41, 33, 25, 17, 9, 1, 58, 50, 42, 34, 26, 18,
    10, 2, 59, 51, 43, 35, 27, 19, 11, 3, 60, 52, 44, 36,
    63, 55, 47, 39, 31, 23, 15, 7, 62, 54, 46, 38, 30, 22,
    14, 6, 61, 53, 45, 37, 29, 21, 13, 5, 28, 20, 12, 4,
] 

PC2 = [
    14, 17, 11, 24, 1, 5, 3, 28, 15, 6, 21, 10,
    23, 19, 12, 4, 26, 8, 16, 7, 27, 20, 13, 2,
    41, 52, 31, 37, 47, 55, 30, 40, 51, 45, 33, 48,
    44, 49, 39, 56, 34, 53, 46, 42, 50, 36, 29, 32,
]  

SHIFTS = [1, 1, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1]


def hex_to_bits(text):
    """'0F' -> '00001111'."""
    return "".join(format(int(ch, 16), "04b") for ch in text)


def bits_to_hex(bits):
    """'00001111' -> '0F'."""
    return "".join(format(int(bits[i : i + 4], 2), "X") for i in range(0, len(bits), 4))


def permute(bits, table):
    """Output bit i is input bit table[i] (tables count from 1)."""
    return "".join(bits[position - 1] for position in table)


def xor(a, b):
    return "".join("1" if x != y else "0" for x, y in zip(a, b))


def rotate_left(bits, places):
    return bits[places:] + bits[:places]


def round_keys(key_hex):
    """All 16 round keys (48 bits each) from a 64-bit key in hex."""
    key = permute(hex_to_bits(key_hex), PC1)
    c, d = key[:28], key[28:]
    keys = []
    for shift in SHIFTS:
        c, d = rotate_left(c, shift), rotate_left(d, shift)
        keys.append(permute(c + d, PC2))
    return keys


def f(right, key):
    """The DES round function on a 32-bit half and a 48-bit round key."""
    mixed = xor(permute(right, E), key)
    out = ""
    for i, box in enumerate(S_BOXES):
        six = mixed[6 * i : 6 * i + 6]
        row = int(six[0] + six[5], 2)
        column = int(six[1:5], 2)
        out += format(box[row][column], "04b")
    return permute(out, P)


def crypt(block_hex, keys):
    """IP, 16 rounds with the given key order, swap, IP^-1."""
    block = permute(hex_to_bits(block_hex), IP)
    left, right = block[:32], block[32:]
    for key in keys:
        left, right = right, xor(left, f(right, key))
    return bits_to_hex(permute(right + left, IP_INV))


def encrypt(plaintext, key):
    """Encrypt one 64-bit block (16 hex digits).

    >>> encrypt("0123456789ABCDEF", "133457799BBCDFF1")
    '85E813540F0AB405'
    """
    return crypt(plaintext, round_keys(key))


def decrypt(ciphertext, key):
    """Decrypt one block: the same steps with the round keys reversed.

    >>> decrypt("85E813540F0AB405", "133457799BBCDFF1")
    '0123456789ABCDEF'
    """
    return crypt(ciphertext, round_keys(key)[::-1])


# ------------------------------------------------------------ menu description

BLOCK64 = hex_block(64)
KEY = Param("key", "Enter the key (16 hex digits)", BLOCK64)

ALGORITHM = Algorithm(
    name="DES (64-bit)",
    summary="Full DES: 64-bit blocks, 16 rounds, 8 S-boxes. Blocks and keys in hex.",
    tools=[
        Tool(
            name="Encrypt one block",
            description="Encrypts 16 hex digits (64 bits) with a 64-bit key.\n",
            params=[
                Param("plaintext", "Enter the block (16 hex digits)", BLOCK64),
                KEY,
            ],
            run=encrypt,
            example={"plaintext": "0123456789ABCDEF", "key": "133457799BBCDFF1"},
        ),
        Tool(
            name="Decrypt one block",
            description="Runs the 16 rounds with the round keys in reverse order.",
            params=[
                Param("ciphertext", "Enter the block (16 hex digits)", BLOCK64),
                KEY,
            ],
            run=decrypt,
            example={"ciphertext": "85E813540F0AB405", "key": "133457799BBCDFF1"},
        ),
    ],
)


if __name__ == "__main__":
    from ui.menu import launch, run_algorithm

    launch(run_algorithm, ALGORITHM)