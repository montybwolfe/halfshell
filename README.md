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

Each one is a 20-second loop at 4K and 60 frames per second, with no visible join. The atom is calculated in Python and ray traced in Blender, and nothing is drawn by hand or made with an image generator.

It was inspired by a minutephysics video, [A Better Way To Picture Atoms](https://www.youtube.com/watch?v=W2Xb2GFK2yc).

## Download

| Atom | Windows | Mac | Mac with HDR | Still | Steam |
|---|---|---|---|---|---|
| <a href="#user-content-why-holmium"><picture><source media="(prefers-color-scheme: dark)" srcset="images/holmium-badge-dark.svg"><img align="absmiddle" alt="Ho, in silver and pink" src="images/holmium-badge-light.svg"></picture></a>&nbsp; Holmium | [MP4](https://github.com/montybwolfe/halfshell/releases/download/v1.0.0/holmium_high.mp4), 283&nbsp;MB | [MOV](https://github.com/montybwolfe/halfshell/releases/download/v1.0.0/holmium_high_SDR.mov), 310&nbsp;MB | [MOV](https://github.com/montybwolfe/halfshell/releases/download/v1.0.0/holmium_high_HDR.mov), 258&nbsp;MB | [PNG](https://github.com/montybwolfe/halfshell/releases/download/v1.0.0/holmium_high.png), 3.8&nbsp;MB | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3863390214) |

The MP4 plays on nearly everything else too. The Mac videos have smoother shading and a wider range of colours, and the HDR one has brighter highlights if your screen can show them. The Steam version is for Wallpaper Engine, a paid app.

To use a video as your wallpaper, open it in [Lively Wallpaper](https://github.com/rocksdanister/lively) on Windows, or in [Phosphene](https://github.com/kageroumado/phosphene) on a Mac with macOS 26 or later. Both are free. Each video shows as 24 hours long, but it's the same 20-second loop repeated, because some wallpaper apps pause for a moment whenever a video restarts.

## What you're looking at

You're looking at a single atom with a wedge cut out of it, and the light in the middle marks the nucleus.

Nobody can say exactly where an electron in an atom is, but quantum mechanics gives the probability of finding it in each place, and that's what the balls show. They're densely packed where the probability is high, and they thin out where it's low. Each ball marks a place where an electron might be, and about 29,000 of them stand for holmium's 67 electrons.

The probability also flows around the atom, like water in a whirlpool that keeps its shape. In a full shell, as much of it goes one way as the other, and it all cancels out. Holmium's pink shell isn't full, and what it has left over is the slow turning you can see.

## Atoms

<details open>
<summary><h3>Holmium</h3></summary>

#### Why holmium?

Close to absolute zero, holmium can be [magnetised more strongly for its size](https://arxiv.org/abs/1906.07642) than any other element. Most of that comes from the electrons in pink. They're its 4f shell, which only starts to fill after the silver shells around it, and yet it sits underneath them.

An electron in an atom is a wave that has to join up with itself around the nucleus, so only certain patterns fit. The more crinkled the pattern, the more angular momentum the electron has:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/momentum-dark.svg">
    <img align="top" alt="L = \sqrt{\ell(\ell+1)} \hbar" src="images/momentum-light.svg">
  </picture>
</p>

The letter in a shell's name stands for *ℓ*. It's 0 for s, where the wave is the same in every direction, then 1 for p, 2 for d, and 3 for f, the most crinkled in the atom. (*ħ* is the reduced Planck constant.) Holding a crinkled wave close to the nucleus takes energy, just as a spinning skater has to work to pull their arms in:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/energy-dark.svg">
    <img align="top" alt="E = \frac{L^2}{2 m_e r^2} = \frac{\ell(\ell+1) \hbar^2}{2 m_e r^2}" src="images/energy-light.svg">
  </picture>
</p>

Halve the distance *r*, and the cost is four times as high. Up to barium, element 56, that keeps the empty 4f shell far outside the atom. Just after barium, the nucleus has enough protons to pull it in anyway, and the whole shell drops deep inside. The graph below is for holmium, and the higher a curve is, the higher the probability of finding that electron at that distance:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/holmium-radial-dark.svg">
    <img align="top" alt="A graph of probability against distance from the nucleus. 4f is a single pink hump, highest at 0.53 bohr. 5s, 5p, and 6s are shades of grey, and their biggest humps are further out, at 1.15, 1.31, and 3.57 bohr. Each of them also has several smaller ripples closer to the nucleus." src="images/holmium-radial-light.svg">
  </picture>
</p>

4f peaks closer in than the shells around it, and that's why the pink in the picture is wrapped in silver. Through the small ripples near the nucleus, the grey shells feel every proton that's added, and they shrink gradually from one element to the next. 4f has no ripples, so it feels very little of the nucleus until it drops in. (A bohr is roughly the radius of a hydrogen atom.)

Being so deep shelters the pink electrons from neighbouring atoms. In iron, the neighbours disturb the flow so much that it adds very little to the metal's magnetism. In solid holmium, one of the eleven pink electrons joins in the bonding, but the flow survives. It gives each atom six units of magnetism (Bohr magnetons). The electrons' spins, which make each one a tiny magnet by itself, add four more.

#### How holmium is calculated

An orbital is the wave of a single electron. Each 4f orbital is a radial part, which sets how far out the electron is, multiplied by a spherical harmonic, which sets its shape:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/holmium-orbital-dark.svg">
    <img align="top" alt="\psi_{4f,m} = R_{4f}(r) Y_3^m(\theta,\phi)" src="images/holmium-orbital-light.svg">
  </picture>
</p>

Here *r* is the distance from the nucleus, *θ* is the angle from the atom's axis, and *φ* is the angle around it. There are seven of these orbitals, one for each *m* from −3 to 3. Seven of the eleven electrons fill one each, and their flow cancels out. The other four are in *m*&nbsp;=&nbsp;3, 2, 1, and 0, and theirs is the flow you see. The pink balls are scattered from the sum over all eleven 4f electrons:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/holmium-density-dark.svg">
    <img align="top" alt="\rho_{4f}(r,\theta) = |R_{4f}(r)|^2 \sum_{i=1}^{11} |Y_3^{m_i}(\theta,\phi)|^2" src="images/holmium-density-light.svg">
  </picture>
</p>

*φ* has dropped out of the left side, because each orbital's density is the same all the way around the axis. That's what lets the pink turn without changing shape.

For every subshell but one, the average distance from the nucleus is within 0.4% of [published values](https://doi.org/10.1006/adnd.1997.0751). The exception is 1s, which comes out 3.6% too close because the method leaves out a small part of the wavefunction. With that part put back, it's within 0.1%. [`comparison.md`](data/holmium/comparison.md) has all the numbers.

#### Where holmium departs from the numbers

- A single atom isn't silver, or shiny. The silver is the [measured colour](https://doi.org/10.1103/PhysRevLett.34.1324) of polished holmium metal, with a softer shine and without the yellowish tarnish it picks up in air. The pink and the lights were chosen by eye.
- Real shells overlap. Here they're kept apart, with a thin gap on either side of the pink.
- Distances are stretched to make the inner shells visible, and the outside is trimmed. Only about 4% of the outermost shell, 6s, is shown.
- The number of balls in each shell was chosen by eye. The pink gets about 60% of them for 11 of the 67 electrons, and some are only there to fill holes. The pattern repeats around the axis to help the loop join up.
- The flow is much more even than in a real atom, to keep the motion calm, and it leaves out the part that comes from the electrons' spin.
- The silver shells are full, so they shouldn't turn at all. They drift because they looked frozen beside the pink.
- The nucleus is far too big, and the cut is only there to let you see in.

</details>

## Run it yourself

It runs on Windows, on Linux, and on Macs with an M-series chip.

With the settings it comes with, all this makes is the wallpaper you can already [download](#download). Run it if you'd like your own version, with the balls in a new arrangement or in other colours. The whole 4K loop takes many hours even on a strong graphics card (about 12 hours on an RTX 3080), and much longer on a Mac or without a graphics card. An AI assistant or the `time` command below can tell you how long yours would take before you commit to it.

### With an AI assistant

Any AI assistant that can run commands on your computer can do the whole job for you. In the [Claude desktop app](https://claude.com/download), use the **Code** tab with **Local** chosen, which needs a paid plan. In the [ChatGPT desktop app](https://chatgpt.com/download), use **Codex**. For Gemini, use Google's [Antigravity](https://antigravity.google/download/). Start in a new folder, and paste this in:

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

On Windows, the last line is `powershell -ExecutionPolicy Bypass -File setup.ps1`. Setup finishes by printing the path to the Python it installed. Use that path in place of `python` here:

```bash
python halfshell.py frame holmium                 # one quick picture
python halfshell.py time holmium --preset high    # how long the whole loop would take
python halfshell.py loop holmium --preset high    # the 4K loop, as a 20-second video
```

To make your own, change the `seed` line in [`atoms/holmium.toml`](atoms/holmium.toml) and run `python halfshell.py place holmium` first. The atom keeps its shape, and the balls are scattered afresh. The colours, lights, and camera are in the same file, and they don't need the `place` step.

The results go in `out/holmium/`. You can stop the loop whenever you like, and the same command carries on from where it left off. `python halfshell.py --help` lists everything else.

## The physics

The orbitals come from a relativistic Hartree-Fock calculation in [PySCF](https://doi.org/10.1063/5.0006074). In a heavy atom the innermost electrons move at about half the speed of light, and relativity draws some shells inwards and lets others spread out.

The balls turn with the probability current. For an electron with quantum number *m*, it flows around the axis with a velocity of:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/velocity-dark.svg">
    <img align="top" alt="v_\phi = \frac{m\hbar}{m_e r \sin\theta}" src="images/velocity-light.svg">
  </picture>
</p>

Here *m*<sub>e</sub> is the electron's mass and *r*&nbsp;sin&nbsp;*θ* is the distance from the axis. The flow is quicker closer in, so the inner part of the pink turns faster than the outer part. That's how fast the probability flows, which isn't how fast an electron moves.

## Credits and licence

The code and pictures are free to use under the [MIT licence](LICENSE), and [CREDITS.md](CREDITS.md) lists what came from elsewhere.
