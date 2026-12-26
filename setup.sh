#!/bin/sh
# Gets everything halfshell needs on a Mac with Apple silicon, or on Linux: Python, Blender, ffmpeg, and the rest.
#
#     sh setup.sh
#
# It all goes in one folder, .venv next to this file, or the folder that HALFSHELL_HOME names. Running it again is quick.
set -e
version=0.14.0
here=$(cd "$(dirname "$0")" && pwd)
place=${HALFSHELL_HOME:-$here/.venv}
tools=$place/tools
uv=$tools/uv-$version
python=$place/python/bin/python
case "$(uname -s) $(uname -m)" in
    "Darwin arm64") kind=aarch64-apple-darwin sha=9f29a3f22aff771cb5695eb5e3f77e359177e6d09ea0278b0aa3928ec6b63fb1 ;;
    "Linux x86_64") kind=x86_64-unknown-linux-gnu sha=5ef099434875a9c9178db4c6d058b829f9b0619aaf9258ee38dec848acc216b9 ;;
    *) echo "Blender 5.3 has no Python package for this computer. Install the Blender app, and see the README."; exit 1 ;;
esac
mkdir -p "$tools"

# uv installs Python and packages, and is a single small program
if [ ! -x "$uv" ]; then
    echo "Getting uv, which installs the rest"
    curl -fsSL "https://github.com/astral-sh/uv/releases/download/$version/uv-$kind.tar.gz" -o "$tools/uv.tar.gz"
    if command -v sha256sum >/dev/null; then sum=$(sha256sum "$tools/uv.tar.gz"); else sum=$(shasum -a 256 "$tools/uv.tar.gz"); fi
    if [ "${sum%% *}" != "$sha" ]; then rm "$tools/uv.tar.gz"; echo "The download was damaged. Run this again."; exit 1; fi
    tar -xzf "$tools/uv.tar.gz" -C "$tools"
    mv "$tools/uv-$kind/uv" "$uv"
fi

export UV_PYTHON_INSTALL_DIR="$tools/python" UV_CACHE_DIR="$tools/cache" UV_PYTHON_PREFERENCE=only-managed UV_HTTP_TIMEOUT=300
[ -x "$python" ] || "$uv" venv --quiet --no-config --python 3.13 "$place/python"
echo "Getting Blender and the other parts. The first time, this downloads about 0.5 GB."
"$uv" pip install --no-config --python "$python" -r "$here/requirements.txt" bpy==5.3.0
echo "Everything is installed. To use it:"
echo "    \"$python\" halfshell.py check holmium"
