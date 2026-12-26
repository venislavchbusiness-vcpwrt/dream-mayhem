#!/bin/sh
# Fetches the two free models the mercs are built on. They are big (300 MB), so they stay out of the project.
# MakeHuman base body: CC0. Microsoft Rocketbox avatar "Female_Party_01": MIT licence (see LICENSES.txt).
set -e; cd "$(dirname "$0")"
[ -d mh ] || git clone --depth 1 https://github.com/makehumancommunity/makehuman mh
if [ ! -f rb/p1/Female_Party_01_facial.fbx ]; then
  mkdir -p rb/p1; git clone --depth 1 --filter=blob:none --no-checkout https://github.com/microsoft/Microsoft-Rocketbox rb/src
  cd rb/src; for f in $(git ls-tree -r --name-only HEAD | grep 'Female_Party_01/' | grep -E '_facial\.fbx$|\.tga$'); do git show "HEAD:$f" > "../p1/$(basename "$f")"; done; cd ../..
fi
python3 samotex.py
