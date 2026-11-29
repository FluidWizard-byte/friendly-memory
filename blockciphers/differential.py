"""

Here "3 rounds" means rounds 1, 2, 3 with keys K1, K2, K3 
Differential cryptanalysis on 3-round simplified DES (chosen-plaintext attack).

Pick two plaintexts with the same right half (R1 = R1*), so f(R1, K1) cancels
out in the output difference: R4' = L1' XOR f(L4, K3) XOR f(L4*, K3).

For the last round (key K3):
  - S-box input XOR:  E(L4) XOR E(L4*)  (K3 cancels out)
  - S-box output XOR: R4' XOR L1'

For each S-box, find 4-bit inputs x that yield the observed output XOR.

Each valid x gives a candidate key piece: x XOR (matching piece of E(L4)).
Intersect candidates across a few pairs to find K3 (8 of 9 key bits),
then try both values (0/1) for the remaining bit.
"""

import random

from blockciphers.sdes import S1, S2, encrypt, expand, round_key, sbox, xor
from ui.parsers import bits
from ui.spec import Algorithm, Param, Tool

ROUNDS = 3


def all_four_bits():
    return [format(x, "04b") for x in range(16)]


def sbox_key_candidates(box, input_xor, output_xor, known_input):
    """Key halves consistent with one S-box's input XOR and output XOR.

    known_input is the expanded half E(L4) (4 bits) for the first block.
    A key half k makes the S-box inputs  known_input XOR k  and
    (known_input XOR k) XOR input_xor.  Keep k when their outputs XOR to
    output_xor.
    """
    candidates = set()
    for x in all_four_bits():
        x_star = xor(x, input_xor)
        if xor(sbox(box, x), sbox(box, x_star)) == output_xor:
            candidates.add(xor(x, known_input))
    return candidates


def candidates_from_pair(plain1, cipher1, plain2, cipher2):
    """Possible left and right halves of K3 from one chosen pair."""
    l1, l1_star = plain1[:6], plain2[:6]
    l4, r4 = cipher1[:6], cipher1[6:]
    l4_star, r4_star = cipher2[:6], cipher2[6:]

    expanded, expanded_star = expand(l4), expand(l4_star)
    input_xor = xor(expanded, expanded_star)
    output_xor = xor(xor(r4, r4_star), xor(l1, l1_star))

    left = sbox_key_candidates(S1, input_xor[:4], output_xor[:3], expanded[:4])
    right = sbox_key_candidates(S2, input_xor[4:], output_xor[3:], expanded[4:])
    return left, right


def full_key_from_k3(k3):
    """K3 = key bits 3..9 then bit 1. Return both 9-bit keys (bit 2 unknown)."""
    # k3 = k3 k4 k5 k6 k7 k8 k9 k1  ->  key = k1 ? k3 k4 k5 k6 k7 k8 k9
    k1 = k3[7]
    return [k1 + b + k3[:7] for b in "01"]


def attack(encrypt_oracle, pairs=6, rng=None):
    """Run the attack against a black-box 3-round encryption function.

    Returns (log, k3, keys): the candidate sets after each pair, the
    recovered last-round key, and the list of 9-bit keys that fit
    (normally exactly one).
    """
    rng = rng or random.Random()
    left_keys = set(all_four_bits())
    right_keys = set(all_four_bits())
    log = []
    for _ in range(pairs):
        r1 = format(rng.getrandbits(6), "06b")
        l1, l1_star = rng.sample([format(x, "06b") for x in range(64)], 2)  # differ
        plain1, plain2 = l1 + r1, l1_star + r1
        left, right = candidates_from_pair(
            plain1, encrypt_oracle(plain1), plain2, encrypt_oracle(plain2)
        )
        left_keys &= left
        right_keys &= right
        log.append((plain1, plain2, sorted(left_keys), sorted(right_keys)))
        if len(left_keys) == 1 and len(right_keys) == 1:
            break
    
    
    candidate_k3 = [
        left + right for left in sorted(left_keys) for right in sorted(right_keys)
    ]
    matches = [key for k3 in candidate_k3 for key in full_key_from_k3(k3)]
    for test in range(2**12):
        if len(matches) <= 1:
            break
        block = format(test, "012b")
        expected = encrypt_oracle(block)
        matches = [key for key in matches if encrypt(block, key, ROUNDS) == expected]
    if not matches:
        raise ValueError("No key fits")
    k3 = round_key(matches[0], ROUNDS)
    return log, k3, matches


# ------------------------------------------------------------ menu description


def run_attack(secret_key, pairs):
    """Attack a 3-round cipher using secret_key as the hidden key."""

    def oracle(block):
        return encrypt(block, secret_key, ROUNDS)

    return attack(oracle, pairs)


def show_attack(result):
    log, k3, keys = result
    lines = ["Pair (L1R1, L1*R1*)          left K3 candidates   right K3 candidates"]
    for plain1, plain2, left, right in log:
        lines.append(f"{plain1} {plain2}   {','.join(left):20} {','.join(right)}")
    lines += ["", f"Last round key K3 = {k3}", f"Recovered key     = {', '.join(keys)}"]
    return "\n".join(lines)


ALGORITHM = Algorithm(
    name="Differential cryptanalysis (3 rounds)",
    summary="Chosen-plaintext attack on 3-round simplified DES.",
    tools=[
        Tool(
            name="Attack a hidden key",
            description="You choose a secret key; the attack only sees encryptions of\n"
            "pairs of blocks with equal right halves, and recovers the key.",
            params=[
                Param(
                    "secret_key", "Secret 9-bit key (hidden from the attack)", bits(9)
                ),
                Param("pairs", "Maximum number of chosen pairs", int),
            ],
            run=run_attack,
            show=show_attack,
            example={"secret_key": "100110101", "pairs": "8"},
        ),
    ],
)


if __name__ == "__main__":
    from ui.menu import launch, run_algorithm

    launch(run_algorithm, ALGORITHM)