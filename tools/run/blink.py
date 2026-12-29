#!/usr/bin/env python3
"""blink.py <take folder> [out folder]: looks for blinking in a take of film.py. A dot blinks when it changes and comes straight back:
pictures n-1 and n+1 agree there and picture n does not. The screen shows 50 pictures a second and the game draws one for two of them, so
repeated pictures are left out first (else nothing can ever blink: one neighbour of each picture is its twin). hd/ and original/ show the same play, so what moves (rain, sparks) is in both;
what blinks in hd/ alone is the HD pack's. Prints the share of such dots on each side and the worst pictures of hd/ over original/, and
writes out/blink-NNNN.jpg for those (n-1, n, n+1, hd above original). Needs ffmpeg."""
import os, subprocess, sys
if len(sys.argv) < 2: sys.exit(__doc__)
T = os.path.abspath(sys.argv[1]); OUT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else 'logs/blink'); os.makedirs(OUT, exist_ok=True)
W, H = 480, 360; MOVED, SAME = 32, 10
N = len([f for f in os.listdir(f'{T}/hd') if f.endswith('.jpg')])
def data(side, i): return open(f'{T}/{side}/f{i:04d}.jpg', 'rb').read()
KEPT = [i for i in range(N) if not i or data('hd', i) != data('hd', i - 1)]        # the same places for both sides: the same play
def pictures(side):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-start_number', '0', '-i', f'{T}/{side}/f%04d.jpg', '-vf', f'scale={W}:{H}:flags=area',
                          '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
    keep = set(KEPT); i = 0
    while True:
        d = p.stdout.read(W * H)
        if len(d) < W * H: break
        if i in keep: yield d
        i += 1
    if p.wait(): sys.exit(f'FAILED: ffmpeg on {side}')
def blinks(side):
    """-> for each picture but the first and last, how many dots of it blink"""
    out = []; a = b = None
    for c in pictures(side):
        if a is not None: out.append(sum(1 for x, y, z in zip(a, b, c) if abs(x - z) <= SAME and abs(y - x) >= MOVED and abs(y - z) >= MOVED))
        a, b = b, c
    return out
hd, org = blinks('hd'), blinks('original')
if not hd or len(hd) != len(org): sys.exit(f'FAILED: {len(hd)} and {len(org)} pictures')
for side, c in (('hd', hd), ('original', org)):
    print(f'BLINK {side}: {100 * sum(c) / len(c) / (W * H):.4f} % of the dots a picture, at most {100 * max(c) / (W * H):.3f} % (picture {KEPT[c.index(max(c)) + 1]})')
worst = sorted(range(len(hd)), key=lambda i: org[i] - hd[i]); chosen = []
for i in worst:
    if len(chosen) == 6 or hd[i] <= org[i]: break
    if all(abs(i - j) > 25 for j in chosen): chosen.append(i)
for i in chosen:
    three = [KEPT[i], KEPT[i + 1], KEPT[i + 2]]; n = three[1]; inputs = []
    for side in ('hd', 'original'):
        for k in three: inputs += ['-i', f'{T}/{side}/f{k:04d}.jpg']
    graph = ''.join(f'[{k}:v]scale=720:540[s{k}];' for k in range(6)) + '[s0][s1][s2]hstack=inputs=3[h];[s3][s4][s5]hstack=inputs=3[o];[h][o]vstack'
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', graph, '-frames:v', '1', '-q:v', '3', f'{OUT}/blink-{n:04d}.jpg'], check=True)
    print(f'WORST picture {n}: {hd[i]} dots in hd/, {org[i]} in original/')
print(f'BLINK OK: {len(KEPT)} different pictures of {N} a side, hd above original on {sum(h > o for h, o in zip(hd, org))}')
