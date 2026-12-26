"""All-electron, scalar-relativistic Hartree-Fock for one atom, with spherically averaged open shells.

The Hamiltonian is spin-free one-electron X2C with a Gaussian nucleus. Any number of shells can be open, and the result is
a true average of configuration: the energy averaged over every way of arranging the electrons in them. That scales an open
shell's coupling to itself by (N-1)/N x (4l+2)/(4l+1) for N electrons, and leaves its coupling to every other shell alone.
"""
import json
import sys

import basis_set_exchange as bse
import numpy as np
from pyscf import gto, scf
from pyscf.lib import diis
from pyscf.x2c import sfx2c1e
from scipy.linalg import eigh

from halfshell.settings import LETTERS, ang, data, parse, shells


def solve(atom, configuration=None, uncontract=False):
    """Returns the radial grid, the orbitals, the total energy, and what the comparison needs to go further.

    configuration stands in for the atom's own.
    """
    occ = {}                    # electrons in each shell of each l, lowest first
    for name, n in parse(configuration or atom["physics"]["configuration"]).items():
        occ.setdefault(ang(name), []).append(n)
    occ = dict(sorted(occ.items()))
    # Densities and Fock matrices come in lists: all the closed shells together, then each open shell
    opened = [(l, k) for l, ns in occ.items() for k, n in enumerate(ns) if n < 4 * l + 2]
    part = {l: np.array([1 + opened.index((l, k)) if (l, k) in opened else 0 for k in range(len(ns))]) for l, ns in occ.items()}
    coupling = np.ones((1 + len(opened), 1 + len(opened)))
    for a, (l, k) in enumerate(opened, 1):
        n = occ[l][k]
        coupling[a, a] = (n - 1) / n * (4 * l + 2) / (4 * l + 1)

    if gto.charge(atom["symbol"]) != atom["number"]:
        sys.exit(f"{atom['symbol']} is element {gto.charge(atom['symbol'])}, not {atom['number']}")
    try:
        basis = bse.get_basis(atom["physics"]["basis"], elements=[atom["number"]], fmt="nwchem", header=False)
    except KeyError:
        sys.exit(f"The Basis Set Exchange has no basis called {atom['physics']['basis']} for {atom['symbol']}")
    basis = [b for b in gto.basis.parse(basis) if b[0] in occ]        # functions with any other l do nothing in an atom
    if uncontract:
        basis = gto.uncontract(basis)
    mol = gto.M(atom=f"{atom['symbol']} 0 0 0", basis={atom["symbol"]: basis}, spin=atom["number"] % 2, verbose=0,
                nucmod="G", max_memory=6000)
    overlap = mol.intor("int1e_ovlp")
    hcore = sfx2c1e.SpinFreeX2CHelper(mol).get_hcore(mol)
    # keep the repulsion integrals if they fit in 4 GB, or work them out again at every step
    eri = mol.intor("int2e", aosym="s8") if mol.nao ** 4 < 4e9 else None

    # indices of the basis functions with each l and m
    ls = [mol.bas_angular(i) for i in range(mol.nbas)]
    ao_l = np.concatenate([[l] * (2 * l + 1) * mol.bas_nctr(i) for i, l in enumerate(ls)])
    ao_m = np.concatenate([np.tile(np.arange(2 * l + 1), mol.bas_nctr(i)) for i, l in enumerate(ls)])
    index = {l: [np.where((ao_l == l) & (ao_m == m))[0] for m in range(2 * l + 1)] for l in occ}

    def average(matrix, l):
        return sum(matrix[np.ix_(i, i)] for i in index[l]) / (2 * l + 1)

    def join(focks, l, c):
        """One matrix, between the orbitals c, for shells of the same l that feel different fields.

        They have to stay orthogonal, so they can't each have their own. Between two orbitals this holds the change in
        energy from mixing them, which is zero when the energy is lowest. Empty orbitals feel the last shell's field.
        """
        empty = c.shape[1] - len(occ[l])
        filled = np.r_[np.array(occ[l]) / (4 * l + 2), np.zeros(empty)][:, None]
        feels = np.r_[part[l], np.repeat(part[l][-1], empty)]
        between = np.array([c.T @ average(f, l) @ c for f in focks])[feels, np.arange(len(feels))]
        gap = filled - filled.T
        same = abs(gap) < 1e-9
        return np.where(same, (between + between.T) / 2, (filled * between - filled.T * between.T) / np.where(same, 1, gap))

    def diagonalise(focks, old=None):
        energies, coeff = {}, {}
        for l in occ:
            if old and len(set(part[l])) > 1:
                energies[l], mix = eigh(join(focks, l, old[l]))
                coeff[l] = old[l] @ mix
            else:
                energies[l], coeff[l] = eigh(average(focks[part[l][-1]], l), average(overlap, l))
        return energies, coeff

    def densities(coeff):
        out = np.zeros((1 + len(opened), *overlap.shape))
        for l, ns in occ.items():
            for a in set(part[l]):
                k = np.where(part[l] == a)[0]
                block = (coeff[l][:, k] * np.array(ns)[k] / (2 * l + 1)) @ coeff[l][:, k].T
                for i in index[l]:
                    out[a][np.ix_(i, i)] += block
        return out

    def repulsion(density):
        j, k = scf.hf.get_jk(mol, density, hermi=1) if eri is None else scf.hf.dot_eri_dm(eri, density, hermi=1)
        return j - .5 * k

    energies, coeff = diagonalise([hcore] * (1 + len(opened)))
    density = densities(coeff)
    mixer = diis.DIIS()
    mixer.space = 10
    last = 0
    for step in range(200):
        v = np.tensordot(coupling, repulsion(density), 1)
        focks = hcore + v
        total = np.sum((hcore + .5 * v) * density)
        error = sum(f @ d @ overlap - overlap @ d @ f for f, d in zip(focks, density))
        energies, coeff = diagonalise(mixer.update(focks, xerr=error), coeff)
        new = densities(coeff)
        density = .5 * density + .5 * new if step < 4 else new
        if abs(total - last) < 1e-9 and abs(error).max() < 1e-5:
            break
        last = total
    else:
        raise RuntimeError("the calculation didn't converge")

    # read each radial function off along +z, where only m = 0 is non-zero
    r = np.geomspace(1e-6, 40, 6000)
    ao = mol.eval_gto("GTOval_sph", np.c_[0 * r, 0 * r, r])
    orbitals = {}
    for l, ns in occ.items():
        on_axis = max(index[l], key=lambda i: abs(ao[:, i]).max())
        for k, n in enumerate(ns):
            radial = ao[:, on_axis] @ coeff[l][:, k] / np.sqrt((2 * l + 1) / 4 / np.pi)
            if radial[np.argmax(abs(r * radial))] < 0:
                radial = -radial
            orbitals[f"{k + l + 1}{LETTERS[l]}"] = dict(R=radial, occ=n, e=float(energies[l][k]))
    return r, orbitals, float(total), dict(mol=mol, coeff=coeff, index=index, ao=ao)


def mean_radius(r, radial):
    p = (r * radial) ** 2
    return float(np.trapezoid(p * r, r) / np.trapezoid(p, r))


def main(atom):
    r, orbitals, total, _ = solve(atom)
    electrons = float(sum(o["occ"] * np.trapezoid((r * o["R"]) ** 2, r) for o in orbitals.values()))
    print(f"total energy {total:.6f} hartree, density integrates to {electrons:.5f} electrons")
    data(atom, "").mkdir(parents=True, exist_ok=True)
    summary = {s: dict(electrons=orbitals[s]["occ"], energy=orbitals[s]["e"], mean_radius=mean_radius(r, orbitals[s]["R"]))
               for s in shells(atom)}
    for s, o in summary.items():
        print(f"{s}  {o['electrons']:2d} electrons  energy {o['energy']:12.4f} hartree  mean radius {o['mean_radius']:.5f} bohr")
    np.savez(data(atom, "orbitals.npz"), r=r, **{s: orbitals[s]["R"] for s in shells(atom)})
    with open(data(atom, "orbitals.json"), "w") as f:
        json.dump(dict(total_energy=total, electrons=electrons, subshells=summary), f, indent=1)
