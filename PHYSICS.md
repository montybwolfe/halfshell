# The physics

How the atoms in the [wallpapers](README.md) are calculated. Everything that was changed to make a better picture is in [DIFFERENCES.md](DIFFERENCES.md).

## Orbitals

Each orbital is the product of a radial function and a spherical harmonic:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/orbital-dark.svg">
    <img align="top" alt="\psi_{n \ell m} = R_{n \ell}(r) Y_\ell^m(\theta,\phi)" src="images/orbital-light.svg">
  </picture>
</p>

Here *r* is the distance from the nucleus, *θ* is the polar angle, and *φ* is the angle around the axis. The quantum numbers *n*, *ℓ*, and *m* identify the orbital.

The spherical harmonics are the same for every atom, but the radial functions aren't. For a heavy atom, they come from a relativistic Hartree-Fock calculation in [PySCF](https://doi.org/10.1063/5.0006074). The innermost electrons move at about half the speed of light, and relativistic effects contract the s and p orbitals and expand the d and f orbitals.

## Density

The balls in each subshell are sampled from the total probability density of its *N* electrons:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/density-dark.svg">
    <img align="top" alt="\rho(r,\theta) = \sum_{i=1}^{N} |\psi_i(r,\theta,\phi)|^2" src="images/density-light.svg">
  </picture>
</p>

The density doesn't depend on *φ*, so a shell can turn without changing shape.

## Motion

The motion follows the probability current. In an orbital with magnetic quantum number *m*, the probability flows around the axis with a velocity of:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/velocity-dark.svg">
    <img align="top" alt="v_\phi = \frac{m\hbar}{m_e r \sin\theta}" src="images/velocity-light.svg">
  </picture>
</p>

Here *m*<sub>e</sub> is the electron's mass, and *ħ* is the reduced Planck constant. The velocity is higher closer to the axis, so the inner part of a shell turns faster than the outer part.

In a full subshell, every electron is matched by one with the opposite *m*, and their probability currents cancel out. In holmium's 4f, seven of the eleven electrons fill one orbital each and also cancel out. The other four have *m*&nbsp;=&nbsp;3, 2, 1, and 0, and they give the pink its rotation.

## Accuracy

The mean radius of every subshell except 1s is within 0.4% of [published values](https://doi.org/10.1006/adnd.1997.0751). 1s comes out 3.6% too small in holmium because the method omits the small component of the relativistic wavefunction, and including it brings the difference below 0.1%. All the numbers are in [holmium's comparison](data/holmium/comparison.md).
