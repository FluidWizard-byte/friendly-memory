"""
Cryptology Portfolio main menu.

"""
from classical import affine, frequency
from cryptomath import menu as cryptomath_menu
from ui.menu import launch, run_main
from ui.spec import Section

TITLE = "CRYPTOLOGY PORTFOLIO"
INTRO = (
    "Pick a section, then an algorithm, then an action.\n"
)

SECTIONS = [
    Section("Classical cryptosystems", [frequency.ALGORITHM, affine.ALGORITHM]),
    Section("Basic number theory", [cryptomath_menu.BASICS]),
]

if __name__ == "__main__":
    launch(run_main, TITLE, INTRO, SECTIONS)