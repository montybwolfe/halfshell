"""Compare the orbitals with published numerical Dirac-Fock values.

data/ATOM/published.json holds the published mean radii (bohr) and orbital energies (hartree). Each is the average of
the j = l - 1/2 and j = l + 1/2 values, weighted by how many electrons each holds. If the published atom has another
configuration, the file says so, and the orbitals are worked out again with that one.
"""
import json

import numpy as np
from pyscf.data import nist
from pyscf.x2c import sfx2c1e, x2c

from halfshell.physics.orbitals import mean_radius, solve
from halfshell.settings import ang, data, parse, shells


def with_small_component(atom, configuration):
    """Mean radii with the small component put back, worked out in the uncontracted basis. X2C leaves it out."""
    r, _, _, extra = solve(atom, configuration, uncontract=True)
    mol, ao = extra["mol"], extra["ao"]
    c = nist.LIGHT_SPEED
    x = sfx2c1e.SpinFreeX2CHelper(mol).get_xmat(mol)
    s, t = mol.intor("int1e_ovlp"), mol.intor("int1e_kin")
    renorm = x2c._get_r(s, s + x.T @ t @ x * (.5 / c ** 2))
    radii = {}
    for name in parse(configuration):
        l = ang(name)
        on_axis = max(extra["index"][l], key=lambda i: abs(ao[:, i]).max())
        vector = np.zeros(mol.nao)
        vector[on_axis] = extra["coeff"][l][:, int(name[0]) - l - 1]
        large = renorm @ vector
        norm = np.sqrt((2 * l + 1) / 4 / np.pi)
        p, q = r * (ao @ large) / norm, ao @ (x @ large) / norm
        density = p ** 2 + (np.gradient(q, r) ** 2 + l * (l + 1) * q ** 2 / r ** 2) * r * r / (4 * c * c)
        radii[name] = np.trapezoid(density * r, r) / np.trapezoid(density, r)
    return radii


def main(atom):
    with open(data(atom, "published.json")) as f:
        published = json.load(f)
    with open(data(atom, "orbitals.json")) as f:
        ours = json.load(f)
    configuration = published.get("configuration", atom["physics"]["configuration"])
    lines = []
    if parse(configuration) != shells(atom):
        r, orbitals, _, _ = solve(atom, configuration)
        ours["subshells"] = {s: dict(energy=orbitals[s]["e"], mean_radius=mean_radius(r, orbitals[s]["R"])) for s in parse(configuration)}
        ours["electrons"] = sum(o["occ"] * np.trapezoid((r * o["R"]) ** 2, r) for o in orbitals.values())
        lines = [f"The published values are for {configuration}, so this table is too. The picture uses "
                 f"{atom['physics']['configuration']}.", ""]
    restored = with_small_component(atom, configuration)
    lines += ["| Subshell | Mean radius, bohr | Published | Difference | With small component | Difference | Energy, hartree | Published |",
             "|---|---|---|---|---|---|---|---|"]
    for name, o in ours["subshells"].items():
        ref = published["mean_radius"][name]
        lines.append(f"| {name} | {o['mean_radius']:.5f} | {ref:.5f} | {100 * (o['mean_radius'] / ref - 1):+.2f}% "
                     f"| {restored[name]:.5f} | {100 * (restored[name] / ref - 1):+.2f}% "
                     f"| {o['energy']:.4f} | {published['energy'][name]:.4f} |")
    lines += ["", f"The density integrates to {ours['electrons']:.5f} electrons (should be {atom['number']}).", "",
              f"Published values: {published['source']}", ""]
    data(atom, "comparison.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
