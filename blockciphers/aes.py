"""
AES-128: 128-bit blocks, 128-bit key, 10 rounds.

The 16-byte block is a 4 x 4 "state" of bytes, filled column by column.
Each round applies four layers:

    SubBytes     replace each byte b with S(b): its inverse in GF(2^8)
                 followed by a fixed affine map (this is the only
                 non-linear step)
    ShiftRows    rotate row r of the state left by r places
    MixColumns   multiply each column by a fixed matrix over GF(2^8)
    AddRoundKey  XOR with the round key

The first AddRoundKey comes before round 1, and the last round has no
MixColumns. The 11 round keys come from the key schedule.

The S-box is computed from GF(2^8).
"""

from blockciphers.gf256 import gf_inverse, gf_multiply
from ui.parsers import hex_block
from ui.spec import Algorithm, Param, Tool

ROUNDS = 10


def _affine(b):
    """AES affine map: bit i of the output is
    b_i ^ b_(i+4) ^ b_(i+5) ^ b_(i+6) ^ b_(i+7) ^ c_i  (indices mod 8, c = 0x63)."""
    out = 0
    for i in range(8):
        bit = (b >> i) ^ (b >> ((i + 4) % 8)) ^ (b >> ((i + 5) % 8))
        bit ^= (b >> ((i + 6) % 8)) ^ (b >> ((i + 7) % 8)) ^ (0x63 >> i)
        out |= (bit & 1) << i
    return out


SBOX = [_affine(gf_inverse(b)) for b in range(256)]
INV_SBOX = [0] * 256
for _b, _s in enumerate(SBOX):
    INV_SBOX[_s] = _b

MIX = [[2, 3, 1, 1], [1, 2, 3, 1], [1, 1, 2, 3], [3, 1, 1, 2]]
INV_MIX = [[14, 11, 13, 9], [9, 14, 11, 13], [13, 9, 14, 11], [11, 13, 9, 14]]


def bytes_from_hex(text):
    return [int(text[i : i + 2], 16) for i in range(0, len(text), 2)]


def hex_from_bytes(values):
    return "".join(format(b, "02X") for b in values)


def to_state(block):
    """16 bytes -> 4 x 4 state, filled column by column.

    state[row][col] = block[row + 4 * col]
    """
    return [[block[row + 4 * col] for col in range(4)] for row in range(4)]


def from_state(state):
    return [state[row][col] for col in range(4) for row in range(4)]


def sub_bytes(state, box=SBOX):
    return [[box[b] for b in row] for row in state]


def shift_rows(state, direction=1):
    """Rotate row r left by r places (direction -1 rotates right, to undo it)."""
    return [
        row[(r * direction) % 4 :] + row[: (r * direction) % 4]
        for r, row in enumerate(state)
    ]


def mix_columns(state, matrix=MIX):
    """Multiply each column by the matrix, over GF(2^8)."""
    out = [[0] * 4 for _ in range(4)]
    for col in range(4):
        for row in range(4):
            value = 0
            for k in range(4):
                value ^= gf_multiply(matrix[row][k], state[k][col])
            out[row][col] = value
    return out


def add_round_key(state, key_state):
    return [[state[r][c] ^ key_state[r][c] for c in range(4)] for r in range(4)]


def key_expansion(key):
    """The 11 round keys of AES-128, each as a 4 x 4 state.

    The key gives words w0..w3 (4 bytes each). Then, for i = 4..43:
        w_i = w_(i-4) XOR t,  where t = w_(i-1), except every 4th word,
        where t = SubWord(RotWord(w_(i-1))) XOR (Rcon, 0, 0, 0).
    Rcon starts at 1 and is multiplied by x (doubled in GF(2^8)) each time.
    """
    words = [key[4 * i : 4 * i + 4] for i in range(4)]
    rcon = 1
    for i in range(4, 4 * (ROUNDS + 1)):
        t = list(words[i - 1])
        if i % 4 == 0:
            t = t[1:] + t[:1]  # RotWord
            t = [SBOX[b] for b in t]  # SubWord
            t[0] ^= rcon
            rcon = gf_multiply(rcon, 2)
        words.append([a ^ b for a, b in zip(words[i - 4], t)])
    return [to_state(sum(words[4 * r : 4 * r + 4], [])) for r in range(ROUNDS + 1)]


def encrypt(plaintext, key):
    """Encrypt one 16-byte block.

    >>> encrypt("00112233445566778899AABBCCDDEEFF", "000102030405060708090A0B0C0D0E0F")
    '69C4E0D86A7B0430D8CDB78070B4C55A'
    """
    keys = key_expansion(bytes_from_hex(key))
    state = add_round_key(to_state(bytes_from_hex(plaintext)), keys[0])
    for r in range(1, ROUNDS + 1):
        state = shift_rows(sub_bytes(state))
        if r != ROUNDS:
            state = mix_columns(state)
        state = add_round_key(state, keys[r])
    return hex_from_bytes(from_state(state))


def decrypt(ciphertext, key):
    """Undo encrypt: inverse steps in reverse order.

    >>> decrypt("69C4E0D86A7B0430D8CDB78070B4C55A", "000102030405060708090A0B0C0D0E0F")
    '00112233445566778899AABBCCDDEEFF'
    """
    keys = key_expansion(bytes_from_hex(key))
    state = to_state(bytes_from_hex(ciphertext))
    for r in range(ROUNDS, 0, -1):
        state = add_round_key(state, keys[r])
        if r != ROUNDS:
            state = mix_columns(state, INV_MIX)
        state = sub_bytes(shift_rows(state, -1), INV_SBOX)
    return hex_from_bytes(from_state(add_round_key(state, keys[0])))


# ------------------------------------------------------------ menu description

BLOCK128 = hex_block(128)
KEY = Param("key", "Enter the key (32 hex digits)", BLOCK128)
EXAMPLE_KEY = "000102030405060708090A0B0C0D0E0F"

ALGORITHM = Algorithm(
    name="AES-128",
    summary="AES with a 128-bit key: 10 rounds of SubBytes, ShiftRows,\n"
    "MixColumns and AddRoundKey on a 4 x 4 grid of bytes.",
    tools=[
        Tool(
            name="Encrypt one block",
            description="Encrypts 32 hex digits (128 bits). The example is the\n"
            "test vector from the AES standard (FIPS-197, Appendix C.1).",
            params=[
                Param("plaintext", "Enter the block (32 hex digits)", BLOCK128),
                KEY,
            ],
            run=encrypt,
            example={
                "plaintext": "00112233445566778899AABBCCDDEEFF",
                "key": EXAMPLE_KEY,
            },
        ),
        Tool(
            name="Decrypt one block",
            description="Applies the inverse steps in reverse order.",
            params=[
                Param("ciphertext", "Enter the block (32 hex digits)", BLOCK128),
                KEY,
            ],
            run=decrypt,
            example={
                "ciphertext": "69C4E0D86A7B0430D8CDB78070B4C55A",
                "key": EXAMPLE_KEY,
            },
        ),
        Tool(
            name="Multiply two bytes in GF(2^8)",
            description="Polynomial multiplication mod x^8 + x^4 + x^3 + x + 1.\n"
            "Enter each byte as 2 hex digits.",
            params=[
                Param("a", "First byte (hex)", hex_block(8)),
                Param("b", "Second byte (hex)", hex_block(8)),
            ],
            run=lambda a, b: format(gf_multiply(int(a, 16), int(b, 16)), "02X"),
            example={"a": "57", "b": "83"},
        ),
    ],
)


if __name__ == "__main__":
    from ui.menu import launch, run_algorithm

    launch(run_algorithm, ALGORITHM)