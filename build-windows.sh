#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
output="$PWD/audiovault-desktop-1.1.0-windows-x64.exe"
stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
mkdir "$stage/runtime" "$stage/wheels"
curl -fLsS https://www.python.org/ftp/python/3.14.10/python-3.14.10-embed-amd64.zip -o "$stage/python.zip"
unzip -q "$stage/python.zip" -d "$stage/runtime"
python3 -m pip download --only-binary=:all: --platform win_amd64 --python-version 3.14 \
    --implementation cp --abi cp314 --dest "$stage/wheels" \
    wxPython==4.3.2 beautifulsoup4==4.15.0 numpy==2.5.5 soupsieve==4.1.4 typing-extensions==4.16.0
for wheel in "$stage/wheels/"*.whl; do
    unzip -qo "$wheel" -d "$stage/runtime"
done
cp catalog.py windows_app.py "$stage/runtime"
makensis "-DPAYLOAD=$stage/runtime" "-DOUTPUT=$output" windows-installer.nsi
