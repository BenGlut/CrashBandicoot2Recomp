#!/usr/bin/env python3
"""crash2_hdpack.py - make an HD texture pack for Crash Bandicoot 2 - Cortex Strikes Back (PS1, Europe or USA) from your own disc. Python 3,
standard library only.

  crash2_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--gpu N] [--jobs N]

The launcher runs it for you: Mods page, "HD Textures (from your disc)". This is the command line version.
Every texture of the level archives is made 4 times larger. Keep the pack on your machine: it is made from the game's artwork. This tool
contains no game data. The two passes are explained in dualpass.py; pass 2 (--ai) needs a graphics card, pass 1 alone works without one."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crash2_textures as t
import dualpass as d
VERSION = 1      # raise it when the pictures or the pack's settings change: the launcher then makes the pack again
# Read by the engine in the pack's folder. Its own default, 0, forgets a whole 256 x 128 page as soon as the game rewrites a part of it, and the
# page's textures stay original (Crash 3's boss arenas: 36 to 84 % of their draws in HD without this, 99 % with it).
CONFIG = 'MaxVRAMWriteSplits: 1024\n'

def read(source, only, say):
    found = sorted(t.textures(t.Disc(source), lambda i, n: say(.1 + .02 * i / n, 'Reading the disc: %d of %d archives' % (i, n))).items()); arts = []; names = []
    for name, (w, h, semi, col) in found[::int(only or 1)]:
        pal = sorted(set(col)); at = {c: i for i, c in enumerate(pal)}
        names.append((name, len(arts), None, semi)); arts.append(d.texture(w, h, [at[c] for c in col], pal))
    return arts, names

TOOL = d.Tool('Crash Bandicoot 2', 'crash2_hdpack.py', VERSION, 'replacements', read, __doc__, only=('--every', 'one texture in N, for a test'), few=1000, config=CONFIG)
if __name__ == '__main__':
    d.run(TOOL)
