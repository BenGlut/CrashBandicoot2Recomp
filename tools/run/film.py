#!/usr/bin/env python3
"""film.py <folder> [look]: 30 seconds in a level (LEVEL_ID, default 1E Turtle Woods): every guest picture (frames/f0000.png and up, 50 a second),
the game's sound (sound.wav), inputs.txt, take.txt. From the save of the memory card (route.py save). The scene is played from a save state by a fixed
list of moves (MOVES: "frames keys,..."; several lists with | between them: the first one without a black picture, a fall, is filmed), then played again from the same state at a stretch for the sound. look: only a picture every 100 VBlanks,
to judge the moves. Start: IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/film.py <folder> (the sound dump needs a measure program).
The method (step the paused game, replay for the sound) is that of the Spyro project's film.py."""
import os, runpy, sys, time, zlib
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(W, 'tools', 'run'))
from dbg import call, frames, picture
if len(sys.argv) < 2: sys.exit(__doc__)
OUT = os.path.abspath(sys.argv[1]); LOOK = sys.argv[2:3] == ['look']; os.makedirs(f'{OUT}/frames', exist_ok=True)
NEED = 1500; LEVEL = 0x8005F684; ASK = LEVEL + 4; WARP = 0x02; SCENE = int(os.environ.get('LEVEL_ID', '1E'), 16)
B = dict(start=0x8, up=0x10, right=0x20, down=0x40, left=0x80, cross=0x4000, square=0x8000, circle=0x2000)
DEFAULT = ('50 -,90 up,16 up+square,60 up,30 up+cross,50 up,16 up+square,40 up,30 left,16 square,30 right,60 up,30 up+cross,24 up+cross,40 up,'
           '16 up+square,70 up,30 up+cross,60 up,16 square,40 up,20 right,30 up+cross,60 up,20 left,16 up+square,80 up,30 up+cross,70 up,16 up+square,'
           '90 up,30 up+cross,60 up,16 square,40 up,20 circle,60 up')
START = DEFAULT.split('20 left,16 up+square,80 up,30 up+cross,')[0]      # Turtle Woods: a hole about 20 s in
JUMPS = ('20 right,16 up+square,80 up,30 up+cross,', '40 right,76 up,30 up+cross,')      # both pass it
ENDS = ('70 up,16 up+square,60 up,30 up+cross,30 up+cross,60 up,30 up+cross,90 up', '70 up,16 up+square,40 up,16 square,40 up,30 up+cross,60 up,30 up+cross,90 up',
        '70 up,16 up+square,30 right,60 up,30 up+cross,60 up,16 square,120 up', '70 up,16 up+square,30 left,60 up,30 up+cross,60 up,16 square,120 up',
        '40 up,16 square,30 up,30 up+cross,40 up,30 up+cross,40 up,16 square,30 up,30 up+cross,90 up', '30 up,30 up+cross,60 up,16 square,30 up,30 up+cross,60 up,16 square,120 up',
        '70 up,16 up+square,40 -,16 square,30 left,30 right,16 square,40 -,30 cross,40 -,16 square,30 left,30 right,30 cross,16 square,60 -',
        '40 up,16 square,40 -,30 cross,30 left,16 square,30 right,30 cross,40 -,16 square,30 down,30 up,30 cross,16 square,40 -,30 cross,60 -')
TRIES = [[(m.split()[1], int(m.split()[0])) for m in t.split(',')]
         for t in (os.environ.get('MOVES') or '|'.join(START + j + e for e in ENDS for j in JUMPS)).split('|')]
def bits(keys): return 0xFFFF ^ sum(B[k] for k in keys.split('+') if k != '-')
def lid(): return int.from_bytes(bytes.fromhex(call('read_ram', addr=hex(LEVEL), len=4)['hex']), 'little')
def ask(want):
    for _ in range(4):
        call('write_bulk', addr=hex(ASK), hex=want.to_bytes(4, 'little').hex()); end = time.time() + 10
        while lid() != want and time.time() < end: time.sleep(0.2)
        if lid() == want: return
    sys.exit(f'FAILED: level {want:02X} never came')
saved_argv = sys.argv; sys.argv = ['route.py', 'load']
try: runpy.run_path(os.path.join(W, 'tools', 'run', 'route.py'), run_name='__main__')
except SystemExit as e:
    if e.code not in (0, None): raise
sys.argv = saved_argv
call('clear_input'); call('turbo', enabled=0); frames(100)
call('set_input', port=1, buttons=hex(bits('start'))); frames(8); call('clear_input'); frames(100)      # out of the pause menu
ask(WARP); frames(300); ask(SCENE); frames(600)
r = call('pause')
if not r.get('ok'): sys.exit(f'FAILED: {r} (PSX_X_DEBUG_PAUSE=1 is missing)')
def step(n):
    while n > 0:
        k = min(n, 250); r = call('step', frames=k, wait=True); n -= k
        if not r.get('ok'): sys.exit(f'FAILED: step: {r}')
