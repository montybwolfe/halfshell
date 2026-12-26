"""Starts Blender, and keeps track of which frames are done."""
import contextlib
import datetime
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

from halfshell.render import finish, record, video
from halfshell.settings import OUT, ROOT, data

SCENE = ROOT / "halfshell" / "render" / "scene.py"
DRAWING = [SCENE, SCENE.with_name("motion.py"), SCENE.with_name("colour.py")]       # the code that decides what a frame looks like


class Stopped(SystemExit):
    """Blender didn't finish. Prints its message if nothing catches it."""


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
    return h * preset["supersample"], w * preset["supersample"], 4


def finishing(seconds):
    """How long is left, and when that will be, in plain words."""
    minutes = round(seconds / 60)
    if minutes < 2:
        return "nearly there"
    left = f"{minutes // 60} h {minutes % 60} min" if minutes >= 60 else f"{minutes} min"
    end = datetime.datetime.now() + datetime.timedelta(seconds=seconds)
    return f"about {left} left, finishing around {end.hour % 12 or 12}:{end:%M %p on %A}"


@contextlib.contextmanager
def only_one(folder):
    """Stop two renders sharing a folder. The lock goes when the program does, however it ends."""
    with open(folder / "rendering.lock", "a+") as f:
        try:
            if sys.platform == "win32":
                import msvcrt
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            sys.exit(f"Another halfshell window is already rendering in {folder}. Use that one, or close it first.")
        yield


def run_blender(atom, preset, frames, folder, gpu_only=False, deadline=None):
    """Render [time, path] pairs in one Blender session, saying how long is left. Returns the seconds each one took.

    gpu_only stops if Blender would use the processor. deadline is a time.time() to stop at, after at least three frames.
    """
    with only_one(folder):
        job = folder / "job.json"
        job.write_text(json.dumps(dict(atom=atom, preset=preset, balls=str(data(atom, "balls.npz")),
                                       frames=[[t, str(p)] for t, p in frames])), encoding="utf-8")
        # Blender stops when its input closes, so it never outlives this program
        blender = subprocess.Popen([*blender_command(), str(job)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
        log, took = [], []
        try:
            for line in blender.stdout:
                log = [*log[-40:], line]
                if line.startswith("halfshell: rendering on"):
                    device = line.removeprefix("halfshell: rendering on").strip()
                    if gpu_only and device == "processor":
                        sys.exit("Blender can't use the graphics card, so nothing was rendered. "
                                 "Update the graphics driver, restart the computer, and try again.")
                    print("rendering on", device, flush=True)
                    record.write(folder, atom, preset, device, blender_command())
                if line.startswith("halfshell: done"):
                    took.append(float(line.split()[-1]))
                    each = sum(took) / len(took)
                    left = len(frames) - len(took)
                    print(f"{len(took)} of {len(frames)} done, {each:.0f} s a frame" + (f", {finishing(each * left)}" if left else ""), flush=True)
                    if deadline and len(took) >= 3 and time.time() > deadline:
                        return took
            if blender.wait() or len(took) < len(frames):
                raise Stopped("Blender stopped early:\n" + "".join(log))
        finally:
            blender.stdin.close()
            blender.kill()
            blender.wait()
    return took


@contextlib.contextmanager
def awake():
    """Stop the computer going to sleep, and stop a click in a Windows console from pausing it. Does nothing on Linux."""
    if sys.platform == "darwin":
        subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])
    if sys.platform == "win32":
        import ctypes
        kernel = ctypes.windll.kernel32
        kernel.SetThreadExecutionState(0x80000001)
        kernel.GetStdHandle.restype = ctypes.c_void_p
        window, mode = ctypes.c_void_p(kernel.GetStdHandle(-10)), ctypes.c_uint()
        if kernel.GetConsoleMode(window, ctypes.byref(mode)):
            kernel.SetConsoleMode(window, mode.value & ~0x40 | 0x80)        # QuickEdit off
    try:
        yield
    finally:
        if sys.platform == "win32":
            kernel.SetThreadExecutionState(0x80000000)


