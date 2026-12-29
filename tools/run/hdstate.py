#!/usr/bin/env python3
"""hdstate.py save|load: the HD share of the textured draws right after a save state is loaded, HD Textures on.
save  load the card's save (route.py load), save a state in slot 2 in Turtle Woods, walk on, load the state, count.
load  a game just started loads that state, count. Run it after save, on the same memory card folder.
Fails under 98 %. Start: CARD=<card> MEMCARDS=<its folder> tools/run/run.sh <build folder> tools/run/hdstate.py save"""
import os, runpy, sys, time
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(W, 'tools', 'run'))
from dbg import call, frames, hd_counts, picture
if sys.argv[1:] not in (['save'], ['load']): sys.exit(__doc__)
OP = sys.argv[1]; OUT = os.path.join(W, 'logs', 'route'); os.makedirs(OUT, exist_ok=True)
lid = lambda: int.from_bytes(bytes.fromhex(call('read_ram', addr='0x8005F684', len=4)['hex']), 'little')
def state(op):
    was = call('savestate_status').get('generation')
    r = call('savestate', slot=2, op=op)
    if not r.get('ok'): sys.exit(f'FAILED: save state {op}: {r}')
    end = time.time() + 60
    while True:
        s = call('savestate_status')
        if s.get('generation') != was and not s.get('pending'): break
        if time.time() > end: sys.exit(f'FAILED: save state {op} never ended: {s}')
        time.sleep(0.1)
    if not s.get('last_ok'): sys.exit(f'FAILED: save state {op}: {s}')
def share(what):
    frames(10); q0, f0 = hd_counts(); frames(200); q, f = hd_counts(); picture(os.path.join(OUT, f'hdstate-{what}.png')); frames(10)
    print(f'ROUTE state {what}: level 0x{lid():02x}, HD pictures on {f - f0} of {q - q0} draws', flush=True)
    if not q > q0 or f - f0 < 0.98 * (q - q0): sys.exit(f'FAILED: {what}: HD under 98 % after a save state')
if OP == 'save':
    saved = sys.argv; sys.argv = ['route.py', 'load']
    try: runpy.run_path(os.path.join(W, 'tools', 'run', 'route.py'), run_name='__main__')
    except SystemExit as e:
        if e.code not in (0, None): raise
    sys.argv = saved; call('clear_input'); call('turbo', enabled=0); frames(100)
    call('set_input', port=1, buttons=hex(0xFFFF ^ 0x8)); frames(8); call('clear_input'); frames(100)      # out of the pause menu
    state('save'); share('before')
    call('set_input', port=1, buttons=hex(0xFFFF ^ 0x10)); frames(300); call('clear_input')
    state('load'); share('load-same-run')
else:
    frames(900)                      # the game has only just started: past its start screens
    state('load'); share('load-new-run')
