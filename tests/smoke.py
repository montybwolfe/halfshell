"""Quick checks. Run from the top folder: python tests/smoke.py [ATOM ...]"""
import json
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from halfshell.render import finish, render
from halfshell.render.motion import shown_size, turn
from halfshell.settings import data, load_atom, load_presets, shells

failed = []


def check(name, ok, detail):
    print("ok    " if ok else "FAILED", name, "-", detail)
    if not ok:
        failed.append(name)


presets = load_presets()
for file in sorted((ROOT / "atoms").glob("*.toml")):
    if sys.argv[1:] and file.stem not in sys.argv[1:]:
        continue
    atom = load_atom(file.stem)
    featured = atom["placement"]["featured"]
    print(f"{file.stem}:")

    # the orbitals
    orbitals = np.load(data(atom, "orbitals.npz"))
    r = orbitals["r"]
    density = {s: (r * orbitals[s]) ** 2 for s in shells(atom)}
    electrons = sum(n * np.trapezoid(density[s], r) for s, n in shells(atom).items())
    check("electron count", abs(electrons - atom["number"]) < .001, f"{electrons:.4f}, should be {atom['number']}")
    ours = np.trapezoid(density[featured] * r, r) / np.trapezoid(density[featured], r)
    published = json.loads(data(atom, "published.json").read_text())
    if "configuration" in published:
        print("      ", featured, "mean radius - the published atom has another configuration: see comparison.md")
    else:
        published = published["mean_radius"][featured]
        check(f"{featured} mean radius", abs(ours / published - 1) < .005, f"{ours:.4f} bohr, published {published:.4f}")

    # the balls
    balls = dict(np.load(data(atom, "balls.npz")))
    pos, turns, radius, layer = (balls[k].astype(float) for k in ("pos", "turns", "radius", "layer"))
    closest = 9
    for t in (0, .13, .37, .5, .81):
        p = turn(pos, turns, t)
        a, b = cKDTree(p).query_pairs(2 * radius.max(), output_type="ndarray").T
        closest = min(closest, (np.linalg.norm(p[a] - p[b], axis=1) / (radius[a] + radius[b])).min())
    check("balls don't overlap", closest > .99, f"the closest pair is {closest:.3f} of touching distance apart")

    # the loop, frame by frame at 60 fps
    n = atom["motion"]["seconds"] * 60
    # a ball ends where a copy of it began, so match each one with the ball it replaces
    nearest = cKDTree(pos)
    off, copy = nearest.query(turn(pos, turns, 1))
    alike = all(np.allclose(balls[k][copy], balls[k], atol=1e-5) for k in ("radius", "tint", "current", "turns", "layer"))
    check("the loop joins", off.max() < 1e-5 and alike and len(np.unique(copy)) == len(pos), "every ball ends where an identical one began")
    last_to_first = np.linalg.norm(turn(pos, turns, (n - 1) / n) - pos[copy], axis=1)
    first_to_second = np.linalg.norm(turn(pos, turns, 1 / n) - pos, axis=1)
    check("last frame leads into the first", np.allclose(last_to_first, first_to_second, atol=1e-5), "same step as between other frames")
    camera = atom["camera"]
    pixels = 3840 * camera["lens"] / 36 / camera["distance"]
    size = np.stack([shown_size(turn(pos, turns, i / n), radius, layer, atom) for i in range(121)])
    pops = (size[1:] > 0) != (size[:-1] > 0)
    widest = (np.maximum(size[1:], size[:-1]) * 2 * radius * pixels)[pops].max()
    check("balls popping at the cut", widest < 8, f"up to {widest:.0f} pixels wide at 4K when they appear or vanish")

    # one tiny frame, against a saved one
    preset = dict(presets["preview"], size=[320, 180])
    with tempfile.TemporaryDirectory() as folder:
        exr = Path(folder) / "frame.exr"
        render.run_blender(atom, preset, [(0, exr)], Path(folder))
        finish.write_png(exr, exr.with_suffix(".png"), 1)
        reference = ROOT / "tests" / f"{file.stem}.png"
        if not reference.exists():
            shutil.copy(exr.with_suffix(".png"), reference)
            print(f"       there was no saved picture to compare with, so this one is saved as {reference.name}. Look at it")
        ours, saved = (np.asarray(Image.open(p).convert("RGB")).astype(float)
                       for p in (exr.with_suffix(".png"), reference))
    difference = abs(ours - saved).mean()
    check("a small frame", difference < 1.5, f"differs from the saved one by {difference:.2f} of 255 on average")

sys.exit(f"{len(failed)} failed: {', '.join(failed)}" if failed else None)
