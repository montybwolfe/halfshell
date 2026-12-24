"""Starts Blender, and keeps track of which frames are done."""
import contextlib
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from halfshell.render import finish, video
from halfshell.settings import ROOT, data

SCENE = ROOT / "halfshell" / "render" / "scene.py"


def blender_command():
    """BLENDER if it's set, then the bpy package, then an installed Blender."""
    app = os.environ.get("BLENDER")
    if not app and importlib.util.find_spec("bpy"):
        return [sys.executable, str(SCENE)]
    if not app:
        windows = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Blender Foundation"
        places = [Path("/Applications/Blender.app/Contents/MacOS/Blender"), *sorted(windows.glob("Blender 5.3*/blender.exe"))]
        app = next((str(p) for p in places if p.exists()), None) or shutil.which("blender")
    if not app:
        sys.exit("Blender wasn't found. Install Blender 5.3, or set BLENDER to the program's path, "
                 "or run: pip install bpy==5.3.0 (needs Python 3.13)")
    return [app, "-b", "-noaudio", "--factory-startup", "--python-exit-code", "1", "-P", str(SCENE), "--"]


def shape(preset):
    w, h = preset["size"]
    return h * preset["supersample"], w * preset["supersample"], 3


def run_blender(atom, preset, frames, folder):
    """Render [time, path] pairs in one Blender session, saying how long is left."""
    job = folder / "job.json"
    job.write_text(json.dumps(dict(atom=atom, preset=preset, balls=str(data(atom, "balls.npz")),
                                   frames=[[t, str(p)] for t, p in frames])), encoding="utf-8")
    blender = subprocess.Popen([*blender_command(), str(job)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, encoding="utf-8", errors="replace")
    log, done, start = [], 0, time.time()
    for line in blender.stdout:
        log = [*log[-40:], line]
        if line.startswith("halfshell: rendering"):
            print(line.removeprefix("halfshell: ").strip(), flush=True)
        if line.startswith("halfshell: done"):
            done += 1
            each = (time.time() - start) / done
            left = each * (len(frames) - done) / 3600
            print(f"{done} of {len(frames)}, {each:.1f} s a frame" + (f", {left:.1f} hours left" if left > .05 else ""), flush=True)
    if blender.wait() or done < len(frames):
        sys.exit("Blender stopped early:\n" + "".join(log))


@contextlib.contextmanager
def awake():
    """Stop the computer going to sleep. Does nothing on Linux."""
    if sys.platform == "darwin":
        subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    try:
        yield
    finally:
        if sys.platform == "win32":
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)


def out_folder(atom):
    folder = ROOT / "out" / atom["name"]
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def frame(atom, name, preset, seconds):
    """One finished picture."""
    folder = out_folder(atom)
    exr = folder / f"{name}.exr"
    run_blender(atom, preset, [(seconds / atom["motion"]["seconds"], exr)], folder)
    finish.write_png(exr, exr.with_suffix(".png"), preset["supersample"])
    print("wrote", exr.with_suffix(".png"))


def loop_frames(atom, name, preset):
    """The folder for this loop, and the time and path of every frame.

    The folder's name includes a hash of everything that sets the look, so old and new frames never mix.
    """
    look = json.dumps([atom, preset]).encode() + data(atom, "balls.npz").read_bytes()
    folder = out_folder(atom) / f"{name}-{hashlib.sha256(look).hexdigest()[:8]}"
    count = atom["motion"]["seconds"] * preset["fps"]
    return folder, [(i / count, folder / f"{i + 1:04d}.exr") for i in range(count)]


def loop(atom, name, preset, first, last):
    """Render frames first to last, skipping any that are finished and readable."""
    folder, frames = loop_frames(atom, name, preset)
    folder.mkdir(exist_ok=True)
    wanted = frames[first - 1:last]
    with ThreadPoolExecutor(4) as pool:
        finished = list(pool.map(lambda f: finish.is_finished(f[1], shape(preset)), wanted))
    missing = [f for f, ok in zip(wanted, finished) if not ok]
    print(f"{folder}: {len(wanted) - len(missing)} of {len(wanted)} frames already done")
    if missing:
        h, w, _ = shape(preset)
        needed = len(missing) * h * w * 1.2         # about a byte a pixel, and some to spare
        free = shutil.disk_usage(folder).free
        if needed > free:
            sys.exit(f"not enough space: this needs about {needed / 1e9:.0f} GB and there's {free / 1e9:.0f} GB free")
        with awake():
            run_blender(atom, preset, missing, folder)
    return all(p.exists() for _, p in frames)


def videos(atom, name, preset, kinds):
    folder, frames = loop_frames(atom, name, preset)
    missing = [p.name for _, p in frames if not finish.is_finished(p, shape(preset))]
    if missing:
        sys.exit(f"{len(missing)} of {len(frames)} frames are missing or damaged in {folder}, starting with {missing[0]}. "
                 "Run the loop command again")
    for kind in kinds:
        video.make([p for _, p in frames], folder.with_name(f"{atom['name']}_{name}"), preset, kind)
