![A holmium atom built from thousands of small glossy balls, blue on the outside, with a wedge cut out to show electric pink balls inside and a point of white light at the centre](images/holmium.png)

# halfshell

Wallpapers of real atoms, built from quantum chemistry.

Every frame begins as relativistic quantum chemistry, worked out in Python, and ends as a picture rendered in Blender. Nothing is drawn by hand or made with an image generator. Holmium comes first, and uranium is next. What you see above is one moment from a 20-second loop that isn't finished yet.

All of this was inspired by a minutephysics video, [A Better Way To Picture Atoms](https://www.youtube.com/watch?v=W2Xb2GFK2yc). If you've ever wondered what an atom looks like, it's a lovely place to start.

## What you're looking at

You're looking into a single atom of holmium, element 67. A wedge has been cut away, and you can see right down to the white light that marks the nucleus.

Most of us grew up with a picture of electrons circling the nucleus like tiny planets. Real electrons are stranger than that. They have no paths to follow, only places where they're more or less likely to be found, and the balls show those places. Where an electron is likely to be, they crowd together. Where it isn't, they thin out into the dark. Each ball is a sample of that likelihood rather than an electron. That's how an atom with only 67 electrons comes to be made of about 22,000 balls.

The pink is the 4f shell, the one that makes holmium magnetic. It's buried inside the atom, with the blue of the other shells beneath and around it.

When the animation is finished, the balls will circle the atom's axis. Which way each one goes depends on the sign of a quantum number called *m*, and those with *m* = 0 will stay still while the others drift past. The closer a ball is to the axis, the quicker it goes round. At any given distance, a larger *m* in either direction is quicker too. In a real atom the speeds vary enormously. Here they've been drawn closer together to keep the motion calm.

A full shell has as many electrons going one way as the other, so its swirl cancels out. The 4f shell isn't full. Some of its swirl is left over, and that's the slow turning you'll see in the pink.

All of that motion is orbital. Electrons also have spin, and it makes a current of its own. Showing both would bury the pattern that *m* makes, so spin is left out of the movement. It still decides how the 4f shell fills.

The rest is there to be beautiful: the colours and the light, the cut, the number of balls in each shell, and a nucleus that glows far bigger than it should. Distances are stretched as well, or the inner shells would be too small to make out. The shapes and the directions come from the atom, and the proportions are for the eye.

## Run it yourself

You can make all of this on your own computer, or hand the repo to an AI such as Claude and let it do the work.

You'll need:

- Python 3.12 or 3.13
- Blender 5.3.0, either [the app](https://www.blender.org/download/) or, on Python 3.13, `pip install bpy==5.3.0`
- [ffmpeg](https://ffmpeg.org/download.html), for making videos

The scripts are written for Windows, macOS, and Linux, but so far they've only been tested on Linux.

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

```math
\psi_{4f,m} = R_{4f}(r)\,Y_3^m(\theta,\phi)
```

Here $r$ is the distance from the nucleus, $\theta$ is the angle from the atom's axis, $\phi$ is the angle around it, and $m$ runs from −3 to 3.

Add up the densities of all eleven 4f electrons, and you have the pattern that the pink balls are scattered from:

```math
\rho_{4f}(r,\theta) = |R_{4f}(r)|^2 \sum_{i=1}^{11} \left|Y_3^{m_i}(\theta,\phi)\right|^2
```

Each of the eleven has its own quantum number, $m_i$. These are the complex orbitals, whose densities are the same all the way around the axis, so $\phi$ drops out.

An electron with quantum number $m$ circulates around the axis at a speed of:

```math
v_\phi = \frac{m\hbar}{m_e\, r\sin\theta}
```

Here $\hbar$ is the reduced Planck constant, $m_e$ is the electron's mass, and $r\sin\theta$ is the distance from the axis. Divide the speed by that distance and you have the rate at which a ball should turn. It goes as $m/(r\sin\theta)^2$, before the range is squeezed for the picture.

### Method

The orbitals come from an all-electron, scalar-relativistic Hartree-Fock calculation in PySCF [1]. It uses the spin-free one-electron X2C Hamiltonian (sf-X2C-1e) [2] and a Gaussian model of the nucleus, and it treats the open 4f shell as an average of configuration.

Relativity can't be ignored in an atom this heavy, where the innermost electrons move at about half the speed of light. It draws the s and p shells inwards. There they screen the nucleus better, and the 4f shell loosens and spreads out a little.

The basis set is x2c-TZVPall [3], from the Basis Set Exchange [4]. The total energy comes to −12611.178838 hartree, and the density adds up to 67.0001 electrons.

### Electron configuration

Holmium is [Xe] 4f¹¹ 6s², with a ground state of ⁴I₁₅/₂, and the picture shows the state with $M_J = +15/2$. Seven of the 4f electrons have spin up. There is one for each $m$ from −3 to 3, so their orbital motion cancels. The other four have spin down, with $m$ = 3, 2, 1, and 0, and nothing cancels them. They add up to $L = 6$ and give the pink balls their swirl.

### Check against published values

The simplest test is how far out each subshell sits, on average. This table sets halfshell's answers beside the numerical Dirac-Fock values of Visscher and Dyall [5], who also used a Gaussian nucleus. Radii are in bohr (1 bohr is about 0.0529 nm), and the published ones are averaged over the two spin-orbit partners.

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

- Distances are stretched. The drawn radius is $1.18 r^{0.7}$, with $r$ in bohr, while angles are left true.
- The number of balls in each subshell was chosen by eye. The eleven 4f electrons get 10,057 balls and the other 56 share 12,005. The 4s, 4p, and 4d subshells are thinned a lot to let the pink show through, and 1s has a single ball, lost in the light.
- The outer edges are trimmed. The 4f balls fade out around 1.15 bohr, which takes in 82% of the 4f density. 5s and 5p fade out around 1.8 bohr (87% and 72%), and 6s around 2.3 bohr, where only about 6% of it is kept. The inner edge of 4f is trimmed as well.
- Balls can't overlap, and easing them apart shifts them a little. Half of the 4f balls lie within 0.94 drawn units of the nucleus, where the calculation gives 0.92. For 5p it's 1.44 rather than 1.54.
- The 4f swirl is stronger than it should be. 65% of the pink balls have a positive $m$, and the true share is 55%.
- Speeds are squeezed into one, two, or three whole turns per loop, and neighbouring balls turn together in zones so that they never collide.
- The nucleus is only a light with a glow, many times larger than it would be to scale.
- The cut isn't physical. Balls shrink away as they reach one face of it and grow back at the other.

### Versions

The still was rendered with Blender 5.3.0. The calculations use PySCF 2.15.0, Basis Set Exchange 0.12, NumPy 2.5.5, and SciPy 1.18.1.

<details>
<summary>References</summary>

1. Q. Sun et al., "Recent developments in the PySCF program package", *J. Chem. Phys.* **153**, 024109 (2020). [doi:10.1063/5.0006074](https://doi.org/10.1063/5.0006074)
2. L. Cheng and J. Gauss, "Analytic energy gradients for the spin-free exact two-component theory using an exact block diagonalization for the one-electron Dirac Hamiltonian", *J. Chem. Phys.* **135**, 084114 (2011). [doi:10.1063/1.3624397](https://doi.org/10.1063/1.3624397)
3. P. Pollak and F. Weigend, "Segmented contracted error-consistent basis sets of double- and triple-ζ valence quality for one- and two-component relativistic all-electron calculations", *J. Chem. Theory Comput.* **13**, 3696–3705 (2017). [doi:10.1021/acs.jctc.7b00593](https://doi.org/10.1021/acs.jctc.7b00593)
4. B. P. Pritchard et al., "New Basis Set Exchange: An open, up-to-date resource for the molecular sciences community", *J. Chem. Inf. Model.* **59**, 4814–4820 (2019). [doi:10.1021/acs.jcim.9b00725](https://doi.org/10.1021/acs.jcim.9b00725)
5. L. Visscher and K. G. Dyall, "Dirac-Fock atomic electronic structure calculations using different nuclear charge distributions", *At. Data Nucl. Data Tables* **67**, 207–224 (1997). [doi:10.1006/adnd.1997.0751](https://doi.org/10.1006/adnd.1997.0751)

</details>

## Why "halfshell"?

An oyster on the half shell has been opened up to show what's inside, and so has this atom.

The name suits holmium's chemistry too. Seven of its 4f electrons have spin up, and seven is exactly half of a full 4f shell. The other four set the pink turning.

## Credits and licence

The code and pictures are free to use under the [MIT licence](LICENSE), and [CREDITS.md](CREDITS.md) lists what came from elsewhere.
