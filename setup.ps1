# Gets everything halfshell needs on Windows: Python, Blender, ffmpeg, and the rest. No administrator rights.
#
#     powershell -ExecutionPolicy Bypass -File setup.ps1
#
# It all goes in one folder, .venv next to this file, or the folder that HALFSHELL_HOME names. Running it again is quick.
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"        # the progress bar makes downloads many times slower
$version = "0.14.0"
$sha = "4599e5fcab7f4eb1c1524c2ead0a95f825971b5d32015cdc22477193b4b7e27f"

$place = if ($env:HALFSHELL_HOME) { $env:HALFSHELL_HOME } else { Join-Path $PSScriptRoot ".venv" }
$tools = Join-Path $place "tools"
$uv = Join-Path $tools "uv-$version.exe"
$python = Join-Path $place "python\Scripts\python.exe"
New-Item -ItemType Directory -Force $tools | Out-Null

# uv installs Python and packages, and is a single small program
if (-not (Test-Path $uv)) {
    Write-Host "Getting uv, which installs the rest"
    $zip = Join-Path $tools "uv.zip"
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -UseBasicParsing "https://github.com/astral-sh/uv/releases/download/$version/uv-x86_64-pc-windows-msvc.zip" -OutFile $zip
    if ((Get-FileHash $zip -Algorithm SHA256).Hash -ne $sha) { Remove-Item $zip; throw "The download was damaged. Run this again." }
    Expand-Archive -Force $zip (Join-Path $tools "unpacked")
    Move-Item -Force (Join-Path $tools "unpacked\uv.exe") $uv
}

$env:UV_PYTHON_INSTALL_DIR = Join-Path $tools "python"
$env:UV_CACHE_DIR = Join-Path $tools "cache"
$env:UV_PYTHON_PREFERENCE = "only-managed"
$env:UV_HTTP_TIMEOUT = "300"
function Invoke-Uv { & $uv @args; if ($LASTEXITCODE) { throw "Setup didn't finish. Check the internet connection and run this again." } }

if (-not (Test-Path $python)) { Invoke-Uv venv --quiet --no-config --python 3.13 (Join-Path $place "python") }
Write-Host "Getting Blender and the other parts. The first time, this downloads about 0.5 GB."
Invoke-Uv pip install --no-config --python $python -r (Join-Path $PSScriptRoot "requirements.txt") "bpy==5.3.0"
Write-Host "Everything is installed."
if (-not $env:HALFSHELL_HOME) { Write-Host "To use it: & `"$python`" halfshell.py check holmium" }
