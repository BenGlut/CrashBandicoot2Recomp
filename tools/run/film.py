#!/usr/bin/env python3
"""film.py <folder> [look]: the site's take, 30 seconds in a level (LEVEL_ID, default 1E Turtle Woods), every guest picture, 50 a second, as JPG
1440x1080: hd/ (HD Textures, dithering off) and original/ (the disc's textures, unfiltered, the console's dithering), the same buttons from the
same entry; the game's sound of the HD play (sound.wav), inputs.txt, take.txt. From the save of the memory card (route.py save); ffmpeg is needed.
Each play loads one save state made in the warp room, then the level, and presses a fixed list of moves (MOVES: "frames keys,..."; several lists with | between them: the first one without a black picture, a fall, is filmed). The state is made before the level is loaded: after a state load the engine draws no HD picture until the textures are sent again (hd_counts in dbg.py). The film fails when
under 98 % of the textured draws of hd/ have one, when one of original/ has, or when the camera of the two plays differs. look: only a picture every 100 VBlanks, to judge the moves. Start: IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/film.py <folder> (the sound dump needs a measure program).
The camera's place at each picture says whether the two plays are the same (take.txt).
The method (step the paused game, replay for the sound) is that of the Spyro project's film.py."""
import glob, os, runpy, shutil, struct, subprocess, sys, time, zlib
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(W, 'tools', 'run'))
from dbg import call, frames, hd_counts
if len(sys.argv) < 2: sys.exit(__doc__)
OUT = os.path.abspath(sys.argv[1]); LOOK = sys.argv[2:3] == ['look']
for d in ('frames', 'hd', 'original'): os.makedirs(f'{OUT}/{d}', exist_ok=True)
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
def step(n):
    while n > 0:
        k = min(n, 250); r = call('step', frames=k, wait=True); n -= k
        if not r.get('ok'): sys.exit(f'FAILED: step: {r}')
SLOT = 3
def state(op):
    """save or load the save state of the warp room: the request runs at the next block of the guest, so it is stepped until done"""
    was = call('savestate_status').get('generation')
    r = call('savestate', slot=SLOT, op=op)
    if not r.get('ok'): sys.exit(f'FAILED: save state {op}: {r}')
    for _ in range(200):
        step(2); s = call('savestate_status')
        if s.get('generation') != was and not s.get('pending'): break
    else: sys.exit(f'FAILED: save state {op} never ended: {s}')
    if not s.get('last_ok') or s.get('last_op') != op: sys.exit(f'FAILED: save state {op}: {s}')
def to(want, settle):
    call('write_bulk', addr=hex(ASK), hex=want.to_bytes(4, 'little').hex())
    for _ in range(200):
        if lid() == want: break
        step(10)
    else: sys.exit(f'FAILED: level {want:02X} never came')
    step(settle)
def prepare():
    """the game paused and stepped in the warp room, where the save state is made"""
    r = call('pause')
    if not r.get('ok'): sys.exit(f'FAILED: {r} (PSX_X_DEBUG_PAUSE=1 is missing)')
    to(WARP, 300); state('save')
def enter():
    """from the save state into the level, so that every play starts from the very same game"""
    state('load'); to(SCENE, 600)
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
def engine(): return subprocess.run(['git', '-C', os.path.join(W, 'psxrecomp'), 'log', '-1', '--format=%h'], capture_output=True, text=True).stdout.strip() or open(os.path.join(W, 'framework_pins.txt')).read().split()[0]
def camera(): return struct.unpack('<3i', bytes.fromhex(call('read_ram', addr='0x80060A8C', len=12)['hex']))
def play(mode, name='look', side='hd', places=None):
    """-> (level and unknown calls at the end, sound samples first and last, black pictures, textured draws asked and found)"""
    enter(); at = 0; dark = 0; a = tap(); q0, f0 = hd_counts()
    for keys, n in runs:
        call('set_input', port=1, buttons=hex(bits(keys)), connected=1)
        for _ in range(n):
            step(1); at += 1
            if mode == 'all':
                p = f'{OUT}/{side}/f{at - 1:04d}.png'; shot(p); dark += at % 100 == 0 and black(p); squeeze(p); places.append(camera())
            elif at % 25 == 0:
                p = f'{OUT}/frames/{name}{at:04d}.png'; shot(p); dark += black(p)
                if at % 100: os.remove(p)
                else: squeeze(p)
    b = tap(); q, f = hd_counts(); call('clear_input'); step(2)
    return (lid(), call('dispatch_stats').get('miss_total')), a, b, dark, (q - q0, f - f0)