def out_folder(atom):
    folder = OUT / atom["name"]
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def frame(atom, name, preset, seconds):
    """One finished picture."""
    folder = out_folder(atom)
    exr = folder / f"{name}.exr"
    run_blender(atom, preset, [(seconds / atom["motion"]["seconds"], exr)], folder)
    finish.write_png(exr, exr.with_suffix(".png"), preset["supersample"])
    finish.clear_png(exr, exr.with_name(f"{name}_clear.png"), preset["supersample"])
    print("wrote", exr.with_suffix(".png"), f"and {name}_clear.png, which has no background")


def loop_frames(atom, name, preset):
    """The folder for this loop, and the time and path of every frame.

    The folder's name includes a hash of everything that sets the look, so old and new frames never mix.
    """
    look = json.dumps([atom, preset] + [p.read_text(encoding="utf-8") for p in DRAWING]).encode() + data(atom, "balls.npz").read_bytes()
    folder = out_folder(atom) / f"{name}-{hashlib.sha256(look).hexdigest()[:8]}"
    count = atom["motion"]["seconds"] * preset["fps"]
    return folder, [(i / count, folder / f"{i + 1:04d}.exr") for i in range(count)]


def unfinished(frames, preset):
    """The frames that are missing, damaged, or the wrong size."""
    with ThreadPoolExecutor(4) as pool:
        finished = pool.map(lambda f: finish.is_finished(f[1], shape(preset)), frames)
        return [f for f, ok in zip(frames, finished) if not ok]


def check_space(preset, count, folder):
    h, w, _ = shape(preset)
    needed = count * h * w * 1.2                    # about a byte a pixel, and some to spare
    free = shutil.disk_usage(folder).free
    if needed > free:
        sys.exit(f"not enough space: this needs about {needed / 1e9:.0f} GB and there's {free / 1e9:.0f} GB free")


def loop(atom, name, preset, first=1, last=None, gpu_only=False):
    """Render frames first to last, skipping any that are finished and readable. Starts Blender again if it stops."""
    folder, frames = loop_frames(atom, name, preset)
    folder.mkdir(exist_ok=True)
    wanted = frames[first - 1:last]
    print("checking the frames that are already there")
    missing = unfinished(wanted, preset)
    print(f"{folder}: {len(wanted) - len(missing)} of {len(wanted)} frames already done")
    failures = 0
    with awake():
        while missing:
            check_space(preset, len(missing), folder)
            try:
                run_blender(atom, preset, missing, folder, gpu_only)
            except Stopped as problem:
                print(problem)
            left = unfinished(missing, preset)
            failures = 0 if len(left) < len(missing) else failures + 1
            if failures == 3:
                sys.exit("Blender stopped three times in a row without finishing a frame. The finished frames are safe. "
                         "Restart the computer and run this again.")
            if left:
                print(f"{len(left)} frames still to do. Starting Blender again.")
            missing = left
    return all(p.exists() for _, p in frames)


def check_frames(folder, frames, preset, allow_odd=False):
    """Stop if any frame is missing, damaged, black, or unlike its neighbours. Never changes or deletes one."""
    print("looking over every frame", flush=True)
    with ThreadPoolExecutor(4) as pool:
        glances = list(pool.map(lambda p: finish.glance(p, shape(preset)), frames))
    missing = [p.name for p, g in zip(frames, glances) if g is None]
    if missing:
        sys.exit(f"{len(missing)} of {len(frames)} frames are missing or damaged in {folder}, starting with {missing[0]}. "
                 "Run the loop command again")
    odd = [frames[i].name for i in finish.odd_ones(glances)]
    if odd:
        print(f"black, or unlike the frames around it: {', '.join(odd)} ({len(odd)} of {len(frames)} frames in {folder})")
        if not allow_odd:
            sys.exit("No videos were made, and nothing was deleted. Look at those frames. To render one again, move it out of the "
                     "folder and run the loop command again. If they're all fine, add --allow-odd")


def videos(atom, name, preset, kinds, allow_odd=False):
    folder, frames = loop_frames(atom, name, preset)
    frames = [p for _, p in frames]
    with awake():
        check_frames(folder, frames, preset, allow_odd)
        for kind in kinds:
            video.make(frames, folder.with_name(f"{atom['name']}_{name}"), preset, kind)
    if (folder / record.NAME).exists():
        shutil.copy2(folder / record.NAME, folder.with_name(f"{atom['name']}_{name}_{record.NAME}"))
