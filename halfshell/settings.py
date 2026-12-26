"""Where things are, and how to read an atom's settings and the presets."""
import os
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("HALFSHELL_OUT", ROOT / "out"))
LETTERS = "spdf"
LAYERS = ("core", "featured", "outer")


def load_atom(name):
    """An atom's settings. Stops with a list of what's wrong if they can't be right."""
    file = ROOT / "atoms" / f"{name}.toml"
    try:
        with open(file, "rb") as f:
            atom = tomllib.load(f)
    except tomllib.TOMLDecodeError as problem:
        sys.exit(f"{file} can't be read: {problem}")
    with open(ROOT / "atoms" / "holmium.toml", "rb") as f:
        wrong = different(atom, tomllib.load(f))
    if not wrong and atom["name"] != name:
        wrong = [f'name is "{atom["name"]}", but the file is {name}.toml']
    wrong = wrong or impossible(atom)
    if wrong:
        sys.exit(f"{file} needs fixing:\n" + "\n".join(f"  {w}" for w in wrong))
    return atom


def load_presets():
    with open(ROOT / "presets.toml", "rb") as f:
        return tomllib.load(f)


def data(atom, filename):
    return ROOT / "data" / atom["name"] / filename


def shells(atom):
    """The electron configuration as {"1s": 2, "2s": 2, ...}."""
    return parse(atom["physics"]["configuration"])


def parse(configuration):
    return {s: int(n) for s, n in re.findall(r"(\d[spdf])(\d+)", configuration)}


def ang(subshell):
    """l for a subshell name: "4f" -> 3."""
    return LETTERS.index(subshell[1])


def layer_of(atom, subshell):
    """"core", "featured", or "outer"."""
    placement = atom["placement"]
    return "featured" if subshell == placement["featured"] else placement["subshells"][subshell].get("layer", "core")


# Settings that an atom can leave out, and tables whose names are up to the atom
OPTIONAL = {"draft", "inner", "taper", "layer", "shape", "soft", "reflected", "featured_only", "others_only", "only_reflected"}
OWN_NAMES = {"placement.subshells", "physics.open_shell_m"}


def different(ours, model, where=""):
    """What's missing, unknown, or the wrong kind of value, going by holmium's settings."""
    wrong = []
    for key in sorted(model.keys() | ours.keys()):
        name = f"{where}.{key}".lstrip(".")
        if key not in ours:
            wrong += [f"{name} is missing"] if key not in OPTIONAL else []
        elif key not in model:
            wrong += [f"{name} isn't a setting"] if key not in OPTIONAL else []
        else:
            wrong += unlike(ours[key], model[key], name)
    return wrong


def unlike(value, model, name):
    number = (int, float)
    if isinstance(model, number) and not isinstance(model, bool):
        fits, kind = isinstance(value, number) and not isinstance(value, bool), "a number"
    else:
        fits, kind = isinstance(value, type(model)), {str: "text in quotes", bool: "true or false", list: "a list", dict: "a table"}[type(model)]
    if not fits:
        return [f"{name} should be {kind}"]
    if name in OWN_NAMES:
        sample = {k: v for row in model.values() if isinstance(row, dict) for k, v in row.items()} or next(iter(model.values()))
        rows = [(f"{name}.{k}", v) for k, v in value.items()]
    elif isinstance(model, dict):
        return different(value, model, name)
    elif isinstance(model, list) and model:
        if not isinstance(model[0], (dict, list)):          # like a colour, or [number, colour]
            if name.startswith("physics.open_shell_m"):         # one for each electron, so any length
                model = model[:1] * len(value)
            if len(value) != len(model):
                return [f"{name} should have {len(model)} values"]
            return [w for i, (v, m) in enumerate(zip(value, model), 1) for w in unlike(v, m, f"{name}[{i}]")]
        sample = {k: v for row in model for k, v in row.items()} if isinstance(model[0], dict) else model[0]
        rows = [(f"{name}[{i}]", v) for i, v in enumerate(value, 1)]
    else:
        return []
    return [w for n, v in rows for w in unlike(v, sample, n)]


def impossible(atom):
    """What can't be true of an atom."""
    wrong = []
    words = atom["physics"]["configuration"].split()
    for word in words:
        if not re.fullmatch(r"[1-9][spdf]\d+", word):
            wrong.append(f'configuration: "{word}" should look like 4f11')
    if wrong:
        return wrong
    held = shells(atom)
    if len(held) < len(words):
        wrong.append("configuration has the same subshell twice")
    for s, n in held.items():
        l = ang(s)
        if int(s[0]) <= l:
            wrong.append(f"configuration: there's no such subshell as {s}")
        elif int(s[0]) > l + 1 and f"{int(s[0]) - 1}{s[1]}" not in held:
            wrong.append(f"configuration has {s} but not {int(s[0]) - 1}{s[1]}")
        if not 1 <= n <= 4 * l + 2:
            wrong.append(f"configuration: {s} holds 1 to {4 * l + 2} electrons, not {n}")
    if sum(held.values()) != atom["number"]:
        wrong.append(f"configuration has {sum(held.values())} electrons, and a neutral atom of element {atom['number']} has {atom['number']}")
    ms = atom["physics"]["open_shell_m"]
    for s in ms.keys() | {s for s, n in held.items() if n < 4 * ang(s) + 2}:
        n = held.get(s, 0)
        if s not in held or n == 4 * ang(s) + 2:
            wrong.append(f"open_shell_m has {s}, which isn't an open shell")
        elif len(ms.get(s, [])) != n:
            wrong.append(f"open_shell_m needs one m for each of the {n} electrons in {s}")
        elif any(m != int(m) or abs(m) > ang(s) or ms[s].count(m) > 2 for m in ms[s]):
            wrong.append(f"open_shell_m.{s}: each m is a whole number from {-ang(s)} to {ang(s)}, used twice at most")
    placement = atom["placement"]
    for s in sorted(held.keys() ^ placement["subshells"].keys()):
        wrong.append(f"placement.subshells {'is missing' if s in held else 'has'} {s}{'' if s in held else ', which is not in the configuration'}")
    if placement["featured"] not in held:
        wrong.append(f"placement.featured is {placement['featured']}, which is not in the configuration")
    elif not sum(ms.get(placement["featured"], [0])):
        wrong.append(f"placement.featured is {placement['featured']}, which has no net current to show: its m values add up to 0")
    for s, row in placement["subshells"].items():
        if row.get("layer", "outer") != "outer":
            wrong.append(f'placement.subshells.{s}: layer can only be "outer". Leave it out for the core')
    if any(n < 1 or n != int(n) for v in atom["motion"]["repeats"].values() for n in (v if isinstance(v, list) else [v])):
        wrong.append("motion.repeats: each one is a whole number, 1 or more")
    return sorted(wrong)
