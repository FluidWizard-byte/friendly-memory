# Cryptology Portfolio

An interactive Python program covering classical ciphers, a cryptomath library, DES and AES, RSA, ElGamal and Shamir secret sharing.

**The write-up (theory, algorithms and examples for every module) is in [DOCUMENTATION.md](DOCUMENTATION.md).**

## Requirements

- Python 3.10 or newer. No other packages are needed.
- Check your version by typing `python --version` in a terminal. On macOS or Linux you may need `python3` instead of `python`.
- If Python is missing, install it from <https://www.python.org/downloads/>. On Windows, tick **Add Python to PATH** during installation.

## How to run

1. Download this repository: click the green **Code** button, then **Download ZIP**, and unzip it.
2. Open a terminal (bash/ powershell/ command prompt) in the unzipped folder (the one that contains `main.py`).
3. Start the program:

   ```
   python main.py
   ```

4. Choose a section, then an algorithm, then an action. Each action explains what it does and asks for its inputs one at a time.

## Controls

| Where | Type | Effect |
|---|---|---|
| A numbered menu | `1`, `2`, ... | choose that option |
| A numbered menu | `b` | go back (exit at the top menu) |
| A numbered menu | `q` | quit |
| An input prompt | `:b` / `:q` | go back / quit |
| Anywhere | `Ctrl+C` | quit |

## Trying it out

Every action asks **"Use the built-in example? [y/N]"**. Answer `y` to run it on a prepared example without typing anything.

## Input formats

| Module | Input |
|---|---|
| Affine, Vigenère, ADFGX | Any text. Only letters are used; spaces and punctuation are removed and letters are uppercased. |
| LFSR | Taps and starting bits as strings of `0` and `1`. Ciphertext is in hex. |
| Simplified DES | 12-bit blocks and a 9-bit key, as strings of `0` and `1`. |
| DES | 16 hex digits for the block and the key. |
| AES-128 | 32 hex digits for the block and the key. |
| Matrix inverse | Rows separated by `;`, for example `1 2; 3 4`. |
| RSA, ElGamal | Short text messages; the message must be smaller than the modulus. |
| Shamir | Secrets up to 15 characters. Shares are entered as `x:y` pairs separated by commas. |

