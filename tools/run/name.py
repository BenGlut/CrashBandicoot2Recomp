#!/usr/bin/env python3
"""name.py <scene>...: which pictures of the disc are on screen, and how far each one is stretched. A scene is "title", "warp" or a level
in hex; the card's save is loaded (route.py load), a level is asked from the warp room. Needs a diagnostic build with HD textures on:
  IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/name.py title warp 1E 07
For each scene and moment, in logs/name: <scene>-<moment>.png (the screen as the game is set), the same with each texture filter (-nearest,
-bilinear, -xbr; the engine's "stable" does nothing without its geometry correction) and with dithering off and fine (-nodither), and a .json of the textured shapes the game drew: screen area, stretch (native screen pixels for one texel of the
game's picture, the largest and the smallest direction) and the picture's name on the disc. A name of null is a picture the disc reader does
not know: made while the game runs, or described in a way it does not read."""
import json, os, re, runpy, struct, sys, time, zlib
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(W, 'tools', 'run')); sys.path.insert(0, os.path.join(W, 'tools', 'assets'))
from dbg import call, frames, hd_counts
import crash2_textures as ct
if len(sys.argv) < 2: sys.exit(__doc__)
SCENES = sys.argv[1:]; O = os.path.join(W, 'logs', 'name'); os.makedirs(O, exist_ok=True)
LEVEL = 0x8005F684; ASK = LEVEL + 4; TITLE, WARP = 0x3C, 0x02
def lid(): return int.from_bytes(bytes.fromhex(call('read_ram', addr=hex(LEVEL), len=4)['hex']), 'little')
def ok(r):
    if not r.get('ok'): sys.exit(f'FAILED: {r}')
    return r
def ask(want):
    for _ in range(4):
        call('write_bulk', addr=hex(ASK), hex=want.to_bytes(4, 'little').hex()); end = time.time() + 10
        while lid() != want and time.time() < end: time.sleep(0.2)
        if lid() == want: return
    sys.exit(f'FAILED: level {want:02X} never came')

disc = ct.Disc(os.path.join(W, 'ISO', next(n for n in os.listdir(os.path.join(W, 'ISO')) if n.endswith('.cue'))))
KNOWN = {}
for name, (w, h, semi, colours) in ct.textures(disc).items(): KNOWN.setdefault((w, h, tuple(colours)), name)
print('disc pictures', len(KNOWN), flush=True)

def vram():
    V = [0] * (1024 * 512)
    for y in range(0, 512, 128):
        for x in range(0, 1024, 128):
            h = bytes.fromhex(ok(call('vram_peek', x=x, y=y, w=128, h=128))['hex'])
            for row in range(128): V[(y + row) * 1024 + x:(y + row) * 1024 + x + 128] = struct.unpack_from('>128H', h, row * 256)
    return V

def s11(v): v &= 0x7FF; return v - 0x800 if v >= 0x400 else v
def textured(entries):
    """the textured shapes of a command list -> (screen corners, texel corners, clut word, page word, raw colour)"""
    off = (0, 0); area = (0, 0); page = 0
    for e in entries:
        op = int(e['op'], 16); c = [int(x, 16) for x in e['w']]
        if op == 0xE1: page = c[0] & 0xFFFF
        elif op == 0xE3: area = (c[0] & 0x3FF, c[0] >> 10 & 0x3FF)
        elif op == 0xE5: off = (s11(c[0]), s11(c[0] >> 11))
        elif 0x24 <= op <= 0x3F and op & 4:
            gouraud, quad = op & 0x10, op & 8
            step = 3 if gouraud else 2; n = 4 if quad else 3
            pts = []; uvs = []
            for i in range(n):
                at = 1 + i * step
                if at + 1 >= len(c): return
                pts.append((s11(c[at]) + off[0] - area[0], s11(c[at] >> 16) + off[1] - area[1])); uvs.append((c[at + 1] & 255, c[at + 1] >> 8 & 255))
            yield pts, uvs, c[2] >> 16, c[2 + step] >> 16, c[0] & 0xFFFFFF
        elif 0x64 <= op <= 0x7F and op & 4:
            x, y = s11(c[1]) + off[0] - area[0], s11(c[1] >> 16) + off[1] - area[1]; u, v = c[2] & 255, c[2] >> 8 & 255
            w, h = {0x60: (c[3] & 0x3FF, c[3] >> 16 & 0x1FF) if len(c) > 3 else (0, 0), 0x68: (1, 1), 0x70: (8, 8), 0x78: (16, 16)}[op & 0xF8]
            if w and h: yield [(x, y), (x + w, y), (x, y + h), (x + w, y + h)], [(u, v), (u + w - 1, v), (u, v + h - 1), (u + w - 1, v + h - 1)], c[2] >> 16, page, c[0] & 0xFFFFFF

