#!/bin/bash
# 抓測試包要附的字型和 Windows 離線套件（字型約 7 MB，不放進 repo）。用法：bash fetch_deps.sh <暫存資料夾>
set -e; mkdir -p "$1/wheels"; cd "$1"; G=https://raw.githubusercontent.com/google/fonts/main/ofl
curl -fsSL -o ns.ttf "$G/notosanstc/NotoSansTC%5Bwght%5D.ttf"; curl -fsSL -o nserif.ttf "$G/notoseriftc/NotoSerifTC%5Bwght%5D.ttf"; curl -fsSL -o inter.ttf "$G/inter/Inter%5Bopsz%2Cwght%5D.ttf"
python3 "$OLDPWD/make_fonts.py" . fonts; curl -fsSL -o fonts/OFL-NotoSansTC.txt "$G/notosanstc/OFL.txt"; curl -fsSL -o fonts/OFL-NotoSerifTC.txt "$G/notoseriftc/OFL.txt"; curl -fsSL -o fonts/OFL-Inter.txt "$G/inter/OFL.txt"
for v in 310 311 312 313 314; do pip download -q -d wheels --platform win_amd64 --python-version $v --only-binary=:all: --no-deps pyyaml brotli; done
pip download -q -d wheels --platform any --python-version 312 --only-binary=:all: --no-deps fonttools
