#!/usr/bin/env python3
"""state.py save|load: save the running game in slot 1, or load that save state, and say where the game is. For kit.sh update."""
import os, sys, time
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(W, 'tools', 'run'))
from dbg import call, frames, picture
if sys.argv[1:] not in (['save'], ['load']): sys.exit(__doc__)
OP = sys.argv[1]; OUT = os.path.join(W, 'logs', 'route'); os.makedirs(OUT, exist_ok=True)
lid = lambda: int.from_bytes(bytes.fromhex(call('read_ram', addr='0x8005F684', len=4)['hex']), 'little')
if OP == 'load': frames(900)                 # the game has only just started: let it get past its start screens
r = call('savestate', slot=1, op=OP)
if not r.get('ok'): print('ROUTE state %s refused: %s' % (OP, r)); sys.exit(0 if OP == 'load' else 1)
frames(30); end = time.time() + 60
while call('savestate_status').get('pending'):
    if time.time() > end: sys.exit('FAILED: the save state %s never ended' % OP)
    time.sleep(0.1)
frames(200); status = call('savestate_status'); picture(os.path.join(OUT, 'state-%s.png' % OP))
print('ROUTE state %s: level 0x%02x, %s' % (OP, lid(), {k: v for k, v in status.items() if k not in ('id', 'ok')}))