def stretch(p, t):
    """one triangle: (screen area, largest and smallest screen pixels for a texel); None for no area"""
    (ax, ay), (bx, by), (cx, cy) = p; (au, av), (bu, bv), (cu, cv) = t
    area = abs((bx - ax) * (cy - ay) - (cx - ax) * (by - ay)) / 2
    if not area: return None
    d = (bu - au) * (cv - av) - (cu - au) * (bv - av)
    if not d: return area, 999.0, 0.0
    a = ((bx - ax) * (cv - av) - (cx - ax) * (bv - av)) / d; b = ((cx - ax) * (bu - au) - (bx - ax) * (cu - au)) / d
    c = ((by - ay) * (cv - av) - (cy - ay) * (bv - av)) / d; e = ((cy - ay) * (bu - au) - (by - ay) * (cu - au)) / d
    q = a * a + b * b + c * c + e * e; det = abs(a * e - b * c); root = max(q * q - 4 * det * det, 0) ** .5
    return area, ((q + root) / 2) ** .5, max((q - root) / 2, 0) ** .5

def picture_of(V, uvs, clut, page):
    """-> (place in video memory, width, height, depth, colours) of what the shape reads, cut as the disc reader cuts it"""
    depth = page >> 7 & 3
    if depth > 1: return None
    ppw = 4 if depth == 0 else 2; size = 16 if depth == 0 else 256
    left = min(u for u, v in uvs) // ppw * ppw; right = (max(u for u, v in uvs) // ppw + 1) * ppw
    top = min(v for u, v in uvs); bottom = max(v for u, v in uvs) + 1
    px, py = (page & 15) * 64, (page >> 4 & 1) * 256; cx, cy = (clut & 63) * 16, clut >> 6 & 511
    semi = page & 0x60 != 0x60; colours = []
    for y in range(top, bottom):
        for x in range(left, right):
            word = V[(py + y) * 1024 + (px + x // ppw) % 1024]; i = word >> (x % ppw * (16 // ppw)) & (size - 1)
            p = V[cy * 1024 + (cx + i) % 1024]
            colours.append(0 if p == 0 else (p & 0x7fff | (p & 0x8000 if semi else 0)) or 0x8000)
    return (px + left // ppw, py + top), right - left, bottom - top, depth, tuple(colours)

def png(path, w, h, colours, k=8):
    rows = []
    for y in range(h):
        line = b''.join(bytes(((c & 31) * 8, (c >> 5 & 31) * 8, (c >> 10 & 31) * 8, 255 if c else 0)) * k for c in colours[y * w:(y + 1) * w])
        rows += [b'\0' + line] * k
    ck = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ck(b'IHDR', struct.pack('>IIBBBBB', w * k, h * k, 8, 6, 0, 0, 0)) + ck(b'IDAT', zlib.compress(b''.join(rows))) + ck(b'IEND', b''))

def shot(name): ok(call('screenshot_hires', path=f'{O}/{name}.png'))
def step(n): ok(call('step', frames=n, wait=True))
def look(tag):
    asked, found = hd_counts(); frames(20); a, f = hd_counts(); print(f'{tag}: level {lid():02X}, HD pictures on {f - found} of {a - asked} draws', flush=True)
    ok(call('pause')); step(2)
    now = ok(call('frame'))['frame']; entries = []
    for k in (2, 1):
        r = ok(call('gpu_frame_dump', frame=now - k, count=65536)); entries += r['entries']
    shot(tag); V = vram(); shapes = {}; seen = set()
    for pts, uvs, clut, page, colour in textured(entries):
        key = (tuple(pts), tuple(uvs), clut, page)
        if key in seen: continue
        seen.add(key)
        xs = [x for x, y in pts]; ys = [y for x, y in pts]
        if max(xs) <= 0 or min(xs) >= 512 or max(ys) <= 0 or min(ys) >= 240: continue
        parts = [s for s in (stretch(pts[i:i + 3], uvs[i:i + 3]) for i in ((0, 1) if len(pts) == 4 else (0,))) if s]
        got = picture_of(V, uvs, clut, page)
        if not parts or not got: continue
        at, w, h, depth, colours = got; area = sum(s[0] for s in parts)
        one = shapes.setdefault((at, w, h, clut), dict(name=KNOWN.get((w, h, colours)), size=[w, h], vram=list(at), clut=clut, depth=depth, shapes=0, area=0.0,
                                                       most=0.0, least=0.0, box=None, biggest=0.0, tint=set()))
        one['shapes'] += 1; one['area'] += area
        one['most'] += sum(s[0] * min(s[1], 64) for s in parts); one['least'] += sum(s[0] * min(s[2], 64) for s in parts)
        one['tint'].add('%06X' % colour)
        if area > one['biggest']: one['biggest'] = area; one['box'] = [max(min(xs), 0), max(min(ys), 0), min(max(xs), 512), min(max(ys), 240)]
        if 'file' not in one:
            one['file'] = f'{tag}-{at[0]}-{at[1]}-{w}x{h}-{clut:04X}.png'; png(f'{O}/{one["file"]}', w, h, colours)
    out = []
    for one in shapes.values():
        one['most'] = round(one['most'] / one['area'], 2); one['least'] = round(one['least'] / one['area'], 2); one['area'] = round(one['area'])
        one['biggest'] = round(one['biggest']); one['tint'] = sorted(one['tint'])[:6]; out.append(one)
    out.sort(key=lambda o: -o['area'] * max(o['most'] - 1.5, 0))
    json.dump(out, open(f'{O}/{tag}.json', 'w'), indent=1)
    big = [o for o in out if o['most'] > 2]
    print(f'{tag}: {len(out)} pictures on screen, {sum(o["name"] is None for o in out)} unknown to the disc reader, {len(big)} stretched past 2x', flush=True)
    for o in out[:8]: print('   ', o['size'], 'area', o['area'], 'stretch', o['most'], o['least'], 'tint', o['tint'][:2], o['name'] and o['name'][:60], flush=True)
    used = ok(call('texture_filter'))['mode']; print(f'{tag}: texture filter in use {used}', flush=True)
    # the screen shows the picture drawn before: 6 VBlanks (three pictures of the game) after a change, or the shot is of the setting before
    for mode, word in ((0, 'nearest'), (1, 'bilinear'), (3, 'xbr')):
        ok(call('texture_filter', mode=mode)); step(6); shot(f'{tag}-{word}')
    was = ok(call('dithering'))['mode']; ok(call('texture_filter', mode=used)); ok(call('dithering', mode=0)); step(6); shot(f'{tag}-nodither')
    ok(call('dithering', mode=2)); step(6); shot(f'{tag}-finedither')       # 0 off, 1 the console's (on), 2 fine
    ok(call('dithering', mode=was)); step(2); ok(call('continue'))

call('turbo', enabled=1); limit = time.time() + 300
while lid() != TITLE or call('frame')['frame'] < 2600:
    if time.time() > limit: sys.exit('FAILED: the title never came')
    time.sleep(0.2)
call('turbo', enabled=0); frames(400)
if 'title' in SCENES: look('title')
if [s for s in SCENES if s != 'title']:
    saved = sys.argv; sys.argv = ['route.py', 'load']
    try: runpy.run_path(os.path.join(W, 'tools', 'run', 'route.py'), run_name='__main__')
    except SystemExit as e:
        if e.code not in (0, None): raise
    sys.argv = saved; call('clear_input'); call('turbo', enabled=0); frames(100)
    call('set_input', port=1, buttons=hex(0xFFFF ^ 0x8)); frames(8); call('clear_input'); frames(100)      # out of the pause menu
UP = hex(0xFFFF ^ 0x10)
for s in SCENES:
    if s == 'title': continue
    want = WARP if s == 'warp' else int(s, 16)
    ask(WARP); frames(600 if s == 'warp' else 300)
    if want != WARP: ask(want); frames(400)
    look(f'{s}-a')
    if want != WARP:
        call('set_input', port=1, buttons=UP); frames(200); call('clear_input'); frames(30); look(f'{s}-b')
print('NAME OK')
