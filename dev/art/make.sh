#!/bin/sh
# Draws all pictures again. Slow: about 7 minutes on 2 cores. Parts on their own: ./make.sh arena | mercs [0-5] | bg | bake
# Needs gcc, python3 with numpy and opencv-python-headless. bake reads out/ and writes ../../img and atlas.json, so out/ must be complete once.
set -e; cd "$(dirname "$0")"; mkdir -p out; [ -f graf.raw ] || gunzip -kc graf.raw.gz > graf.raw
cc_() { gcc -O3 -march=native -ffast-math -w -o "$1" "$1.c" -lm -lpthread; }
w=${1:-all}
case $w in all|arena) cc_ arena; ./arena out 1.5 3; cc_ barrel; ./barrel;; esac
case $w in all|bg) cc_ bg; ./bg out 1 3;; esac
case $w in all|mercs) cc_ mercs; ./mercs out 9 3 $2;; esac
case $w in all|bake) python3 bake.py;; esac
