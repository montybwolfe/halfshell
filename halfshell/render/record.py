"""Writes down exactly what made a set of frames, so that they can be made again."""
import datetime
import hashlib
import importlib.metadata
import importlib.util
import json
import platform
import subprocess
import sys

from halfshell.settings import ROOT, data

NAME = "made-with.json"


def commit():
    """The git commit of this code: from a COMMIT file, or from git."""
    if (ROOT / "COMMIT").exists():
        return (ROOT / "COMMIT").read_text(encoding="utf-8").strip()
    try:
        run = subprocess.run(["git", "-C", str(ROOT), "describe", "--always", "--dirty", "--abbrev=40", "--exclude=*"],
                             capture_output=True, text=True)
        return run.stdout.strip() or "unknown"
    except OSError:
        return "unknown"


def blender_version(command):
    if command[0] == sys.executable:
        return importlib.metadata.version("bpy")
    return subprocess.run([command[0], "--version"], capture_output=True, text=True).stdout.split("\n")[0].removeprefix("Blender ").strip()


def card():
    """What NVIDIA's own tool says about the graphics card, or None. Memory is in GB and counts every program."""
    try:
        line = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total,memory.used", "--format=csv,noheader,nounits"],
                              capture_output=True, text=True, timeout=20).stdout.split("\n")[0]
        name, driver, total, used = (x.strip() for x in line.split(","))
        return dict(name=name, driver=driver, total=int(total) / 1024, used=int(used) / 1024)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def sha(text):
    return hashlib.sha256(text).hexdigest()


def write(folder, atom, preset, device, command):
    """Add an entry to made-with.json, unless the last one says the same."""
    file = folder / NAME
    entries = json.loads(file.read_text(encoding="utf-8")) if file.exists() else []
    packages = [p for p in ("numpy", "OpenEXR", "pillow", "imageio-ffmpeg") if importlib.util.find_spec(p.replace("-", "_").replace("pillow", "PIL"))]
    now = dict(
        halfshell=(ROOT / "VERSION").read_text(encoding="utf-8").strip(), commit=commit(), seed=atom["seed"],
        blender=blender_version(command), device=device, driver=(card() or {}).get("driver"),
        system=platform.platform(), python=platform.python_version(),
        packages={p: importlib.metadata.version(p) for p in packages},
        code={str(p.relative_to(ROOT).as_posix()): sha(p.read_text(encoding="utf-8").encode())
              for p in sorted((ROOT / "halfshell").rglob("*.py"))},
        balls=sha(data(atom, "balls.npz").read_bytes()), preset=preset, atom=atom)
    if not entries or {**entries[-1], "from": None} != {**now, "from": None}:
        entries.append({"from": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), **now})
        part = file.with_name("part_" + NAME)
        part.write_text(json.dumps(entries, indent=1, ensure_ascii=False), encoding="utf-8")
        part.replace(file)
