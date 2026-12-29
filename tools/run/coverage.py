#!/usr/bin/env python3
"""coverage.py <tag> start|menus|levels [ids in hex]: how many textured draws the HD pack replaces, scene by scene, from the engine's counters.
  tools/run/run.sh build-release tools/run/coverage.py a start                 from power on: title, New Game, intro, warp room (50 Hz, Europe)
  tools/run/run.sh build-release tools/run/coverage.py a menus                 the title menu in each of the five languages
  tools/run/run.sh build-release tools/run/coverage.py a levels [09 1E ...]    then each level (all of the disc without ids), asked from the warp room:
                                                                               counted at its start, then while walking on (rows "level XX walked")
The build's pack must be there and switched on (tools/run/hd_on.sh). Rows go to logs/coverage.jsonl: matched, really drawn in HD (applied) and textured draws (the source of
docs/hd-coverage.json). A level is asked by writing its number where the game keeps the next one (NOTES.md, "Memory")."""
import json, os, struct, sys, time
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(W, 'tools', 'run'))
from dbg import call, frames, picture
if len(sys.argv) < 3 or sys.argv[2] not in ('start', 'menus', 'levels'): sys.exit(__doc__)
TAG, GOAL = sys.argv[1], sys.argv[2]; OUT = os.path.join(W, 'logs', 'coverage.jsonl'); PICS = os.path.join(W, 'logs', 'cover'); os.makedirs(PICS, exist_ok=True)
US = os.environ.get('DISC') == '2'; LEVEL = 0x8005F3EC if US else 0x8005F684; ASK = LEVEL + 4; TITLE, WARP, INTRO = 0x3C, 0x02, 0x1C
CROSS, START = 0x4000, 0x8
def lid(): return int.from_bytes(bytes.fromhex(call('read_ram', addr=hex(LEVEL), len=4)['hex']), 'little')
def count():
    r = call('hd_textures'); return r.get('matched_draws', 0), r.get('draw_queries', 0), r.get('diagnostic', ''), r.get('applied_draws', 0)
def note(scene, a):
    b = count(); row = dict(tag=TAG, scene=scene, matched=b[0] - a[0], applied=b[3] - a[3], queries=b[1] - a[1], shown='%02X' % lid(), diag=b[2][:80])
    open(OUT, 'a').write(json.dumps(row) + '\n'); print('SCENE', row, flush=True)
    picture(os.path.join(PICS, '%s-%s.png' % (TAG, scene.replace(' ', '-'))))
    return count()
def press(mask, n=8, after=20):
    call('set_input', port=1, buttons=hex(0xFFFF ^ mask)); frames(n); call('clear_input'); frames(after)
def camera():                                        # European disc only; it follows Crash along the path (NOTES.md)
    return None if US else struct.unpack('<3i', bytes.fromhex(call('read_ram', addr='0x80060A8C', len=12)['hex']))
def walk():                                          # the start of a level is not the level: walk, jump, look to both sides
    for turn in (0, 0x80, 0x20, 0, 0, 0):
        press(0x10 | turn, 50, 5); press(0x10 | 0x4000, 14, 25); press(0x10, 40, 5)
def wait_level(v, seconds=60):
    end = time.time() + seconds
    while lid() != v:
        if time.time() > end: return False
        time.sleep(0.2)
    return True
for _ in range(120):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
else: sys.exit('FAILED: the debug server never answered')
if not wait_level(TITLE, 180): sys.exit('FAILED: the title never came')
while call('frame')['frame'] < 2900: time.sleep(0.5)
a = note('start and title', (0, 0, '', 0))
if GOAL == 'menus':
    DOWN, RIGHT = 0x40, 0x20
    press(DOWN, 6); press(DOWN, 6)                    # to LANGUAGE
    for n in range(5):
        frames(100); a = count(); frames(300); a = note('menus language %d' % n, a); press(RIGHT, 6, 120)
    print('COVER OK'); sys.exit(0)
press(CROSS, 8, 1500); a = note('new game scene', a)
for _ in range(120):                                  # START passes Cortex's scene and the intro level
    if lid() == WARP: break
    press(START, 8, 120); press(CROSS, 8, 240)
    if lid() == INTRO: a = note('intro', a)
else: sys.exit('FAILED: the warp room never came')
frames(900); a = count(); frames(600); a = note('warp room', a)
if GOAL == 'levels':
    ids = [int(x, 16) for x in sys.argv[3:]]
    if not ids:
        sys.path.insert(0, os.path.join(W, 'tools', 'assets'))
        from crash2_textures import Disc
        import glob
        d = Disc(glob.glob(os.path.join(W, 'ISO', 'USA' if US else '', '*.cue'))[0])
        ids = sorted(int(p.split('/')[-1][1:-4], 16) for p in d.files if p.upper().endswith('.NSF'))
        ids = [i for i in ids if i not in (TITLE, WARP, INTRO)]
    for level in ids:
        if lid() != WARP:                             # as in play: a level is entered from a warp room
            call('write_bulk', addr=hex(ASK), hex=WARP.to_bytes(4, 'little').hex())
            if not wait_level(WARP, 40): sys.exit('FAILED: the warp room did not come back after %02X' % level)
            frames(300)
        a = count(); r = call('write_bulk', addr=hex(ASK), hex=level.to_bytes(4, 'little').hex())
        if not r.get('ok'): sys.exit('FAILED: write: %s' % r)
        if not wait_level(level, 40): print('SKIP level %02X never came' % level, flush=True); continue
        frames(900); a = note('level %02X' % level, a)
        was = camera(); walk(); a = note('level %02X walked' % level, a)
        print('CONTROL %02X: camera %s -> %s%s' % (level, was, camera(), '' if was != camera() else ' (did not move: look at the two pictures)'), flush=True)
print('COVER OK')
