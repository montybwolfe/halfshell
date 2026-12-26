"""Checks of the calculation on light atoms, and of the settings. Run from the top folder: python tests/physics.py"""
import copy
import itertools
import sys
from pathlib import Path

import numpy as np
from pyscf import ao2mo, scf
from pyscf.x2c import sfx2c1e

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from halfshell.physics.orbitals import mean_radius, solve
from halfshell.settings import different, impossible, load_atom

failed = []


def check(name, ok, detail):
    print("ok    " if ok else "FAILED", name, "-", detail)
    if not ok:
        failed.append(name)


def element(symbol, number, configuration, basis="x2c-TZVPall"):
    return dict(symbol=symbol, number=number, physics=dict(basis=basis, configuration=configuration))


# Chromium has two open shells, 3d5 and 4s1. Its energy should be the average over all 504 ways to arrange those six
# electrons, so work out each one separately and take the average.
chromium = element("Cr", 24, "1s2 2s2 2p6 3s2 3p6 3d5 4s1")
_, _, energy, extra = solve(chromium)
mol, coeff, index = extra["mol"], extra["coeff"], extra["index"]


def orbital(l, k, m):
    c = np.zeros(mol.nao)
    c[index[l][m]] = coeff[l][:, k]
    return c


core = np.array([orbital(l, k, m) for l, k in ((0, 0), (0, 1), (0, 2), (1, 0), (1, 1)) for m in range(2 * l + 1)]).T
valence = np.array([orbital(2, 0, m) for m in range(5)] + [orbital(0, 3, 0)]).T
h = sfx2c1e.SpinFreeX2CHelper(mol).get_hcore(mol)
density = 2 * core @ core.T
j, k = scf.hf.get_jk(mol, density, hermi=1)
core_energy = np.sum((h + .5 * (j - .5 * k)) * density)
alone = np.diag(valence.T @ (h + j - .5 * k) @ valence)
eri = ao2mo.restore(1, ao2mo.kernel(mol, valence), 6)
coulomb, exchange = np.einsum("iijj->ij", eri), np.einsum("ijij->ij", eri)
energies = []
for d in itertools.combinations(range(10), 5):
    for spin in (0, 1):
        where, spins = np.array([i % 5 for i in d] + [5]), np.array([i // 5 for i in d] + [spin])
        pairs = coulomb[np.ix_(where, where)] - exchange[np.ix_(where, where)] * (spins[:, None] == spins)
        energies.append(core_energy + alone[where].sum() + .5 * pairs.sum())
check("chromium, two open shells", abs(np.mean(energies) - energy) < 1e-6,
      f"{energy:.7f} hartree, and {np.mean(energies):.7f} averaged over {len(energies)} arrangements")

# Silicon's open 3p shares its l with the full 2p. Published mean radii, averaged over j, are from Visscher and Dyall (1997)
r, orbitals, _, _ = solve(element("Si", 14, "1s2 2s2 2p6 3s2 3p2", "dyall-v3z"))
for name, published in {"1s": .111058, "2s": .561039, "2p": .534948, "3s": 2.198871, "3p": 2.788526}.items():
    ours = mean_radius(r, orbitals[name]["R"])
    check(f"silicon's {name}", abs(ours / published - 1) < .005, f"{ours:.4f} bohr, published {published:.4f}")

# Settings with one mistake each, and a word that the message has to have in it
holmium = load_atom("holmium")
for path, value, word in [
        (("physics", "configuration"), holmium["physics"]["configuration"].replace("4f11", "4f10"), "66 electrons"),
        (("physics", "configuration"), holmium["physics"]["configuration"].replace("4f11", "4f"), "should look like"),
        (("physics", "configuration"), holmium["physics"]["configuration"].replace("5s2", "8s2"), "7s"),
        (("physics", "open_shell_m"), {"4f": [3, 2, 1]}, "each of the 11"),
        (("physics", "open_shell_m"), {"4f": [3] * 11}, "twice at most"),
        (("placement", "featured"), "5f", "not in the configuration"),
        (("placement", "subshells", "4f", "radius"), "small", "should be a number"),
        (("camera", "lens"), None, "camera.lens is missing"),
        (("camera", "lense"), 85, "camera.lense isn't a setting"),
        (("lights", 0, "size"), [4], "2 values")]:
    atom = copy.deepcopy(holmium)
    table = atom
    for key in path[:-1]:
        table = table[key]
    if value is None:
        del table[path[-1]]
    else:
        table[path[-1]] = value
    wrong = different(atom, holmium) or impossible(atom)
    check(f"a mistake in {path[-1]}", any(word in w for w in wrong), "; ".join(wrong) or "nothing was said")
check("holmium's settings", not (different(holmium, holmium) or impossible(holmium)), "no complaints")

sys.exit(f"{len(failed)} failed: {', '.join(failed)}" if failed else None)
