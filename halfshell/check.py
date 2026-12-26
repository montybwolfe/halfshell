"""Checks that this computer can render, and times some real frames."""
import contextlib
import ctypes
import json
import shutil
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import numpy as np
from PIL import Image

from halfshell.render import finish, record, render, video
from halfshell.settings import ROOT, load_presets

BLENDER = "5.3.0"


def check(atom, name, preset, gpu_only=False):
    """Print one line for each thing a render needs. Returns whether everything is there."""
    problems = 0

    def say(ok, text, fix=""):
        nonlocal problems
        problems += not ok
        print(("ok       " if ok else "PROBLEM  ") + text + ("" if ok else f"\n         {fix}"), flush=True)

    if sys.platform == "win32":
        try:
            ctypes.WinDLL("msvcp140.dll")
        except OSError:
            say(False, "a Microsoft file that Blender needs is missing",
                "Install it from https://aka.ms/vs/17/release/vc_redist.x64.exe and run this again.")

    version = record.blender_version(render.blender_command())
    say(version == BLENDER, f"Blender {version}", f"halfshell's pictures were made with {BLENDER}, and other versions can look different.")

    card = record.card()
    if card:
        print(f"         {card['name']}, driver {card['driver']}, {card['total']:.0f} GB of memory with {card['used']:.1f} GB in use")
    device = None
    with tempfile.TemporaryDirectory() as folder:       # one tiny picture, against a saved one
        exr = Path(folder) / "frame.exr"
        tiny = dict(load_presets()["preview"], size=[320, 180])
        try:
            render.run_blender(atom, tiny, [(0, exr)], Path(folder), gpu_only)
            device = json.loads((Path(folder) / record.NAME).read_text(encoding="utf-8"))[-1]["device"]
            finish.write_png(exr, exr.with_suffix(".png"), 1)
            reference = ROOT / "tests" / f"{atom['name']}.png"
            if reference.exists():
                ours, saved = (np.asarray(Image.open(p).convert("RGB")).astype(float) for p in (exr.with_suffix(".png"), reference))
                off = abs(ours - saved).mean()
                say(off < 1.5, f"a tiny test picture, {off:.2f} of 255 away from the saved one",
                    "If you've changed the seed or the look, that's why, and it's fine. If not, update the graphics driver, restart, and run this again.")
            else:
                say(True, "a tiny test picture, with no saved one to compare it to")
        except SystemExit as problem:
            say(False, "a tiny test picture couldn't be rendered", str(problem))
    if device == "processor":
        print("note     there's no graphics card that Blender can use, so it will render on the processor, which is much slower")
    elif device:
        say(not (card and not device.startswith("OPTIX")), f"rendering on {device}",
            "This NVIDIA card can render faster with OptiX, but Blender couldn't use it. Update the graphics driver and run this again.")

    ffmpeg = video.program()
    coders = subprocess.run([ffmpeg, "-hide_banner", "-encoders"], capture_output=True, text=True).stdout if ffmpeg else ""
    say("libx264" in coders and "libx265" in coders, "ffmpeg, for the videos", "Run: pip install imageio-ffmpeg")

    folder, frames = render.loop_frames(atom, name, preset)
    h, w, _ = render.shape(preset)
    there = sum(p.stat().st_size for _, p in frames if p.exists())
    needed = max(len(frames) * h * w * 1.2 - there, 0) / 1e9
    free = shutil.disk_usage(render.out_folder(atom)).free / 1e9
    say(free > needed, f"disk space for the {name} loop: up to {needed:.0f} GB needed, {free:.0f} GB free", "Make some room, then run this again.")
    return not problems


@contextlib.contextmanager
def peak_memory():
    """The most graphics memory in use while this runs, in GB, by every program together. Empty if it can't be read."""
    seen, over = [], threading.Event()

    def watch():
        while not over.is_set():
            card = record.card()
            if not card:
                return
            seen.append(card["used"])
            over.wait(.5)
    watcher = threading.Thread(target=watch)
    watcher.start()
    try:
        yield seen
    finally:
        over.set()
        watcher.join()


def timing(atom, name, preset, count, minutes, gpu_only=False):
    """Render frames spread through the loop at full quality, and work out how long all of it would take.

    They go in the loop's own folder, so the loop won't render them again. The first is rendered twice, to see whether
    this computer gives the same picture both times. Returns the results, which are also saved as timing.json.
    """
    folder, frames = render.loop_frames(atom, name, preset)
    folder.mkdir(exist_ok=True)
    picks = [frames[i * len(frames) // count] for i in range(count)]
    again = folder / "again.exr"
    before = record.card()
    # the first frame includes loading Blender's code onto the card, so it isn't counted
    with render.awake(), peak_memory() as memory:
        took = render.run_blender(atom, preset, [picks[0], (picks[0][0], again), *picks[1:]], folder, gpu_only,
                                  deadline=time.time() + minutes * 60)
    one, two = finish.read(picks[0][1]), finish.read(again)
    again.unlink()
    each = statistics.median(took[1:])
    size = statistics.mean(p.stat().st_size for _, p in picks if p.exists())
    result = dict(
        device=json.loads((folder / record.NAME).read_text(encoding="utf-8"))[-1]["device"], seconds=took, median=each,
        frames=len(frames), hours=each * len(frames) / 3600, gigabytes=size * len(frames) / 1e9,
        peak_memory=max(memory, default=None), memory_before=before and before["used"], card_memory=before and before["total"],
        repeat_identical=bool(np.array_equal(one, two)), repeat_largest_difference=float(abs(one - two).max()))
    (folder / "timing.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    finish.write_png(picks[0][1], folder / "test.png", preset["supersample"])
    finish.clear_png(picks[0][1], folder / "test_clear.png", preset["supersample"])
    print(f"\n{each:.1f} seconds a frame, from {len(took) - 1} frames ({min(took[1:]):.1f} to {max(took[1:]):.1f})")
    print(f"All {len(frames)} frames: about {result['hours']:.1f} hours and {result['gigabytes']:.0f} GB, not counting the videos")
    if memory:
        print(f"Graphics memory: {max(memory):.1f} of {before['total']:.0f} GB at most, with {before['used']:.1f} GB in use beforehand")
    print("Rendering a frame twice gave " + ("exactly the same picture" if result["repeat_identical"] else
          f"slightly different pictures: {result['repeat_largest_difference']:.4f} at most, where 1 is white"))
    print(f"Look at {folder / 'test.png'}")
    return result
