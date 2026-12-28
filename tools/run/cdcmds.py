#!/usr/bin/env python3
"""cdcmds.py [level ids in hex]: which commands the game sends to the CD drive, from power on through New Game, the warp room and each level.
  tools/run/build.sh measure && tools/run/run.sh build-measure tools/run/cdcmds.py 1E 0F 17
A copy protection of the LibCrypt kind asks where the head is (GetlocP, 0x11) at chosen sectors. Needs the measure build (diagnostic journals)."""
import collections, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call, frames
LEVEL = 0x8005F3EC if os.environ.get('DISC') == '2' else 0x8005F684; ASK = LEVEL + 4; TITLE, WARP = 0x3C, 0x02
seen = {}; lost = 0; top = 0
def take():
    global lost, top
    r = call('cdrom_command_history', count=4096)
    if not r.get('ok'): sys.exit('FAILED: %s' % r)
    if r['oldest'] > top: lost += r['oldest'] - top
    for e in r['entries']: seen[e['seq']] = (e['kind'], e['cmd'], e['frame'])
    top = r['total']
def lid(): return int.from_bytes(bytes.fromhex(call('read_ram', addr=hex(LEVEL), len=4)['hex']), 'little')
def wait(n):
    for _ in range(0, n, 100): frames(100); take()
def press(mask): call('set_input', port=1, buttons=hex(0xFFFF ^ mask)); frames(8); call('clear_input'); frames(120); take()
for _ in range(120):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
else: sys.exit('FAILED: the debug server never answered')
while lid() != TITLE or call('frame')['frame'] < 2900: time.sleep(0.5); take()
press(0x4000); wait(1500)
for _ in range(120):
    if lid() == WARP: break
    press(0x8); press(0x4000)
else: sys.exit('FAILED: the warp room never came')
wait(900); done = ['title', 'new game', 'warp room']
for level in [int(x, 16) for x in sys.argv[1:]]:
    if lid() != WARP:
        call('write_bulk', addr=hex(ASK), hex=WARP.to_bytes(4, 'little').hex())
        end = time.time() + 40
        while lid() != WARP and time.time() < end: time.sleep(0.2); take()
        wait(300)
    call('write_bulk', addr=hex(ASK), hex=level.to_bytes(4, 'little').hex())
    end = time.time() + 40
    while lid() != level and time.time() < end: time.sleep(0.2); take()
    if lid() == level: wait(900); done.append('level %02X' % level)
take()
print('places:', ', '.join(done))
print('commands (kind, number: times):', dict(sorted(collections.Counter('%s %s' % (k, c) for k, c, f in seen.values()).items())), 'lost', lost)
print('GetlocP (0x11):', sum(1 for k, c, f in seen.values() if c == '0x11'), 'entries; GetlocL (0x10):', sum(1 for k, c, f in seen.values() if c == '0x10'))
