# The physics

How the [wallpapers](README.md) are calculated, and everything that was changed to make a better picture.

For holmium, the orbitals come from a relativistic Hartree-Fock calculation in [PySCF](https://doi.org/10.1063/5.0006074). The innermost electrons of a heavy atom move at about half the speed of light, and relativistic effects contract its s and p orbitals and expand its d and f orbitals.

The balls move with the probability current. For an electron with magnetic quantum number *m*, its velocity around the axis is:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/velocity-dark.svg">
    <img align="top" alt="v_\phi = \frac{m\hbar}{m_e r \sin\theta}" src="images/velocity-light.svg">
  </picture>
</p>

Here *r* is the distance from the nucleus, *θ* is the polar angle, *m*<sub>e</sub> is the electron's mass, and *ħ* is the reduced Planck constant. The velocity is higher closer to the axis, so the inner part of a shell turns faster than the outer part. It describes the flow of probability rather than the speed of an electron.

## Holmium

Each 4f orbital is the product of a radial function and a spherical harmonic:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/holmium-orbital-dark.svg">
    <img align="top" alt="\psi_{4f,m} = R_{4f}(r) Y_3^m(\theta,\phi)" src="images/holmium-orbital-light.svg">
  </picture>
</p>

Here *φ* is the angle around the axis. *m* runs from −3 to 3, which gives seven orbitals. By Hund's rules, seven of the eleven electrons fill one each, with no net probability current, and the other four go into *m*&nbsp;=&nbsp;3, 2, 1, and 0. Those four give the pink shell its rotation. The balls are sampled from the total 4f density:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/holmium-density-dark.svg">
    <img align="top" alt="\rho_{4f}(r,\theta) = |R_{4f}(r)|^2 \sum_{i=1}^{11} |Y_3^{m_i}(\theta,\phi)|^2" src="images/holmium-density-light.svg">
  </picture>
</p>

The density doesn't depend on *φ*, so the shell can turn without changing shape.

4f has no radial nodes, so the inner electrons screen it almost completely until it collapses. 5s, 5p, and 6s have radial nodes, with inner lobes that penetrate close to the nucleus, and they contract gradually as the nuclear charge increases.

In solid holmium, one of the eleven 4f electrons takes part in the bonding. The other ten contribute about ten Bohr magnetons per atom, six from orbital angular momentum and four from spin.

The mean radius of every subshell except 1s is within 0.4% of [published values](https://doi.org/10.1006/adnd.1997.0751). 1s comes out 3.6% too small because the method omits the small component of the relativistic wavefunction, and including it brings the difference below 0.1%. All the numbers are in [`comparison.md`](data/holmium/comparison.md).

### Differences from a real holmium atom

- A single atom isn't silver or shiny. The silver is the [measured colour](https://doi.org/10.1103/PhysRevLett.34.1324) of polished holmium metal, with a softer shine and without the yellowish tarnish it develops in air. The pink and the lighting were chosen by eye.
- Real shells overlap. Here there's a thin gap on either side of the pink, and the 21 or so electrons from other shells that share its space aren't drawn there.
- Distances are stretched to make the inner shells visible, and the outside is trimmed. Only about 4% of the outermost subshell, 6s, is shown.
- About 29,000 balls represent 67 electrons, and the number in each shell was chosen by eye. The pink has about 60% of them for 11 electrons, including some added only to fill gaps. The core looks about as dense as the pink, but its electron density is really over 100 times higher. The arrangement repeats around the axis to make the loop seamless.
- The flow is much more uniform than in a real atom, to keep the motion calm, and it leaves out the contribution from spin.
- The silver shells are full, so they shouldn't turn at all. They drift slowly because they looked static beside the pink.
- The nucleus is far too big.

