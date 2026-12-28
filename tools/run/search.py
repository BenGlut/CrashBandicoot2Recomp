#!/usr/bin/env python3
"""search.py <level hex>...: can a script reach the end of a level? From a save state, short moves are tried; a move that ends far from
every place already visited becomes the next place; a place where no move leads anywhere new is left again. A tool-assisted search, not
one run. Needs the test card (route.py load) in $MEMCARDS; start it on a diagnostic build:
tools/run/run.sh build-measure tools/run/search.py 1E
BUDGET seconds per level (900); PRE VBlanks walked before the first place; SETTLE and CHECK: VBlanks waited before a move is judged (24,
50), longer on ice. The places are kept in build-measure/search-states, so a later run goes on. Pictures: logs/search.
Turtle Woods (1E): the search reached the exit room; the two jumps onto the platform were then given by hand (up 60, up+cross 30, up 20,
nothing 20, up+cross 18). Snow Go (1D): not finished, it stops at the first water."""
import os, sys, time, struct, runpy, random, glob, shutil, json
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path.insert(0, f'{W}/tools/run')
from dbg import call, frames
levels = [int(x, 16) for x in sys.argv[1:]]; BUDGET = int(os.environ.get('BUDGET', '900'))
saved = sys.argv; sys.argv = ['route.py', 'load']
try: runpy.run_path(f'{W}/tools/run/route.py', run_name='__main__')
except SystemExit as e:
    if e.code not in (0, None): raise
sys.argv = saved; call('clear_input'); call('turbo', enabled=0); frames(100)
call('set_input', port=1, buttons=hex(0xFFFF ^ 0x8)); frames(8); call('clear_input'); frames(100)
LEVEL = 0x8005F684; POS = 0x80060A8C          # the camera's place (x, height, z): it stays on its rail while Crash moves
O = f'{W}/logs/search'; os.makedirs(O, exist_ok=True)
B = dict(up=0x10, right=0x20, down=0x40, left=0x80, cross=0x4000, square=0x8000)
def lid(): return int.from_bytes(bytes.fromhex(call('read_ram', addr=hex(LEVEL), len=4)['hex']), 'little')
def pos(): return struct.unpack('<3i', bytes.fromhex(call('read_ram', addr=hex(POS), len=12)['hex']))
def step(keys, n):
    call('set_input', port=1, buttons=hex(0xFFFF ^ sum(B[k] for k in keys.split('+') if k != '-')), connected=1)
    r = call('step', frames=n, wait=True)
    if not r.get('ok'): sys.exit(f'FAILED: step {r}')
def state(op, slot):
    r = call('savestate', slot=slot, op=op)
    if not r.get('ok'): sys.exit(f'FAILED: state {r}')
    call('step', frames=2, wait=True); end = time.time() + 30
    while call('savestate_status').get('pending'):
        if time.time() > end: sys.exit('FAILED: state')
        time.sleep(0.02)
MOVES = [[('up', 45)], [('up+cross', 14), ('up', 31)], [('up', 8), ('up+cross', 34), ('up', 18)], [('up+square', 12), ('up', 33)],
         [('up+left', 45)], [('up+right', 45)], [('left', 24), ('up', 24)], [('right', 24), ('up', 24)],
         [('up+left+cross', 22), ('up+left', 24)], [('up+right+cross', 22), ('up+right', 24)], [('-', 50), ('up', 30)],
         [('left', 40)], [('right', 40)], [('up+cross', 30), ('up+cross', 2), ('-', 2), ('up+cross', 20), ('up', 20)]]
