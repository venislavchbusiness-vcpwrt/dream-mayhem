#!/bin/sh
# Renders the mercs for the game. ./make.sh            all six: about 75 minutes on 2 cores
#                                  ./make.sh samodiva   one of them: 8 to 15 minutes
# Needs: pip install bpy numpy opencv-python-headless pillow, and ./get.sh once. The frames land in fr/, pack.py puts them into ../../img.
# Only the blue team is rendered, red.py turns the team's blue into red. pack.py needs the frames of all six, so run everything once in a fresh copy, or keep the fr folder.
set -e; cd "$(dirname "$0")"; mkdir -p fr
for n in ${1:-samodiva borsuk iskra yastreb kuker panela}; do python3 frames.py $n 0; done
python3 loose.py && python3 pack.py
