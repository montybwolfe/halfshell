"""Where things are, and how to read an atom's settings and the presets."""
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LETTERS = "spdf"


def load_atom(name):
    with open(ROOT / "atoms" / f"{name}.toml", "rb") as f:
        return tomllib.load(f)


def load_presets():
    with open(ROOT / "presets.toml", "rb") as f:
        return tomllib.load(f)


def data(atom, filename):
    return ROOT / "data" / atom["name"] / filename


def shells(atom):
    """The electron configuration as {"1s": 2, "2s": 2, ...}."""
    return {s: int(n) for s, n in re.findall(r"(\d[spdf])(\d+)", atom["physics"]["configuration"])}


def ang(subshell):
    """l for a subshell name: "4f" -> 3."""
    return LETTERS.index(subshell[1])