far = lambda a, b: ((a[0] - b[0]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5
def shot(name): call('screenshot_hires', path=f'{O}/{name}.png')
def enter(want):
    call('pause')
    for level, settle in ((2, 300), (want, 600)):
        call('write_bulk', addr=hex(LEVEL + 4), hex=level.to_bytes(4, 'little').hex())
        for _ in range(300):
            if lid() == level: break
            step('-', 10)
        else: sys.exit(f'FAILED: level {level:02X} never came')
        step('-', settle)
# the engine has 12 state slots: every place kept is a copy of the file of slot 11, put back into slot 1 to go there again
def slot_file(n):
    f = glob.glob(f"{os.environ['MEMCARDS']}/openbios/state_*_slot{n:02d}.pst")
    if not f: sys.exit(f'FAILED: no file of slot {n}')
    return f[0]
KEEP = f'{W}/build-measure/search-states'; os.makedirs(KEEP, exist_ok=True)      # not copied either way: a later run goes on from here
def keep(name): shutil.copy(slot_file(11), f'{KEEP}/{name}.pst')
def back_to(name): shutil.copy(f'{KEEP}/{name}.pst', slot_file(1)); state('load', 1)
KEYS = ['up', 'up', 'up+left', 'up+right', 'left', 'right', 'up+cross', 'up+left+cross', 'up+right+cross', 'up+square', '-', 'down', 'cross']
random.seed(2)
def moves():
    """the plain ones first, then spinning while running, then 24 drawn at random"""
    spin = [[(k, 4), (k.replace('+square', ''), 14)] * 3 for k in ('up+square', 'up+left+square', 'up+right+square')]
    return MOVES + spin + [[(random.choice(KEYS), random.randint(6, 28)) for _ in range(random.randint(2, 4))] for _ in range(24)]
def look(move, here, trail):
    """-> (how far from every place seen, place) of a move that leaves Crash alive on his feet, else None; the state is then in slot 11"""
    for keys, k in move: step(keys, k)
    step('-', int(os.environ.get('SETTLE', '24')))
    if lid() != want: return (1e12, pos())
    a = pos(); new = min(far(a, t) for t in trail)
    if far(here, a) > 2500000 or new <= 110000: return None
    state('save', 11); step('-', int(os.environ.get('CHECK', '50')))      # long enough for a death to put him back
    b = pos()
    if lid() == want and (far(a, b) > 400000 or abs(b[1] - a[1]) > 500000): return None      # dead, falling, or put back
    return (new, a)
def exit_jump(cur, here):
    """the exit platform: jump on it and wait, the camera does not move and the level takes seconds to end"""
    for n in (6, 14, 24):
        for keys in ('up+cross', 'cross'):
            back_to(cur); step(keys, n); step('-', 700)
            if lid() != want: print(f'exit: {cur}, {keys} {n}, then wait', flush=True); return True
    return False
for want in levels:
    n = f'{want:02X}'; index = f'{KEEP}/{n}.json'
    if os.path.exists(index):
        d = json.load(open(index)); trail = [tuple(p) for p in d['trail']]; stack = [(a, tuple(p), moves()) for a, p in d['stack']]
        kept, tries, back = d['kept'], d['tries'], d['back']; reach = max(far(trail[0], p) for p in trail); call('pause')
        print(f'{n}: going on after {kept} places, {reach:.0f} from the start', flush=True)
    else:
        enter(want); walk = int(os.environ.get('PRE', '0'))
        if walk: step('up', walk); step('-', 100)
        state('save', 11); keep(f'{n}-0'); trail = [pos()]; stack = [(f'{n}-0', pos(), moves())]; kept = tries = back = reach = 0
    call('turbo', enabled=1); begin = time.time(); done = False
    def note(): json.dump(dict(trail=trail, stack=[(a, p) for a, p, _ in stack], kept=kept, tries=tries, back=back), open(index, 'w'))
    while stack and time.time() - begin < BUDGET and not done:
        cur, here, left = stack[-1]; best = None
        while left and time.time() - begin < BUDGET:
            move = left.pop(0); back_to(cur); tries += 1
            r = look(move, here, trail)
            if not r: continue
            if not best or r[0] > best[0]: best = r; keep('best')
            if r[0] > 1e11: done = True
            if done or r[0] > 330000 or len(left) < 20: break          # a good stride: no need to try the rest
        if done: break
        if not best:
            if left: break                                       # out of time: the place is tried again next run
            if far(trail[0], here) > reach - 3000000 and exit_jump(cur, here): done = True; break
            stack.pop(); back += 1; note(); continue
        kept += 1; name = f'{n}-{kept}'; os.replace(f'{KEEP}/best.pst', f'{KEEP}/{name}.pst'); trail.append(best[1]); stack.append((name, best[1], moves())); note()
        r = far(trail[0], best[1])
        if r > reach + 2000000: reach = r; print(f'{n}: {r:.0f} from the start after {kept} places, {tries} tries, {back} back, depth {len(stack)}', flush=True); back_to(name); step('-', 8); shot(f'{n}-{int(r) // 1000000:03d}')
    call('turbo', enabled=0); step('-', 400 if done else 8); shot(f'{n}-end')
    print(f"{n}: {'LEFT THE LEVEL' if done else 'NOT FINISHED'}: level now {lid():02X}, {kept} places, {tries} tries, {back} back, farthest {reach:.0f}, {time.time() - begin:.0f} s", flush=True)
    call('continue')
print('SEARCH DONE')
