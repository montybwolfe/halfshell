"""All-electron, scalar-relativistic Hartree-Fock for one atom, with a spherically averaged open shell.

The Hamiltonian is spin-free one-electron X2C with a Gaussian nucleus. An open shell of N electrons is a true average
of configuration: its coupling to itself is scaled by (N-1)/N x (4l+2)/(4l+1).

It handles one open shell, and that shell has to be the only one of its l. Holmium's 4f fits. Uranium, with 4f, 5f and
6d all in play, will need more.
"""
import json

import basis_set_exchange as bse
import numpy as np
from pyscf import gto, scf
from pyscf.lib import diis
from pyscf.x2c import sfx2c1e
from scipy.linalg import eigh

from halfshell.settings import LETTERS, ang, data, shells


def occupations(atom):
    """Electrons in each shell of each l, lowest first, then the open shell's l and its self-coupling."""
    occ = {}
    for name, n in shells(atom).items():
        occ.setdefault(ang(name), []).append(n)
    occ = dict(sorted(occ.items()))
    if sum(map(sum, occ.values())) != atom["number"]:
        raise ValueError("the configuration doesn't add up to a neutral atom")
    open_l = [l for l, ns in occ.items() if any(n != 4 * l + 2 for n in ns)]
    if len(open_l) != 1 or len(occ[open_l[0]]) != 1:
        raise NotImplementedError("only one open shell, alone in its l, is supported")
    l = open_l[0]
    n = occ[l][0]
    return occ, l, (n - 1) / n * (4 * l + 2) / (4 * l + 1)


def solve(atom, uncontract=False):
    """Returns the radial grid, the orbitals, the total energy, and what the comparison needs to go further."""
    occ, open_l, coupling = occupations(atom)
    basis = gto.basis.parse(bse.get_basis(atom["physics"]["basis"], elements=[atom["number"]], fmt="nwchem", header=False))
    if uncontract:
        basis = gto.uncontract(basis)
    mol = gto.M(atom=f"{atom['symbol']} 0 0 0", basis={atom["symbol"]: basis}, spin=atom["number"] % 2, verbose=0,
                nucmod="G", max_memory=6000)
    overlap = mol.intor("int1e_ovlp")
    hcore = sfx2c1e.SpinFreeX2CHelper(mol).get_hcore(mol)
    eri = mol.intor("int2e", aosym="s8")

    # indices of the basis functions with each l and m
    ls = [mol.bas_angular(i) for i in range(mol.nbas)]
    ao_l = np.concatenate([[l] * (2 * l + 1) * mol.bas_nctr(i) for i, l in enumerate(ls)])
    ao_m = np.concatenate([np.tile(np.arange(2 * l + 1), mol.bas_nctr(i)) for i, l in enumerate(ls)])
    index = {l: [np.where((ao_l == l) & (ao_m == m))[0] for m in range(2 * l + 1)] for l in occ}

    def average(matrix, l):
        return sum(matrix[np.ix_(i, i)] for i in index[l]) / (2 * l + 1)

    def diagonalise(fock_closed, fock_open):
        pairs = {l: eigh(average(fock_open if l == open_l else fock_closed, l), average(overlap, l)) for l in occ}
        return {l: p[0] for l, p in pairs.items()}, {l: p[1] for l, p in pairs.items()}

    def densities(coeff):
        closed, opened = np.zeros_like(overlap), np.zeros_like(overlap)
        for l, ns in occ.items():
            c = coeff[l][:, :len(ns)]
            block = (c * np.array(ns) / (2 * l + 1)) @ c.T
            for i in index[l]:
                (opened if l == open_l else closed)[np.ix_(i, i)] += block
        return closed, opened

    def repulsion(density):
        j, k = scf.hf.dot_eri_dm(eri, density, hermi=1)
        return j - .5 * k

    energies, coeff = diagonalise(hcore, hcore)
    closed, opened = densities(coeff)
    mixer = diis.DIIS()
    mixer.space = 10
    last = 0
    for step in range(200):
        v_closed, v_open = repulsion(closed), repulsion(opened)
        f_closed = hcore + v_closed + v_open
        f_open = hcore + v_closed + coupling * v_open
        total = (np.sum(hcore * (closed + opened)) + .5 * np.sum(v_closed * closed) + np.sum(v_closed * opened)
                 + .5 * coupling * np.sum(v_open * opened))
        error = np.concatenate([(f @ d @ overlap - overlap @ d @ f).ravel() for f, d in ((f_closed, closed), (f_open, opened))])
        energies, coeff = diagonalise(*mixer.update(np.array([f_closed, f_open]), xerr=error))
        new = densities(coeff)
        if step < 4:
            closed, opened = .5 * closed + .5 * new[0], .5 * opened + .5 * new[1]
        else:
            closed, opened = new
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
    summary = {s: dict(electrons=orbitals[s]["occ"], energy=orbitals[s]["e"], mean_radius=mean_radius(r, orbitals[s]["R"]))
               for s in shells(atom)}
    for s, o in summary.items():
        print(f"{s}  {o['electrons']:2d} electrons  energy {o['energy']:12.4f} hartree  mean radius {o['mean_radius']:.5f} bohr")
    np.savez(data(atom, "orbitals.npz"), r=r, **{s: orbitals[s]["R"] for s in shells(atom)})
    with open(data(atom, "orbitals.json"), "w") as f:
        json.dump(dict(total_energy=total, electrons=electrons, subshells=summary), f, indent=1)
