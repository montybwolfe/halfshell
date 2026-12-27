<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/halfshell-dark.svg">
    <img alt="halfshell" src="images/halfshell-light.svg">
  </picture>
</h1>

<p align="center">Wallpapers of real atoms, built from quantum chemistry.</p>

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="images/holmium_clear.png">
    <source type="image/avif" media="(prefers-reduced-transparency: no-preference), (prefers-reduced-transparency: reduce), (min--moz-device-pixel-ratio: 0)" srcset="images/holmium.avif">
    <img width="560" alt="A holmium atom built from thousands of small balls, turning slowly. It's silver on the outside, with a wedge cut out to show a thick shell of electric pink balls, a small silver core, and a point of white light at the centre" src="images/holmium_clear.png">
  </picture>
  <br>
  <a href="#user-content-why-holmium">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="images/holmium-element-dark.svg">
      <img alt="Symbol Ho, atomic number 67, atomic weight 164.93, electron configuration [Xe] 4f¹¹ 6s², with the 4f electrons in pink" src="images/holmium-element-light.svg">
    </picture>
  </a>
  <br>
  <a href="#user-content-why-holmium"><b>Holmium</b></a>
</p>

The wallpaper is a 20-second loop at 4K and 60 frames per second. The atom is calculated in Python and ray traced in Blender – nothing is drawn by hand or made with an image generator. It was inspired by a minutephysics video, [A Better Way To Picture Atoms](https://www.youtube.com/watch?v=W2Xb2GFK2yc). [DIFFERENCES.md](DIFFERENCES.md) lists everything that was changed to make a better picture.

## Download

| Atom | Windows | Mac | Mac with HDR | Still | Steam |
|---|---|---|---|---|---|
| <a href="#user-content-why-holmium"><picture><source media="(prefers-color-scheme: dark)" srcset="images/holmium-badge-dark.svg"><img align="absmiddle" alt="Ho, in silver and pink" src="images/holmium-badge-light.svg"></picture></a>&nbsp; Holmium | [MP4](https://github.com/montybwolfe/halfshell/releases/download/v1.0.0/holmium_high.mp4), 283&nbsp;MB | [MOV](https://github.com/montybwolfe/halfshell/releases/download/v1.0.0/holmium_high_SDR.mov), 310&nbsp;MB | [MOV](https://github.com/montybwolfe/halfshell/releases/download/v1.0.0/holmium_high_HDR.mov), 258&nbsp;MB | [PNG](https://github.com/montybwolfe/halfshell/releases/download/v1.0.0/holmium_high.png), 3.8&nbsp;MB | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3863390214) |

The MP4 will also work on essentially everything else. The HDR video is only for Macs, and it has brighter highlights if your screen supports it.

To use a video as your wallpaper, open it in [Lively Wallpaper](https://github.com/rocksdanister/lively) on Windows, or in [Phosphene](https://github.com/kageroumado/phosphene) on a Mac with macOS 26 or later. Both are free. The Steam version is for Wallpaper Engine, a paid app.

Each video is the 20-second loop repeated for 24 hours, because some wallpaper apps pause briefly whenever a video restarts.

## What you're looking at

This is a single atom with a wedge cut out to show the inside, with the light at the centre marking the nucleus.

An electron in an atom has no definite position, so the balls show the probability of finding one at each point. They're densely packed where it's high and sparse where it's low.

The motion follows the probability current, which describes how that probability flows around the nucleus. In a full subshell, the electrons' probability currents cancel out. Holmium's 4f subshell, in pink, is only partly full, so it has a net probability current and rotates. The silver shells are full, so their slow drift was added for looks.

## How the atoms are calculated

Electrons in atoms behave as standing waves, and each of these waves is called an orbital. It's the product of a radial function, *R*, and a spherical harmonic, *Y*:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/orbital-dark.svg">
    <img align="top" alt="\psi_{n \ell m} = R_{n \ell}(r) Y_\ell^m(\theta,\phi)" src="images/orbital-light.svg">
  </picture>
</p>

Here *r* is the distance from the nucleus, *θ* is the polar angle, *φ* is the angle around the axis, and *n*, *ℓ*, and *m* are the orbital's quantum numbers. For a heavy atom, *R* comes from a relativistic Hartree-Fock calculation in [PySCF](https://doi.org/10.1063/5.0006074), because the innermost electrons move at about half the speed of light.

The balls in each subshell are sampled from the total probability density of its *N* electrons:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/density-dark.svg">
    <img align="top" alt="\rho(r,\theta) = \sum_{i=1}^{N} |\psi_i(r,\theta,\phi)|^2" src="images/density-light.svg">
  </picture>
</p>

In each orbital, the probability flows around the axis with a velocity of:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/velocity-dark.svg">
    <img align="top" alt="v_\phi = \frac{m\hbar}{m_e r \sin\theta}" src="images/velocity-light.svg">
  </picture>
</p>

Here *m*<sub>e</sub> is the electron's mass, and *ħ* is the reduced Planck constant. Opposite values of *m* cancel out. In holmium's 4f, that leaves four of the eleven electrons, with *m*&nbsp;=&nbsp;3, 2, 1, and 0, to give the pink its rotation.

The mean radius of every subshell except 1s is within 0.4% of [published values](https://doi.org/10.1006/adnd.1997.0751). 1s is 3.6% too small in holmium, because the method leaves out a small part of the relativistic wavefunction. All the numbers are in [holmium's comparison](data/holmium/comparison.md).

## Atoms

<details open>
<summary><h3>Holmium</h3></summary>

#### Why holmium?

The pink is holmium's 4f subshell, which holds eleven electrons. These electrons are the main reason holmium can be [magnetised more strongly](https://arxiv.org/abs/1906.07642) than any other element near absolute zero. 4f is peculiar because it fills after the silver shells around it (5s, 5p, and so on), despite sitting closer to the nucleus.

An orbital's angular momentum depends on its number of angular nodes, *ℓ*, which is 0 for s, 1 for p, 2 for d, and 3 for f. That angular momentum, *L*, creates a centrifugal barrier – an effective potential energy that keeps the electron away from the nucleus:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/energy-dark.svg">
    <img align="top" alt="E = \frac{L^2}{2 m_e r^2} = \frac{\ell(\ell+1) \hbar^2}{2 m_e r^2}" src="images/energy-light.svg">
  </picture>
</p>

In the elements up to barium, the barrier keeps the empty 4f orbital far outside the rest of the atom. Just past barium, the nuclear charge is high enough to overcome it, and 4f contracts, abruptly, into the interior. This is called *orbital collapse*.

The graph shows the probability of finding each of holmium's outer electrons at a given distance from the nucleus. 4f peaks well inside 5s, 5p, and 6s. (One bohr is about 0.053 nanometres.)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/holmium-radial-dark.svg">
    <img align="top" alt="A graph of probability against distance from the nucleus. 4f is a single pink hump, highest at 0.53 bohr. 5s, 5p, and 6s are shades of grey, and their biggest humps are further out, at 1.15, 1.31, and 3.57 bohr. Each of them also has several smaller peaks closer to the nucleus." src="images/holmium-radial-light.svg">
  </picture>
</p>

In solid holmium metal, 4f is too deep for the bonding between atoms to disrupt it much. One of its eleven electrons takes part, but the other ten keep their orbital angular momentum, which adds to the magnetism from their spin. Iron's 3d electrons are far more exposed to the neighbouring atoms, and they lose most of theirs.

#### Differences from a real holmium atom

- A single atom isn't silver or shiny. The silver is the [measured colour](https://doi.org/10.1103/PhysRevLett.34.1324) of polished holmium metal though. The pink was chosen for [fun](https://wiki.factorio.com/Electromagnetic_science_pack).
- Distances are stretched to make the inner shells visible, and only about 4% of the outermost subshell, 6s, is shown, although the rest is spread very thinly.
- The nucleus is far too big.

</details>

## Run it yourself

By default the code makes the wallpaper you can already [download](#download), so it's only worth running for a new arrangement of the balls or other colours. It works on Windows, Linux, and Macs with an M-series chip. On an RTX 3080, the 4K loop takes about 12 hours for holmium, and it takes much longer without a strong graphics card.

### With an AI assistant

Claude Code or Codex can do all of this for you. Start in a new folder and paste this in:

```
Download https://github.com/montybwolfe/halfshell as a zip, unzip it here,
and follow its steps-for-ai.md to make me my own holmium wallpaper.
Ask me before you install anything or start a long render.
```

### In a terminal

```bash
git clone https://github.com/montybwolfe/halfshell
cd halfshell
sh setup.sh
```

On Windows, the last line is `powershell -ExecutionPolicy Bypass -File setup.ps1`. Setup prints the path to its own Python, which goes in place of `python` here:

```bash
python halfshell.py frame holmium                 # one quick picture
python halfshell.py time holmium --preset high    # time the whole loop first
python halfshell.py loop holmium --preset high    # the 4K loop
```

For a new arrangement, change `seed` in [`atoms/holmium.toml`](atoms/holmium.toml) and run `python halfshell.py place holmium` first. The colours, lights, and camera are in the same file. The results go in `out/holmium/`, and if you stop the loop, the same command resumes it.

## Credits and licence

The code and pictures are free to use under the [MIT licence](LICENSE), and [CREDITS.md](CREDITS.md) lists what came from elsewhere.