def look(dithering, texture_filter):
    """how the pictures are drawn, read back"""
    a = call('dithering', mode=dithering); b = call('texture_filter', mode=texture_filter)
    if a.get('mode') != dithering or b.get('mode') != texture_filter: sys.exit(f'FAILED: dithering {a}, texture filter {b}')
used = call('texture_filter')['mode']; look(0, used); prepare()
for i, moves in enumerate(TRIES):
    runs = cut(moves, NEED + 100)
    seen, _, _, dark, hd = play('look', f'try{i}-'); print(f'try {i}: {dark} black pictures', flush=True)
    if dark: continue
    if LOOK: print(f'LOOK: level {seen[0]:02X} at the end, unknown {seen[1]}, HD pictures on {hd[1]} of {hd[0]} draws'); sys.exit(0)
    runs = cut(moves)
    here = []; seen, a, b, dark, hd = play('all', places=here)              # pictures and sound of the same play
    if not dark: break
    print(f'try {i}: black pictures when filmed', flush=True)
else: sys.exit('FAILED: every list of moves ends in a black picture')
r = call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(a), count=str(b - a))
if not r.get('ok'): sys.exit(f'FAILED: no sound: {r}')
r = call('hd_textures', replacements=0)                  # the other side: the disc's textures, unfiltered, the console's dithering
if not r.get('ok'): sys.exit(f'FAILED: the HD textures cannot be switched off: {r}')
look(1, 0); there = []
seen2, _, _, dark2, hd2 = play('all', side='original', places=there)
if dark2: sys.exit('FAILED: black pictures in the original play')
apart = [max(abs(p - q) for p, q in zip(x, y)) for x, y in zip(here, there)]
for side in ('hd', 'original'):
    if len(glob.glob(f'{OUT}/{side}/f*.png')) != NEED: sys.exit(f'FAILED: {side} has not {NEED} pictures')
    c = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-start_number', '0', '-i', f'{OUT}/{side}/f%04d.png', '-vf', 'scale=1440:1080:flags=lanczos',
                        '-q:v', '2', '-start_number', '0', f'{OUT}/{side}/f%04d.jpg'])
    if c.returncode or len(glob.glob(f'{OUT}/{side}/f*.jpg')) != NEED: sys.exit(f'FAILED: ffmpeg on {side}')
    for f in glob.glob(f'{OUT}/{side}/f*.png'): os.remove(f)
os.remove(f'{OUT}/one.wav'); shutil.rmtree(f'{OUT}/frames')                # scratch: the sound's cursor, the tries
open(f'{OUT}/inputs.txt', 'w').write(''.join(f'{n} {k}\n' for k, n in runs))
open(f'{OUT}/take.txt', 'w').write(f'''Crash Bandicoot 2 (Europe), measure program of this project (with the sound dump), engine {engine()}: level {SCENE:02X}
pictures: hd/f0000.jpg to f{NEED - 1:04d}.jpg and original/f0000.jpg to f{NEED - 1:04d}.jpg, {NEED} a side, every screen picture (50 a second, the game draws a new one for two of them), 1440x1080, internal resolution {os.environ.get('IR', 'native')}
hd/: HD Textures, their filter (mode {used}), dithering off. original/: the disc's textures, unfiltered, the console's own dithering
the same play: the same buttons from one save state (made in the warp room, the level loaded after it); the camera differs by at most {max(apart)} units, on {sum(1 for d in apart if d)} of {len(apart)} pictures
HD share of the textured draws: {hd[1]} of {hd[0]} in hd/, {hd2[1]} of {hd2[0]} in original/
sound: sound.wav, 44100 Hz stereo, {b - a} samples ({(b - a) / 44100:.2f} s), of the HD play
how it was played: by a script, not a person: a fixed list of moves from a save state, the game reached by a memory card save
unknown dispatches: {seen[1]} and {seen2[1]}
''')
if hd[1] < 0.98 * hd[0] or not hd[0]: sys.exit(f'FAILED: HD pictures on only {hd[1]} of {hd[0]} draws')
if hd2[1]: sys.exit(f'FAILED: {hd2[1]} draws of original/ had an HD picture')
if max(apart): sys.exit(f'FAILED: the two plays differ: camera apart up to {max(apart)}')
if seen[1] != 0 or seen2[1] != 0: sys.exit('FAILED: code was called that nobody translated')
print(f'FILM OK: {NEED} pictures a side, {(b - a) / 44100:.2f} s of sound, HD pictures on {hd[1]} of {hd[0]} draws, camera apart at most {max(apart)}')
