#!/bin/sh
# Draws the arena and the background again. The mercs are made in ../art3d. Parts on their own: ./make.sh arena | toxic | lab | blocks | bg | bake
# Needs gcc, python3 with numpy and opencv-python-headless. bake reads out/ and writes ../../img, so out/ must be complete once.
set -e; cd "$(dirname "$0")"; mkdir -p out; [ -f graf.raw ] || gunzip -kc graf.raw.gz > graf.raw
cc_() { gcc -O3 -march=native -ffast-math -w -o "$1" "$1.c" -lm -lpthread; }
w=${1:-all}
case $w in all|arena) cc_ arena; ./arena out 1.5 3; cc_ barrel; ./barrel;; esac
case $w in all|toxic) cc_ toxic; ./toxic out 1.5 3; python3 bake_toxic.py;; esac
case $w in all|lab) cc_ lab; ./lab out .8 2; python3 bake_lab.py;; esac
case $w in all|blocks) cc_ blocks; ./blocks out 1.5 3; python3 bake_blocks.py;; esac
case $w in all|bg) cc_ bg; ./bg out 1 3;; esac
case $w in all|bake) python3 bake.py;; esac
