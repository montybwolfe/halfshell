![A holmium atom built from thousands of small glossy balls, blue on the outside, with a wedge cut out to show electric pink balls inside and a point of white light at the centre](images/holmium.png)

# halfshell

Wallpapers of real atoms, built from quantum chemistry.

Every frame begins as relativistic quantum chemistry, worked out in Python, and ends as a picture rendered in Blender. Nothing is drawn by hand or made with an image generator. Holmium comes first, and uranium is next. What you see above is one moment from a 20-second loop that isn't finished yet.

All of this was inspired by a minutephysics video, [A Better Way To Picture Atoms](https://www.youtube.com/watch?v=W2Xb2GFK2yc). If you've ever wondered what an atom looks like, it's a lovely place to start.

## What you're looking at

You're looking into a single atom of holmium, element 67. A wedge has been cut away, so you can see right down to the white light that marks the nucleus.

Most of us grew up with a picture of electrons circling the nucleus like tiny planets. Real electrons are stranger than that, and they don't follow paths at all. Rather, there are places where they're more likely to be found and places where they're less likely. In other words, there's a probability of finding an electron at every spot in the atom, and that probability is what the balls show. Where it's high, the balls are densely packed, and where it's low, they thin out into the dark. Each ball is a sample of that probability rather than an electron, which is how an atom with only 67 electrons comes to be made of about 22,000 balls.

The pink is the 4f shell, buried inside the atom with the blue of the other shells beneath and around it.

When the animation is finished, the balls will circle the atom's axis. What you'll be watching is the probability itself flowing round it, like water in a whirlpool that keeps its shape, rather than electrons racing along an orbit. Which way a ball goes depends on the sign of a quantum number called *m*, and those with *m* = 0 will stay still while the others drift past. The flow is quicker the closer it is to the axis, and at any given distance, a larger *m* in either direction is quicker too. In a real atom it's far quicker in some places than in others, so here the differences have been softened to keep the motion calm.

In a full shell, as much of the flow goes one way as the other, so the swirl cancels out. The 4f shell isn't full, though, and the swirl it has left over is the slow turning you'll see in the pink.

All of that is the orbital part of the flow. Electrons also have spin, which makes each one a tiny magnet even without that flow, and in quantum mechanics it adds a second flow of probability to the first. Showing both would bury the pattern that *m* makes, so spin is left out of the movement, though it still decides how the 4f shell fills.

The shapes and directions are real, but some things, like the colours and the size of the nucleus, were chosen to make a better picture. They're all [listed below](#where-the-picture-departs-from-the-numbers).

## Why holmium?

I started with holmium because it's my favourite element. It was funny to me that they put it in Factorio, and the [Fulgora](https://wiki.factorio.com/Fulgora) tech paths are very fun. So I basically got the idea to make this randomly while on Fulgora. Holmium also makes big magnets. Close to absolute zero, it can be magnetised more strongly than any other element [1], and the reason is buried deep inside each atom, in the pink 4f shell.

It's a strange place for those electrons to be. The 4f orbitals only start to fill after 5s, 5p, and 6s, so you might expect to find 4f electrons on the outside. In atoms up to barium, that's where the empty 4f orbitals are, about 17 bohr from the nucleus on average [2]. (A bohr is roughly the radius of a hydrogen atom.) An electron in a 4f orbital has so much angular momentum that it's kept well away from the nucleus, and the electrons further in shield it from most of the nucleus's pull. Electrons in 5s, 5p, and 6s have less angular momentum, so they reach further in, feel more of the pull, and fill first.

But each element adds one more proton, and just after barium the pull is strong enough to draw the 4f orbitals in past much of that shielding. The closer they get, the stronger the pull becomes, so they drop a long way at once, to about 1 bohr [2]. By holmium they're at 0.81 bohr, beneath the fifth and sixth shells, and that's why the pink in the picture is wrapped in blue.

Being so deep protects the magnetism of their spins. Two electrons in the same orbital always have opposite spins, so that magnetism cancels out, and when atoms bond, their outer electrons usually pair up in just this way. The atom in the picture is on its own, with all eleven of its 4f electrons. In solid holmium, one of the eleven joins in the bonding, but once it has gone, the other ten are held more tightly and are too deep to follow. Ten electrons in seven orbitals make three pairs, which leaves four unpaired.

If spin were everything, the record would go to gadolinium, which has seven unpaired 4f electrons. But electrons carry charge, so the flow of probability around the nucleus is also a tiny electric current, and that makes magnetism as well. In many magnetic materials, iron among them, the neighbouring atoms disturb that flow so much that it hardly counts. In holmium, the 5s and 5p electrons shelter the 4f shell from the atoms next door [3], so its flow survives.

In gadolinium the flow cancels out, because there's exactly one electron in each 4f orbital and as much goes one way as the other. In the solid metals, each element after it has one more 4f electron, and these extra electrons begin with the orbitals that flow the same way round, strongest first. The first one's flow adds 3 units of magnetism, the next adds 2, the next adds 1, and the one after that adds nothing. Meanwhile, each of them has to pair up with an electron that's already there, and that takes 1 unit away. Gadolinium starts with 7, so terbium has 9, dysprosium 10, holmium 10, and erbium 9.

That makes dysprosium and holmium a tie, and the measurements agree, with 10.33 units for each dysprosium atom and 10.34 for each holmium atom [3]. (The extra third comes mostly from the electrons shared through the metal.) The record is for the most magnetism in a given space, though, and holmium's atoms are slightly smaller. Just over 1% more of them fit into the same volume, and that's enough to win.

Holmium does have to be cold for this. Its atoms have only a weak hold on one another, so it takes far less heat than in iron to knock their magnetism out of line. Kept cold enough, it can concentrate the magnetic field inside powerful magnets [1], and even one atom of it can work as a magnet. In 2017, researchers flipped the magnetism of single holmium atoms with pulses of current and read it back afterwards, so each atom stored one bit of data, and it held that bit for hours [4].

## Run it yourself

You can make all of this on your own computer, or hand the repo to an AI such as Claude and let it do the work.

You'll need:

- Python 3.12 or 3.13
- Blender 5.3.0, either [the app](https://www.blender.org/download/) or, on Python 3.13, `pip install bpy==5.3.0`
- [ffmpeg](https://ffmpeg.org/download.html), for making videos

The scripts are written for Windows, macOS, and Linux. So far, everything has been tested on Linux, but only the rendering on a Mac and nothing yet on Windows.

```bash
git clone https://github.com/montybwolfe/halfshell
cd halfshell
pip install -r requirements.txt
```

To make one picture:

```bash
python halfshell.py frame holmium
```

To make the whole loop, as a video:

```bash
python halfshell.py loop holmium
```

The results go in `out/holmium/`. You can stop a loop whenever you like, and the same command will pick up where it left off. Blender uses your graphics card if it can. Without one it falls back to the processor, which is much slower.

Both commands use the preview preset unless you ask for another, as in `--preset high`:

| Preset | Size | Frames per second | Rendered at | Samples | Light passes into the balls |
|---|---|---|---|---|---|
| `preview` | 1280 × 720 | 30 | final size | 24 | no |
| `low` | 1920 × 1080 | 30 | double, then shrunk | 48 | no |
| `medium` | 2560 × 1440 | 60 | double, then shrunk | 64 | yes |
| `high` | 3840 × 2160 | 60 | double, then shrunk | 80 | yes |

The preview is there for checking shape and motion. The picture at the top of this page was made with the settings in `high`.

Everything that makes the picture holmium is in [`atoms/holmium.toml`](atoms/holmium.toml), from its electrons to its colours, lights, and camera. The balls are scattered at random, but always from the same seed. Change `seed` in that file, run `python halfshell.py place holmium`, and you'll have a holmium of your own. For the other commands, run `python halfshell.py --help`.

## The physics

Each orbital is made of two parts multiplied together. The radial part comes out of the calculation and says how the electron is spread outwards from the nucleus. The other part, a spherical harmonic, gives the orbital its shape. For 4f:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/orbital-dark.svg">
    <img align="top" alt="\psi_{4f,m} = R_{4f}(r) Y_3^m(\theta,\phi)" src="images/orbital-light.svg">
  </picture>
</p>

Here *r* is the distance from the nucleus, *θ* is the angle from the atom's axis, *φ* is the angle around it, and *m* runs from −3 to 3.

Add up the densities of all eleven 4f electrons, and you have the pattern that the pink balls are scattered from:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/density-dark.svg">
    <img align="top" alt="\rho_{4f}(r,\theta) = |R_{4f}(r)|^2 \sum_{i=1}^{11} |Y_3^{m_i}(\theta,\phi)|^2" src="images/density-light.svg">
  </picture>
</p>

Each of the eleven has its own quantum number, *m<sub>i</sub>*. These are the complex orbitals, whose densities are the same all the way around the axis, so *φ* drops out.

The motion comes from the probability current, which describes how the probability flows around the axis. Divide the probability current by the density, and for quantum number *m* the flow has a velocity of:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/velocity-dark.svg">
    <img align="top" alt="v_\phi = \frac{m\hbar}{m_e r \sin\theta}" src="images/velocity-light.svg">
  </picture>
</p>

Here *ħ* is the reduced Planck constant, *m*<sub>e</sub> is the electron's mass, and *r*&nbsp;sin&nbsp;*θ* is the distance from the axis. This is the velocity of the flow at each point, rather than a speed you would measure for an electron. Divide it by the distance from the axis and you have the rate at which a ball should turn. It goes as *m*/(*r*&nbsp;sin&nbsp;*θ*)², before the range is squeezed for the picture.

### Method

The orbitals come from an all-electron, scalar-relativistic Hartree-Fock calculation in PySCF [5]. It uses the spin-free one-electron X2C Hamiltonian (sf-X2C-1e) [6] and a Gaussian model of the nucleus, and it treats the open 4f shell as an average of configuration.

Relativity can't be ignored in an atom this heavy, where the innermost electrons move at about half the speed of light. It draws the s and p shells inwards. There they screen the nucleus better, and the 4f shell loosens and spreads out a little.

The basis set is x2c-TZVPall [7], from the Basis Set Exchange [8]. The total energy comes to −12611.178838 hartree, and the density adds up to 67.0001 electrons.

### Electron configuration

Holmium is [Xe] 4f¹¹ 6s², with a ground state of ⁴I₁₅/₂, and the picture shows the state with *M<sub>J</sub>*&nbsp;=&nbsp;+15/2. Seven of the 4f electrons have spin up. There is one for each *m* from −3 to 3, so their orbital flow cancels. The other four have spin down, with *m*&nbsp;=&nbsp;3, 2, 1, and 0, and nothing cancels them. They add up to *L*&nbsp;=&nbsp;6 and give the pink balls their swirl.

### Check against published values

The simplest test is how far out each subshell sits, on average. This table sets halfshell's answers beside the numerical Dirac-Fock values of Visscher and Dyall [9], who also used a Gaussian nucleus. Radii are in bohr (1 bohr is about 0.0529 nm), and the published ones are averaged over the two spin-orbit partners.

| Subshell | halfshell | Published | Difference |
|---|---|---|---|
| 1s | 0.01999 | 0.02074 | −3.59% |
| 2s | 0.08729 | 0.08746 | −0.20% |
| 2p | 0.07762 | 0.07774 | −0.15% |
| 3s | 0.22873 | 0.22870 | +0.01% |
| 3p | 0.22775 | 0.22765 | +0.04% |
| 3d | 0.20765 | 0.20771 | −0.03% |
| 4s | 0.51952 | 0.51936 | +0.03% |
| 4p | 0.54975 | 0.54969 | +0.01% |
| 4d | 0.59905 | 0.59902 | 0.00% |
| **4f** | **0.81070** | **0.81350** | **−0.34%** |
| 5s | 1.30354 | 1.30277 | +0.06% |
| 5p | 1.54034 | 1.53845 | +0.12% |
| 6s | 4.38194 | 4.37632 | +0.13% |

All but one agree to within 0.4%. The exception is 1s, and the reason is known: X2C leaves out the small component of the wavefunction, which matters most for the innermost orbital. Put it back, and the difference in 1s falls to +0.07%. The corrected radii are in [`comparison.md`](data/holmium/comparison.md), along with the energies.

### Where the picture departs from the numbers

This is a wallpaper before it's a diagram, and in a few places the numbers had to give way.

- The colours and the lights were chosen by eye, and one of the lights shines only on the pink balls.
- Distances are stretched, or the inner shells would be too small to make out. The drawn radius is 1.18&nbsp;*r*<sup>0.7</sup>, with *r* in bohr, while angles are left true.
- The number of balls in each subshell was chosen by eye. The eleven 4f electrons get 10,057 balls and the other 56 share 12,005. The 4s, 4p, and 4d subshells are thinned a lot to let the pink show through, and 1s has a single ball, lost in the light.
- The outer edges are trimmed. The 4f balls fade out around 1.15 bohr, which takes in 82% of the 4f density. 5s and 5p fade out around 1.8 bohr (87% and 72%), and 6s around 2.3 bohr, where only about 6% of it is kept. The inner edge of 4f is trimmed as well.
- Balls can't overlap, and easing them apart shifts them a little. Half of the 4f balls lie within 0.94 drawn units of the nucleus, where the calculation gives 0.92. For 5p it's 1.44 rather than 1.55.
- The 4f swirl is stronger than it should be. 65% of the pink balls have a positive *m*, and the true share is 55%. There are also too many at *m*&nbsp;=&nbsp;±3 (35%) and too few at *m*&nbsp;=&nbsp;±2 (17%), when each should have 27%.
- The speeds of the flow are squeezed into one, two, or three whole turns per loop, and neighbouring balls turn together in zones so that they never collide.
- The nucleus is only a light with a glow, many times larger than it would be to scale.
- The cut isn't physical. Balls shrink away as they reach one face of it and grow back at the other.

### Versions

The still was rendered with Blender 5.3.0. The calculations use PySCF 2.15.0, Basis Set Exchange 0.12, NumPy 2.5.5, and SciPy 1.18.1.

<details>
<summary>References</summary>

1. J. Kelly et al., "Compact rare-earth superconducting cyclotron", arXiv:1906.07642 (2019). [arxiv.org/abs/1906.07642](https://arxiv.org/abs/1906.07642)
2. T. B. Lucatorto et al., "4d-photoabsorption of Ba, Ba⁺, and Ba⁺⁺: a view of shell collapse vs. contraction", *AIP Conf. Proc.* **94**, 584–601 (1982). [osti.gov/biblio/5732383](https://www.osti.gov/biblio/5732383)
3. J. Jensen and A. R. Mackintosh, *Rare Earth Magnetism: Structures and Excitations* (Clarendon Press, Oxford, 1991), section 1.2 and Table 1.6. [Chapter 1](https://www.fys.ku.dk/~jjensen/Book/echap1.pdf)
4. F. D. Natterer et al., "Reading and writing single-atom magnets", *Nature* **543**, 226–228 (2017). [doi:10.1038/nature21371](https://doi.org/10.1038/nature21371)
5. Q. Sun et al., "Recent developments in the PySCF program package", *J. Chem. Phys.* **153**, 024109 (2020). [doi:10.1063/5.0006074](https://doi.org/10.1063/5.0006074)
6. L. Cheng and J. Gauss, "Analytic energy gradients for the spin-free exact two-component theory using an exact block diagonalization for the one-electron Dirac Hamiltonian", *J. Chem. Phys.* **135**, 084114 (2011). [doi:10.1063/1.3624397](https://doi.org/10.1063/1.3624397)
7. P. Pollak and F. Weigend, "Segmented contracted error-consistent basis sets of double- and triple-ζ valence quality for one- and two-component relativistic all-electron calculations", *J. Chem. Theory Comput.* **13**, 3696–3705 (2017). [doi:10.1021/acs.jctc.7b00593](https://doi.org/10.1021/acs.jctc.7b00593)
8. B. P. Pritchard et al., "New Basis Set Exchange: An open, up-to-date resource for the molecular sciences community", *J. Chem. Inf. Model.* **59**, 4814–4820 (2019). [doi:10.1021/acs.jcim.9b00725](https://doi.org/10.1021/acs.jcim.9b00725)
9. L. Visscher and K. G. Dyall, "Dirac-Fock atomic electronic structure calculations using different nuclear charge distributions", *At. Data Nucl. Data Tables* **67**, 207–224 (1997). [doi:10.1006/adnd.1997.0751](https://doi.org/10.1006/adnd.1997.0751)

</details>

## Why "halfshell"?

An oyster on the half shell has been opened up to show what's inside, and so has this atom.

The name suits holmium's chemistry too. Seven of its 4f electrons have spin up, and seven is exactly half of a full 4f shell. The other four set the pink turning.

## Credits and licence

The code and pictures are free to use under the [MIT licence](LICENSE), and [CREDITS.md](CREDITS.md) lists what came from elsewhere.
