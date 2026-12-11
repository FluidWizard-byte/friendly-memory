"""
Cryptology Portfolio main menu.

"""
from blockciphers import aes, des, differential, sdes
from classical import adfgx, affine, frequency, lfsr, vigenere
from cryptomath import menu as cryptomath_menu
from rsa_cipher import rsa
from topics import elgamal, shamir
from ui.menu import launch, run_main
from ui.spec import Section

TITLE = "CRYPTOLOGY PORTFOLIO"
INTRO = (
    "Pick a section, then an algorithm, then an action.\n"
)

SECTIONS = [
    Section("Classical cryptosystems",  [frequency.ALGORITHM, affine.ALGORITHM, vigenere.ALGORITHM, adfgx.ALGORITHM, lfsr.ALGORITHM]),
    Section( "Basic number theory", [cryptomath_menu.BASICS, cryptomath_menu.EXTRAS]),
    Section("RSA", [cryptomath_menu.PRIMES, cryptomath_menu.FACTORING, rsa.ALGORITHM]),
    Section("Data Encryption Standard", [sdes.ALGORITHM, differential.ALGORITHM, des.ALGORITHM, aes.ALGORITHM]),
    Section("Topics", [elgamal.ALGORITHM, shamir.ALGORITHM]),
]

if __name__ == "__main__":
    launch(run_main, TITLE, INTRO, SECTIONS)