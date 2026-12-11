# Cryptology Portfolio: Documentation

How to install and start the program is in [README.md](README.md). For each module, this document gives the background theory, the algorithm, and the file and menu path to run it.

## Contents

1. [How the program is organized](#1-how-the-program-is-organized)
2. [Classical cryptosystems](#2-classical-cryptosystems)
3. [Basic number theory (cryptomath)](#3-basic-number-theory-cryptomath)
4. [Data Encryption Standard and AES](#4-data-encryption-standard-and-aes)
5. [RSA](#5-rsa)
6. [Topics: ElGamal and Shamir secret sharing](#6-topics-elgamal-and-shamir-secret-sharing)

---

## 1. How the program is organized

```
main.py            the main menu
ui/                the menu system (the only code that reads input and prints)
classical/         affine, Vigenère, frequency, ADFGX, LFSR
cryptomath/        gcd, inverses, mod_pow, matrices, primitive roots, primes, factoring
blockciphers/      simplified DES, differential attack, DES, AES, GF(2^8)
rsaA/              RSA
topics/            ElGamal, Shamir secret sharing
```

- Algorithm modules (`classical/`, `cryptomath/`, `blockciphers/`, `rsaA/`, `topics/`) contain plain functions. They take values, return values, and raise `ValueError` with a clear message on invalid input. They never print or ask for input, so other modules can reuse them; RSA, for example, uses `mod_pow` and `find_mod_inverse` from `cryptomath`.
- The menu layer (`ui/`) describes each action as a `Tool` with a name, a description, its inputs and a built-in example. `ui/menu.py` reads these descriptions, asks for the inputs, calls the function and prints the result.


---

## 2. Classical cryptosystems

Letters are numbered $A = 0, \dots, Z = 25$ and letter arithmetic is mod 26. Text is uppercased and everything except A–Z is removed before encrypting (`classical/text.py`).

### 2.1 Letter frequency

**Background.** English letters are not equally common (E about 12.7%, T 9.1%, A 8.2%; J, Q, X, Z under 0.3% each). Substitution ciphers keep this pattern, so frequencies are the basis of the attacks. Two measures are used:

- English score: $\sum_i f_i e_i$, the dot product of the text's frequencies with English frequencies. About 0.066 for English, 0.038 for random letters.
- Index of coincidence: $\mathrm{IC} = \sum_i \frac{n_i (n_i - 1)}{N (N - 1)}$, the chance that two random letters of the text are equal. About 0.066 for English and 0.038 for random text, and unchanged when the letters are shifted.

**Algorithm.** Count each letter A–Z, divide by the total, and sort by count.

**How to run.** Menu: *Classical cryptosystems → Letter frequency → Count letter frequencies*. Code: `classical/frequency.py` (`letter_counts`, `letter_frequencies`, `english_score`, `index_of_coincidence`). Input: any text.

### 2.2 Affine cipher

**Background.** Encryption is $y = (\alpha x + \beta) \bmod 26$ and decryption is $x = \alpha^{-1}(y - \beta) \bmod 26$. The inverse exists only when $\gcd(\alpha, 26) = 1$, so $\alpha$ is one of 1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25, giving $12 \times 26 = 312$ keys.

Attack (ciphertext only): each letter always maps to the same letter, so common ciphertext letters likely stand for common English letters. Guessing $p_1 \to c_1$ and $p_2 \to c_2$ gives $\alpha (p_1 - p_2) \equiv c_1 - c_2 \pmod{26}$. Because 26 is not prime this can have zero, one or two solutions, so it is solved with `solve_linear_congruence`. Then $\beta = c_1 - \alpha p_1$.

**Algorithm (attack).**

1. Find the 6 most common ciphertext letters.
2. For every ordered pair of them, guess a pair of plaintext letters from E, T, A, O, I, N, S and solve for $(\alpha, \beta)$.
3. Decrypt with every valid key and compute the English score.
4. Report the best-scoring keys. About 60 or more letters of ciphertext works well.

**How to run.** Menu: *Classical cryptosystems → Affine cipher → Encrypt / Decrypt / Attack: letter frequencies*. Code: `classical/affine.py` (`encrypt`, `decrypt`, `frequency_attack`). Input: text, $\alpha$ from the list above, and any whole number for $\beta$ (taken mod 26). An invalid $\alpha$ gives an error message.

### 2.3 Vigenère cipher

**Background.** With a key word of length $L$, letter $i$ is shifted by key letter $i \bmod L$: $y_i = (x_i + k_{i \bmod L}) \bmod 26$. This flattens the letter frequencies, but every $L$-th letter has the same shift, so the ciphertext is $L$ interleaved shift ciphers.

Attack:

- Key length: split the ciphertext into $L$ columns (letters $0, L, 2L, \dots$; $1, L + 1, \dots$; and so on). For the right $L$ each column is shifted English with IC near 0.066; otherwise the IC is near 0.038. Pick the $L$ with the highest average IC. Multiples of the true length also score high, so the smallest high-scoring length is the answer.
- Key: each column is a shift cipher. For each shift $s$, compute $\sum_i W_i \, e_{(i - s) \bmod 26}$, where $W$ is the column's frequencies. The largest value gives the shift, which is that column's key letter.

**How to run.** Menu: *Classical cryptosystems → Vigenere cipher → Encrypt / Decrypt / Attack step 1 / Attack step 2 / Full attack*. Code: `classical/vigenere.py` (`encrypt`, `decrypt`, `guess_key_length`, `find_key`, `attack`). Input: text and a key word (letters only). The attack needs a few hundred letters of ciphertext.

### 2.4 ADFGX cipher

**Background.** A German field cipher from 1918 that combines substitution and transposition. A 5 × 5 square (I and J share a cell) with rows and columns labelled A, D, F, G, X replaces each letter by its row and column label. The labels are then written in rows under a second keyword and the columns are read in alphabetical order of that keyword. The transposition splits up the two labels of each letter, so frequency analysis does not work directly.

**Algorithm.**

- Square: the square keyword's letters (J as I, no repeats), then the rest of the alphabet.
- Encrypt: replace each letter by its two labels, write them in rows as wide as the transposition keyword, and read the columns in alphabetical order of the keyword (ties left to right).
- Decrypt: work out each column's length from the message length, refill the columns in keyword order, read the rows, and turn each pair of labels back into a letter. J comes back as I.

**How to run.** Menu: *Classical cryptosystems → ADFGX cipher → Encrypt / Decrypt / Show the square*. Code: `classical/adfgx.py` (`build_square`, `encrypt`, `decrypt`). Input: text and two keywords.

### 2.5 LFSR stream cipher and attack

**Background.** A linear feedback shift register of length $m$ produces bits from $m$ starting bits and the recurrence

$$x_{n+m} = c_0 x_n + c_1 x_{n+1} + \dots + c_{m-1} x_{n+m-1} \pmod 2.$$

The taps $c_0, \dots, c_{m-1}$ and the starting bits are the key, and the message is XORed with the stream. Unlike a one-time pad, the stream comes from a short key instead of being truly random, and it repeats with period at most $2^m - 1$.

Attack (known plaintext): plaintext XOR ciphertext gives keystream bits. For a guessed $m$, the recurrence gives $m$ linear equations in the $m$ taps:

$$\begin{pmatrix} x_1 & \cdots & x_m \\ \vdots & & \vdots \\ x_m & \cdots & x_{2m-1} \end{pmatrix} \begin{pmatrix} c_0 \\ \vdots \\ c_{m-1} \end{pmatrix} \equiv \begin{pmatrix} x_{m+1} \\ \vdots \\ x_{2m} \end{pmatrix} \pmod 2.$$

If the matrix is invertible mod 2 (using [3.3](#33-inverse-of-a-matrix-mod-n)), this gives the taps. Only $2m$ keystream bits are needed.

**Algorithm (attack).**

1. XOR the known plaintext bits with the start of the ciphertext to get keystream bits.
2. For $m = 1, 2, \dots$, try to solve the $m \times m$ system mod 2; skip $m$ if the matrix is not invertible.
3. Keep the first $m$ whose taps regenerate all known keystream bits.
4. Generate the full keystream and decrypt the message.

**How to run.** Menu: *Classical cryptosystems → LFSR stream cipher → Show the keystream / Encrypt / Decrypt / Attack: known plaintext*. Code: `classical/lfsr.py` (`keystream`, `encrypt`, `decrypt`, `find_recurrence`, `known_plaintext_attack`). Input: taps and starting bits as `0`/`1` strings of the same length. Text is converted to bits through its UTF-8 bytes, and ciphertext is shown in hex.

---

## 3. Basic number theory (cryptomath)

Code: `cryptomath/`. Menu: *Basic number theory → Cryptomath basics* and *Cryptomath extras*.

### 3.1 gcd, extended gcd and modular inverse

**Background.** The Euclidean algorithm repeats $\gcd(a, b) = \gcd(b, a \bmod b)$ until the remainder is 0. The extended version also finds $x, y$ with $ax + by = \gcd(a, b)$, which solves $ax + by = c$ whenever $\gcd(a, b)$ divides $c$.

The inverse of $a$ mod $n$ exists exactly when $\gcd(a, n) = 1$: then $ax + ny = 1$, so $ax \equiv 1 \pmod n$ and $x$ is the inverse. More generally, $ax \equiv b \pmod n$ has a solution only when $g = \gcd(a, n)$ divides $b$, and then it has $g$ solutions mod $n$.

**Algorithm (extended gcd).** Keep two rows $(r, s, t)$ with $r = as + bt$, starting from $(a, 1, 0)$ and $(b, 0, 1)$. Subtract $q = \lfloor r_1 / r_2 \rfloor$ times the second row from the first and swap. When the remainder reaches 0, the other row is $(\gcd, x, y)$.

**How to run.** Menu: *Basic number theory → Cryptomath basics → gcd(a, b) / extendedgcd(a, b) / findModInverse(a, n) / Solve a\*x = b (mod n)*. Code: `cryptomath/basics.py` (`gcd`, `extended_gcd`, `find_mod_inverse`, `solve_linear_congruence`). Input: whole numbers of any size. The handout names `extendedgcd` and `findModInverse` also work.

### 3.2 Fast modular exponentiation

**Background.** RSA and ElGamal need $b^e \bmod n$ with exponents of hundreds of digits. Square-and-multiply uses the binary digits of $e$ and needs about $2 \log_2 e$ multiplications, reducing mod $n$ each time.

**Algorithm.** Start with result = 1. For each bit of $e$ from the lowest: if the bit is 1, multiply the result by $b$; then square $b$. Reduce mod $n$ after every step.

**How to run.** Menu: *Basic number theory → Cryptomath basics → mod_pow(base, exp, n)*. Code: `cryptomath/basics.py` (`mod_pow`). Input: whole numbers of any size. A negative exponent uses the inverse of the base, so the base must then be coprime to $n$.

### 3.3 Inverse of a matrix mod n

**Background.** A square matrix $M$ is invertible mod $n$ exactly when $\gcd(\det M, n) = 1$. It is used for Hill-type ciphers and the LFSR attack (mod 2). Gauss–Jordan elimination row-reduces $[M \mid I]$ to $[I \mid M^{-1}]$, but mod $n$ a pivot can only be scaled to 1 if it is coprime to $n$. With a composite modulus such as 26, a column might contain only entries like 2 and 13, neither invertible mod 26, even though the matrix is invertible. The code then runs the Euclidean algorithm on the column with row subtractions, which turns the pivot into the gcd of the column's entries, and that gcd is invertible whenever the matrix is.

**Algorithm.** For each column: use Euclidean row steps until the pivot is invertible (or report that the matrix is not invertible), scale the pivot row so the pivot is 1, and clear the rest of the column.

**How to run.** Menu: *Basic number theory → Cryptomath extras → Inverse of a matrix mod n*. Code: `cryptomath/matrix.py` (`matrix_inverse_mod`). Input: rows separated by `;`, for example `1 2; 3 4`.

### 3.4 Primitive roots

**Background.** $g$ is a primitive root mod $n$ when its order is $\varphi(n)$, so its powers reach every number coprime to $n$. Primitive roots are the bases for Diffie–Hellman and ElGamal. The order always divides $\varphi(n)$, and if it is smaller it divides $\varphi(n)/q$ for some prime $q \mid \varphi(n)$. So $g$ is a primitive root exactly when

$$g^{\varphi(n)/q} \not\equiv 1 \pmod n \quad \text{for every prime } q \mid \varphi(n).$$

**Algorithm.** Check $\gcd(g, n) = 1$, compute $\varphi(n)$ and its prime factors, and test each $g^{\varphi(n)/q}$ with `mod_pow`.

**How to run.** Menu: *Basic number theory → Cryptomath extras → Verify a primitive root / Find the smallest primitive root*. Code: `cryptomath/roots.py` (`is_primitive_root`, `find_primitive_root`).

---

## 4. Data Encryption Standard and AES

Code: `blockciphers/`. Menu: *Data Encryption Standard*.

### 4.1 Simplified DES

**Background.** A Feistel cipher splits the block into halves and repeats $L_i = R_{i-1}$, $R_i = L_{i-1} \oplus f(R_{i-1}, K_i)$. Decryption runs the same rounds with the keys reversed, for any function $f$, so $f$ does not need to be invertible.

Simplified DES has 12-bit blocks, a 9-bit key and 4 rounds. $K_i$ is the 8 key bits starting at bit $i$ (wrapping around). $f(R, K_i)$ expands $R$ from 6 to 8 bits ($r_1 r_2 r_3 r_4 r_5 r_6 \to r_1 r_2 r_4 r_3 r_4 r_3 r_5 r_6$), XORs with $K_i$, and sends the first 4 bits through S-box S1 and the last 4 through S2. Each S-box takes the first bit as the row and the other three as the column, and outputs 3 bits.

**How to run.** Menu: *Data Encryption Standard → Simplified DES → Encrypt (showing every round) / Decrypt*. Code: `blockciphers/sdes.py` (`encrypt`, `decrypt`, `trace`). Input: 12 plaintext bits and 9 key bits.

### 4.2 Differential cryptanalysis of 3-round simplified DES

**Background.** A chosen-plaintext attack that follows the XOR difference of two inputs through the cipher. A key XORed into both inputs cancels: $(x \oplus K) \oplus (x^* \oplus K) = x \oplus x^*$.

Encrypt $L_1 R_1$ and $L_1^* R_1^*$ with the same right half. Writing $X' = X \oplus X^*$, three rounds give

$$R_4' = L_1' \oplus f(L_4, K_3) \oplus f(L_4^*, K_3).$$

So the attacker knows the S-box input XOR $E(L_4) \oplus E(L_4^*)$ (the key cancels) and the output XOR $R_4' \oplus L_1'$. The S-boxes are not linear, so only some inputs $x$ give that output XOR, and each one means the key bits are $x \oplus E(L_4)$. Intersecting over a few pairs leaves one key. (The rounds are numbered 1–3 here; the book calls them 2–4.)

**Algorithm.**

1. Encrypt random pairs of blocks with equal right halves.
2. For each pair and S-box, list the 4-bit inputs that give the observed output XOR and turn them into candidate key halves.
3. Intersect the candidates over all pairs until one value is left for each half. Together they form $K_3$.
4. $K_3$ contains every key bit except bit 2. Try both values of that bit and keep the one that reproduces a known encryption.

**How to run.** Menu: *Data Encryption Standard → Differential cryptanalysis (3 rounds) → Attack a hidden key*. Code: `blockciphers/differential.py` (`attack`, `run_attack`). Input: a secret 9-bit key, which the attack only uses through encryptions, and the maximum number of pairs.

### 4.3 DES

**Background.** DES encrypts 64-bit blocks with a 64-bit key (56 bits used; every 8th bit is parity) in 16 Feistel rounds: apply the initial permutation IP, run the 16 rounds, swap the halves to $R_{16} L_{16}$, and apply $\mathrm{IP}^{-1}$.

$f(R, K)$ expands $R$ from 32 to 48 bits (table E), XORs with the 48-bit round key, sends each 6-bit piece through its S-box (outer two bits choose the row, middle four the column, 4 bits out), and permutes the 32 output bits (table P).

Key schedule: PC-1 selects 56 bits and splits them into halves $C$ and $D$. Each round rotates both halves left by 1 or 2 places, and PC-2 picks 48 bits as the round key. All 16 keys are computed at once, so decryption uses the same code with the key list reversed.

**How to run.** Menu: *Data Encryption Standard → DES (64-bit) → Encrypt one block / Decrypt one block*. Code: `blockciphers/des.py` (`round_keys`, `f`, `encrypt`, `decrypt`). Input: 16 hex digits for the block and for the key. The tables are the standard ones from FIPS 46-3, and $\mathrm{IP}^{-1}$ is the table from the handout.

### 4.4 AES-128

**Background: GF(2⁸).** Each byte is a polynomial of degree at most 7 with coefficients 0 or 1. Addition is XOR, and multiplication is polynomial multiplication reduced modulo the irreducible $m(x) = x^8 + x^4 + x^3 + x + 1$. Every non-zero byte then has an inverse, so the 256 bytes form a field.

**Background: the cipher.** The 16-byte block is a 4 × 4 grid of bytes (the state), filled column by column. AES-128 has 10 rounds of four layers:

| Layer | What it does |
|---|---|
| SubBytes | Replaces each byte by its GF(2⁸) inverse followed by a fixed affine map. The only non-linear layer; without it AES would be affine and breakable with linear algebra. |
| ShiftRows | Rotates row $r$ left by $r$ places, spreading bytes across columns. |
| MixColumns | Multiplies each column by a fixed GF(2⁸) matrix (rows are rotations of `02 03 01 01`). |
| AddRoundKey | XORs the state with the round key. |

An extra AddRoundKey comes before round 1, and the last round has no MixColumns. Decryption applies the inverse layers in reverse order.

Key schedule: the key is expanded to 44 four-byte words (11 round keys). Each new word is the previous word XOR the word four places back; for every fourth word, the previous word is first rotated by one byte, passed through the S-box and XORed with a round constant.

The code computes the S-box from the GF(2⁸) inverse and the affine map instead of storing it as a table.

**How to run.** Menu: *Data Encryption Standard → AES-128 → Encrypt one block / Decrypt one block / Multiply two bytes in GF(2^8)*. Code: `blockciphers/aes.py` (`encrypt`, `decrypt`, `key_expansion`) and `blockciphers/gf256.py` (`gf_multiply`, `gf_inverse`). Input: 32 hex digits for the block and the key.

---

## 5. RSA

Code: `cryptomath/primes.py`, `cryptomath/factoring.py` and `rsaA/rsa.py`. Menu: *RSA*.

### 5.1 Primality tests and random primes

**Background.**

| Test | Idea | Notes |
|---|---|---|
| Trial division | Divide by 2 and every odd number up to $\sqrt n$. | Always correct; too slow for large $n$. |
| Fermat | A prime $n$ satisfies $a^{n-1} \equiv 1 \pmod n$ for every $a$ coprime to $n$. | Carmichael numbers (e.g. $561 = 3 \cdot 11 \cdot 17$) pass for every coprime $a$. |
| Miller–Rabin | Write $n - 1 = 2^s d$ with $d$ odd and square $a^d$ up to $s$ times. For a prime the sequence starts at 1 or reaches $-1$, since 1 has no other square roots mod a prime. | Error at most $4^{-t}$ for $t$ rounds. The default. |
| Solovay–Strassen | An odd prime $n$ satisfies $a^{(n-1)/2} \equiv \left(\frac{a}{n}\right) \pmod n$ (Jacobi symbol, computed by quadratic reciprocity). | Error at most $2^{-t}$ for $t$ rounds. |

The random tests are never wrong when they say "composite"; "prime" is correct with very high probability. 20 rounds are used by default.

random_prime(b) picks random odd $b$-bit numbers with the top bit set ($2^{b-1} \le p < 2^b$) until one passes Miller–Rabin. About 1 in $0.35\,b$ such odd numbers is prime, so this is quick even for 1024 bits.

**How to run.** Menu: *RSA → Primes → is_prime(n) / random_prime(b)*. Code: `cryptomath/primes.py` (`trial_division`, `fermat_test`, `miller_rabin`, `jacobi`, `solovay_strassen`, `is_prime`, `random_prime`). Input for `is_prime`: $n$ and a method (`trial`, `fermat`, `miller-rabin` or `solovay-strassen`).

### 5.2 Factoring

**Background.** RSA is only secure if $n = pq$ cannot be factored. Each method is fast for a certain kind of number, which shows what RSA primes must avoid.

| Method | Idea | Fast when |
|---|---|---|
| Fermat | Search $x = \lceil \sqrt n \rceil, \lceil \sqrt n \rceil + 1, \dots$ until $x^2 - n = y^2$; then $n = (x - y)(x + y)$. | The factors are close together. |
| Pollard rho | Iterate $x \to x^2 + c \bmod n$. Mod a factor $p$ the sequence repeats after about $\sqrt p$ steps; Floyd's cycle detection finds it and $\gcd(x - y, n)$ gives $p$. | $n$ has a smallish factor. |
| Pollard $p - 1$ | Compute $a = 2^{B!} \bmod n$ with $B = 100000$. If $p - 1 \mid B!$, then $a \equiv 1 \pmod p$, so $\gcd(a - 1, n)$ contains $p$. | Some $p - 1$ has only small prime factors. |
| SQUFOF (Shanks) | Expand $\sqrt{kn}$ as a continued fraction until a perfect square appears, then a second expansion gives a factor. Small multipliers $k$ are tried if $n$ alone gets stuck. | Medium-sized $n$; time grows like $n^{1/4}$. |

A method that fails reports the failure instead of a wrong answer, so another method can be tried.

**How to run.** Menu: *RSA → Factoring → factor(n, m)*. Code: `cryptomath/factoring.py` (`fermat_factor`, `pollard_rho`, `pollard_p_minus_1`, `squfof`, `factor`, `factorize`). Input: a composite $n$ and a method (`fermat`, `rho`, `p-1` or `squfof`). A product of two random 32-bit primes (about 20 digits) factors in under a second with `rho` or `squfof`, and two 40-bit primes (about 24 digits) in a few seconds. Fermat and $p - 1$ only succeed on numbers with the structure described above.

### 5.3 RSA

**Background.**

1. Choose random primes $p, q$ of the same size; $n = pq$ and $\varphi(n) = (p - 1)(q - 1)$.
2. Choose $e$ with $\gcd(e, \varphi(n)) = 1$ (the program uses $e = 65537$) and compute $d = e^{-1} \bmod \varphi(n)$.
3. Public key $(n, e)$; private key $d$, with $p$ and $q$ kept secret.

Encryption is $c = m^e \bmod n$ and decryption is $m = c^d \bmod n$. Since $ed = 1 + k\varphi(n)$, Euler's theorem gives $c^d = m \cdot (m^{\varphi(n)})^k \equiv m \pmod n$ when $\gcd(m, n) = 1$; otherwise the same holds mod $p$ and mod $q$ separately and the CRT combines them.

Factoring $n$ gives $\varphi(n)$ and then $d$, so $p$ and $q$ must be large, random and not close together (see [5.2](#52-factoring)).

Messages are converted to a number by reading their UTF-8 bytes as one base-256 number (`cryptomath/encoding.py`). The number must be smaller than $n$.

**How to run.** Menu: *RSA → RSA → Full demo / Generate keys / Encrypt a message / Decrypt a message*. Code: `rsaA/rsa.py` (`generate_keys`, `encrypt_text`, `decrypt_text`, `demo`).

---

## 6. Topics: ElGamal and Shamir secret sharing

Code: `topics/`. Menu: *Topics*.

### 6.1 ElGamal

**Background.** For a large prime $p$ and primitive root $\alpha$, computing $\beta = \alpha^a \bmod p$ is fast, but finding $a$ from $\beta$ (the discrete logarithm problem) has no known efficient method when $p - 1$ has a large prime factor. ElGamal's security rests on this.

- Keys: a safe prime $p = 2q + 1$ ($q$ prime), so by [3.4](#34-primitive-roots) $g$ is a primitive root exactly when $g^2 \not\equiv 1$ and $g^q \not\equiv 1$. Pick such an $\alpha$ and a secret $a$; publish $(p, \alpha, \beta = \alpha^a)$.
- Encrypt $m < p$ with a fresh random $k$: $r = \alpha^k \bmod p$, $t = \beta^k m \bmod p$.
- Decrypt: $m = t \cdot (r^a)^{-1} \bmod p$, since $r^a = \alpha^{ka} = \beta^k$.

Each message needs a new $k$. Reusing $k$ masks two messages with the same $\beta^k$, so one known plaintext reveals the other.

**How to run.** Menu: *Topics → ElGamal → Full demo / Generate keys / Encrypt a number / Decrypt a number*. Code: `topics/elgamal.py` (`safe_prime`, `generate_keys`, `encrypt_number`, `decrypt_number`, `demo`). Text is converted to a number as for RSA and must be smaller than $p$ (about bits/8 characters).

### 6.2 Shamir secret sharing

**Background.** A $(t, w)$ threshold scheme splits a secret into $w$ shares so that any $t$ recover it and $t - 1$ reveal nothing. It relies on $t$ points determining a unique polynomial of degree $t - 1$.

- Split: with random $a_1, \dots, a_{t-1}$ mod a prime $p$, let $f(x) = s + a_1 x + \dots + a_{t-1} x^{t-1}$, where $s$ is the secret. The shares are $(1, f(1)), \dots, (w, f(w))$.
- Recover: Lagrange interpolation gives $s = f(0) = \sum_i y_i \prod_{j \ne i} \frac{x_j}{x_j - x_i} \pmod p$, with division by modular inverses.
- Security: for every possible secret there is exactly one polynomial of degree $t - 1$ through $t - 1$ shares and $(0, \text{secret})$, so those shares leave every secret equally likely.

**How to run.** Menu: *Topics → Shamir secret sharing → Split a secret / Recover a secret*. Code: `topics/shamir.py` (`split`, `recover`, `split_text`, `recover_text`). The prime is $p = 2^{127} - 1$, which holds secrets of up to 15 characters. Shares are entered as `x:y` pairs separated by commas.