def state(op):
    r = call('savestate', slot=4, op=op)
    if not r.get('ok'): sys.exit(f'FAILED: state {op}: {r}')
    step(2); end = time.time() + 20
    while call('savestate_status').get('pending'):
        if time.time() > end: sys.exit(f'FAILED: state {op} never happened')
        time.sleep(0.02)
    if not call('savestate_status').get('last_ok'): sys.exit(f'FAILED: state {op} failed')
def cut(moves, need=NEED):
    runs = []; total = 0
    for keys, n in moves:
        n = min(n, need - total); total += n
        if n: runs.append((keys, n))
    if total < need: runs.append(('-', need - total))
    return runs
def squeeze(path):
    """The picture is written uncompressed (6 MB at 4x): the same file, compressed."""
    d = open(path, 'rb').read(); out = [d[:8]]; i = 8; idat = b''
    while i < len(d):
        n = int.from_bytes(d[i:i + 4], 'big'); kind = d[i + 4:i + 8]; body = d[i + 8:i + 8 + n]; i += 12 + n
        if kind == b'IDAT': idat += body; continue
        if kind == b'IEND':
            body2 = zlib.compress(zlib.decompress(idat), 3)
            out.append(len(body2).to_bytes(4, 'big') + b'IDAT' + body2 + zlib.crc32(b'IDAT' + body2).to_bytes(4, 'big'))
        out.append(n.to_bytes(4, 'big') + kind + body + zlib.crc32(kind + body).to_bytes(4, 'big'))
    open(path, 'wb').write(b''.join(out))
def black(path): d = open(path, 'rb').read(); return d.count(0) > 0.97 * len(d)      # an uncompressed picture
def shot(path):
    if not call('screenshot_hires', path=path).get('ok'): sys.exit('FAILED: no picture')
def tap(): return call('audio_wav', path=f'{OUT}/one.wav', tap=0, start=-1, count=1)['tap_total']
def play(mode, name='look'):
    state('load'); step(1); at = 0; a = tap(); dark = 0
    for keys, n in runs:
        call('set_input', port=1, buttons=hex(bits(keys)), connected=1)
        for _ in range(n if mode else 0):
            step(1); at += 1
            if mode == 'all': shot(f'{OUT}/frames/f{at - 1:04d}.png'); squeeze(f'{OUT}/frames/f{at - 1:04d}.png')
            elif at % 25 == 0:
                p = f'{OUT}/frames/{name}{at:04d}.png'; shot(p); dark += black(p)
                if at % 100: os.remove(p)
                else: squeeze(p)
        if not mode: step(n)
    b = tap(); call('clear_input'); step(2)
    return (lid(), call('dispatch_stats').get('miss_total')), a, b, dark
state('save'); state('load'); step(100)                        # the first load of a run does not always replay the same
good = []
for i, moves in enumerate(TRIES):
    runs = cut(moves, NEED + 100); seen, _, _, dark = play('look', f'try{i}-'); print(f'try {i}: {dark} black pictures', flush=True)
    if not dark: good.append(i)
    if not dark and not LOOK: break
if not good: sys.exit('FAILED: every list of moves ends in a black picture')
runs = cut(TRIES[good[0]])
if not LOOK: seen, _, _, _ = play('all')
if LOOK:
    h = call('hd_textures'); print(f'LOOK: level {seen[0]:02X} at the end, unknown {seen[1]}, HD draws {h.get("applied_draws")}, pictures {h.get("replacement_count")}'); sys.exit(0)
again, a, b, _ = play('')
r = call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(a), count=str(b - a))
if not r.get('ok'): sys.exit(f'FAILED: no sound: {r}')
os.remove(f'{OUT}/one.wav')
open(f'{OUT}/inputs.txt', 'w').write(''.join(f'{n} {k}\n' for k, n in runs))
open(f'{OUT}/take.txt', 'w').write(f'''Crash Bandicoot 2 (Europe), measure program of this project (same commit as the macOS kit, with the sound dump), take "main": level {SCENE:02X}
pictures: frames/f0000.png to f{NEED - 1:04d}.png, {NEED}, every guest picture, 50 a second, internal resolution {os.environ.get('IR', 'native')}, HD textures {call('hd_textures').get('applied_draws', 0) > 0 and 'on' or 'off'}
sound: sound.wav, 44100 Hz stereo, {b - a} samples ({(b - a) / 44100:.2f} s), the same inputs played again from the same save state
how it was played: by a script, not a person: a fixed list of moves from a save state, from a memory card save
unknown dispatches: {seen[1]}
''')
if seen != again: sys.exit('FAILED: the two plays did not end the same')
if seen[1] != 0: sys.exit('FAILED: code was called that nobody translated')
print(f'FILM OK: {NEED} pictures, {(b - a) / 44100:.2f} s of sound')
