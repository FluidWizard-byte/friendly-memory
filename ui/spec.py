"""
Data classes that describe what the menus should show.

Each module describes itself with these; ui/menu.py reads the descriptions
and does all the printing and asking.

    Section       e.g. "Classical cryptosystems"
    Algorithm     e.g. "Affine cipher"
    Tool          e.g. "Encrypt"
    Param         e.g. alpha
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Param:
    name: str  # keyword argument passed to Tool.run, e.g. "alpha"
    prompt: str  # what the user sees, e.g. "Enter alpha"
    parse: Callable[[str], Any]  # raw text -> checked value, or raises ValueError
    help: str = ""  # optional hint printed before the prompt


@dataclass
class Tool:
    name: str  # menu label
    description: str  # shown when the tool is chosen
    params: list  # list of Param, asked in order
    run: Callable[..., Any]  # the function that does the work
    show: Callable[[Any], str] = str  # turns run()'s result into printable text
    example: dict | None = None  # built-in example: param name -> raw input


@dataclass
class Algorithm:
    name: str
    summary: str  # shown above the list of tools
    tools: list = field(default_factory=list)


@dataclass
class Section:
    name: str
    algorithms: list = field(default_factory=list)