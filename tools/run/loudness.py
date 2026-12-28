#!/usr/bin/env python3
"""loudness.py: keep the sound of the title menu for a comparison: 6 s of what each stage gives (logs/sound/tap*.wav), the voices and the sound memory.
Needs a measure program (the sound dump) and PSX_X_DEBUG_PAUSE=1: tools/run/run.sh build-measure tools/run/loudness.py; then, on any computer with numpy,
tools/run/loudness_check.py logs/sound. Both scripts come from the Crash Bash port."""
import json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from dbg import call, frames
W = os.path.abspath(os.path.join(H, '..', '..')); D = f'{W}/logs/sound'; os.makedirs(D, exist_ok=True)
LEVEL, TITLE = 0x8005F3EC if os.environ.get('DISC') == '2' else 0x8005F684, 0x3C
def lid(): return int.from_bytes(bytes.fromhex(call('read_ram', addr=hex(LEVEL), len=4)['hex']), 'little')
def tap(t, start, count): return call('audio_wav', tap=t, path=f'{D}/tap{t}.wav', start=str(start), count=str(count))
call('turbo', enabled=1); limit = time.time() + 300
while lid() != TITLE or call('frame')['frame'] < 2600:
    if time.time() > limit: sys.exit('FAILED: the title never came')
    time.sleep(0.2)
call('turbo', enabled=0); frames(600); v = [call('spu_voices')]
r = call('pause')
if not r.get('ok'): sys.exit(f'FAILED: {r} (PSX_X_DEBUG_PAUSE=1 is missing)')
v.append(call('spu_voices')); st = call('spu_status'); ev = call('spu_events', count=4096)
for t in (0, 2, 3):
    r = tap(t, 0, 1)
    if not r.get('ok'): sys.exit(f'FAILED: {r} (a measure program is needed)')
    tap(t, r['tap_total'] - 6 * 44100, 6 * 44100)
ram = b''.join(bytes.fromhex(call('spu_ram', addr=a, len=4096)['hex']) for a in range(0, 0x80000, 4096)); open(f'{D}/spu_ram.bin', 'wb').write(ram)
v.append(call('spu_voices')); json.dump(dict(voices=v, status=st, events=ev), open(f'{D}/state.json', 'w'))
print('SOUND KEPT: main volume', st['main_l'], st['main_r'], 'cd', st['cd_l'], 'sound memory', len(ram))
