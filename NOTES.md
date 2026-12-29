# Crash Bandicoot 2 (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 259,602,000 bytes, MD5 10dabebd6a3efc1e1e9db4f8f3b864cb, SHA-1 b077862d2c6e1b8060c2eae2fe82e708b228de7c, CRC-32 f5e2ec49.
- Serial SCES-00967, volume SCES-00967. Program SCES_009.67: load 0x80010000, entry 0x80049DC4, size 0x4F800.

- Second European disc (`ISO/EuropeEDC/`): same game program. `verify-disc` accepts it through `known_boot_sha256` (run 2026-12-28).
- American disc (`ISO/USA/`, SCUS-94154, entry 0x80049B2C): the second program (`Crash_Bandicoot_2_USA.game.toml`, `generated-disc2/`, `disc-facts-usa.json`); see American program.

## Files (read, 2026-12-28)

- 86 files: `SYSTEM.CNF`, the program, and 42 pairs `.NSD` / `.NSF` in `S0` to `S3`. No XA, no STR, no CD audio, no other code file.
- All 3435 pages of the level files are plain (magic 0x1234, none compressed): 2002 normal, 541 textures, 140 sound, 164 wave banks, 588 speech.
- Music: sequences and instrument banks inside the level files (entry types 13: 82, 14: 164), played by the sound chip. Voices: type 20 entries.
  So music and sound need no disc stream and no MDEC.

## Code (read)

- **Overlays:** no code file besides the program, so no `aot/overlays.json`. As in Crash 3, the level scripts (GOOL) hold machine code:
  113 of 181 different scripts, 4844 pieces, 894 different, 72248 words, median 15, largest 213, none with an absolute jump.
  The interpreter runs it (Crash 3: under 0.1 % of the machine). `tools/study/nd_scripts.py native <extracted disc>`.
- Pads: `InitPad` and `StartPad` (BIOS B0 0x12, 0x13) from 0x8004A4FC.
- Frame step (read, not tried): 0x80016968 waits for one VBlank, then 0x8001698C (`sltiu v1, 0x1E`) waits for a second one when less than 30
  ticks passed since the last picture (0x8003C13C minus the buffer's 0xC). Hence 24.9 pictures a second on PAL. The ticks elapsed are kept
  at 0x8006CEB4. Skipping the second wait should give up to 49.75 pictures; anything the game counts per picture (script waits, animations)
  would then run twice as fast. To try: patch that one test and compare a timed animation and a timed walk.

## Languages (read)

English, French, German, Spanish, Italian: all on one disc, chosen in the title menu ("LANGUAGE: ..."), as in Crash 3. The menu texts are in
`S3/S000003C.NSF`; save and pause texts are in the other level files.

Seen (2026-12-28, Mac mini (M6), `route.py lang 1` to `4`): for Spanish, French, German and Italian, the title menu, then New Game, Cortex's
scene, the intro level and its pause menu in that language; sound audible, no underrun, 0 unknown calls. Spanish also shows on Load Game.
The voices were not listened to. A loaded save brings back the language it was made with. Level 0x1C is already the number during Cortex's
scene; the intro level comes about 3000 VBlanks later.

## Saves (read)

Memory card; the card code and the name `BESCES-00967` are in the program itself (Crash 3 has them in a separate file). The title menu has
LOAD GAME. Tried on both programs (below). The American program writes `BASCUS-94154`.

## Memory (seen, 2026-12-28)

| Address | What |
|---|---|
| 0x8005F684 (copy at 0x80067824) | number of the loaded level, the number of its file: 0x3C title, 0x1C intro level, 0x02 warp room, 0x1E Turtle Woods. American program: 0x8005F3EC (copy 0x8006758C), found by matching the code that reads it, then seen running |

## Seen in the running game (2026-12-28, Mac mini (M4), project build, by script)

- Legal screens, logos, title with its menu in English, New Game, Cortex's scene, the intro level (played to its end with save states:
  `tools/run/pad.py`), the warp room. 0 unknown calls. 3.2 million instructions in the interpreter after the intro level. 24.9 new pictures a
  second at 50 VBlanks (`perf`), no sound underrun.
- Save: the LOAD/SAVE screen is between Crash Dash and Turtle Woods in the first warp room (from the start: left 48 frames, up 70). SAVE GAME,
  an empty slot, the name, DONE. The card then holds `BESCES-0096700375965` (name ABC).
- Load after a restart (`tools/run/route.py load`, Mac mini (M6), a new build from the commit 0b97bc1): title, Load Game shows ABC, the warp
  room, Turtle Woods (level 0x1E), walking. Sound audible in the warp room and the level (spu_out peak 32766), 0 underruns, 0 unknown calls,
  24.9 pictures a second. Music and effects are not told apart by these counts, and nothing was compared with the original.
- One small piece of the level scripts' code cannot be compiled while the game runs ("2 unsupported") and stays in the interpreter.
- A player build has no sound dump (`audio_wav`): `audio_stats` counts the audible frames; a `build.sh measure` program writes the WAV.

## American program (seen, 2026-12-28, Mac mini (M6), by script)

- Generated and built beside the European one (two-program layout); the European load route still passes with that layout.
- First run: legal screens, logos, title (NEW GAME and LOAD GAME only, no language line), New Game, warp room. 60.3 VBlanks a second,
  43 pictures (41 different), 0 unknown calls.
- Save, restart, load: `DISC=2 tools/run/run.sh build-release tools/run/route.py save`, then `load`. Name ABC written, then read back: warp
  room, Turtle Woods (level 0x1E), walking, pause menu. Warp room and level: peak 32766, 0 underruns, 0 unknown calls.
  The walk to the LOAD/SAVE screen is 42 frames left (48 on the European disc), then up.
- Nine small pieces of the level scripts' code cannot be compiled while the game runs and stay in the interpreter.
- Not measured on this disc: new pictures a second.

## Copy protection

Master Recomp's scan of the three discs found only random hits in level data. To be looked at again in memory once the game runs.

Seen (2026-12-28, `tools/run/cdcmds.py` on the diagnostic build, title, New Game, warp room, levels 1E, 0F, 17): no GetlocP (0x11) and no
GetlocL (0x10) command among the drive commands: no LibCrypt test runs there.

- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x8005F800, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Level request (seen, 2026-12-28)

Writing a level id to 0x8005F688 (US 0x8005F3F0) makes the game load it; -1 = none (the game writes it at 0x80038060). Used by the test
scripts (`tools/run/coverage.py`, `soak.py`, `film.py`), never by a player. Turtle Woods = 0x1E, warp room = 0x02, title = 0x3C, intro = 0x1C.
On the disc (`S0`..`S3`, one NSF each): 02 03 06-0A 0C-13 15-29 2D-30 3B 3C. Asking for one that is not there (0x14) leaves a black, silent
game whose pictures stop: a fault of the test, not of the game.

Turtle Woods was played from its start to the warp room by `tools/run/search.py` (save states; the two jumps onto the exit platform by
hand-written inputs, see its header): the game then showed the Cortex hologram of the warp room. 0x80060A8C is the camera's place, not
Crash's. Snow Go (0x1D) is not finished: the search stops at the first water.

## HD textures (measured, 2026-12-28, engine cd28d4b4, Mac mini (M6))

Common tool `tools/assets/dualpass.py` (hdtool 0e82db64), one picture a texture: 12524 pictures (12525 for the American disc), both passes (the second on the Apple M6),
170 s in all. Share of the textured draws replaced: start and title 221469 of 231274 (95.8 %), New Game scene 394433 of 394609, warp room
214599 of 214599; 27 levels at their entrance 97.0 to 100 %.
With the kit of e18c16d: start 99.2 %, menus of the five languages 100 %, warp room and levels 03, 06, 09, 1E 99.9 to 100 %
(`docs/hd-coverage.json`, applied draws).
Missed at first, found by dumping what the start draws: the triangles (their description ends with two bytes that mean nothing; the reader now
cuts the three corners as well as the four). Still partly original: two text strips of the start screens (272x16 and 232x16).

## Kit (2026-12-28)

macOS kit of e18c16d built by `shared/mac_kit.sh` on a Mac mini (M6): SHA-256 3f0c6d61…, audit passed. Tests of the kit: `tools/run/kit.sh`
(set-up from the zip by clicks, save, HD, load; 30-minute run with `soak.py`), film with `tools/run/film.py`.

Measured on this kit, set up from its zip, Mac mini (M6):
- set-up, save, second start with HD Textures, load, Turtle Woods: passed; 0 sound gaps, 0 unknown code;
- 30.0 minutes in 15 levels and the warp room (a new level every 2 minutes, random moves): 49.70 VBlanks a second in the slowest half minute, 0 sound gaps,
  0 unknown dispatches, 1053 MB at the end.
- music of the title menu against the disc's own notes, played again by a second small model of the sound chip (`tools/run/loudness.py` in
  `build-measure`, then `loudness_check.py`, from the Crash Bash port): 177 notes, model -15.2 dB, the game's 24 voices -15.4 dB, 0.2 dB apart.
Level 0x29 is the ending and the credits, not a level to walk in. In the long run its last minute was silent (no sound gap, pictures going
on); two replays of the same level (standing, then pressing buttons; pressing from the start) had sound to its end and went back to the warp
room, so it was not reproduced.
**0.1.0's pictures and film had no HD textures** (found for 0.2.0): `stills.py` switched the pack off and on before each picture and
`film.py` played from a save state; after either the engine draws no HD picture and says nothing (counts in the README's limit: matched 0 of
17333). That is also why the floor and the life-bar face of the Cortex fight looked coarse. Retaken: stills with every textured draw on an
HD picture, the film with 774181 of 774479; both tools now fail under 98 %. The floor stays a small tile of the game stretched wide.
Film (`tools/run/film.py`, `hero/main`, never in git): Turtle Woods, 1500 pictures, 30.16 s of sound, 4x, HD textures, 0 unknown dispatches.
The game makes 49.75 pictures a second (progressive PAL): encode at 199/4. The first move lists fell into the hole about 20 s in.
Film beside the original (2026-12-29, `hero/take-0.2.0/{hd,original}`, engine c0a9650d, the 0.3.0 one): HD and dithering off beside the
disc's textures with the console's dithering, 1500 pictures a side, camera apart 0 on all of them, HD pictures on 761135 of 761425 draws, 0
unknown dispatches. Both plays load one save state made in the warp room: two plays entered anew differed on 1448 of 1500 pictures, and on the
0.2.0 engine a state load left HD on 83991 of 761450 draws.
Dithering (rule C92, 2026-12-29, `name.py title warp 1E 1B 0A`, HD on, engine c0a9650d): off is the default of both configs. On (the
console's) shows as a four pixel checkerboard at 4x, on dark walls, water and fog most; fine keeps the console's 15 bits a colour (25 green
levels in a patch of water, 24 with on) with a smaller pattern; off keeps the full colour (146 levels in the same patch), no band seen.

Blinking (2026-12-29, `tools/run/blink.py` on that film, Turtle Woods only): 742 different pictures (the game draws one for two screen
pictures), dots that change and come straight back 1.31 % in hd/ and 1.23 % in original/, the worst picture 491 dots more in hd/ (0.28 %
of it). The six worst looked at: no picture of the game blinks; the difference is the sharper ground and grass while the camera moves.

0.1.0 is public with three kits. The Linux kit installed and played to Turtle Woods on a fresh Ubuntu 24.04 (software rendering, 15 minutes).
The two pieces that ran interpreted there (0x800D4B6C, 0x800EDCD0, "1 unsupported") are pieces of the level scripts' code. Seen on the
macOS captures of the same kind (0x80146654, 0x8016CA54): a `jalr s5, ra` is followed by script bytecode and the compiler reads that data
as instructions (words like 4DE25800, 46404281). The Linux bytes themselves were not kept. Nothing is lost: the interpreter runs them.
The first start with HD Textures switched on prepares them in the launcher (about 2 minutes on this Mac), then PLAY starts the game.

## Kit 0.2.0 (2026-12-29)

macOS kit of 95fbc86 (`shared/mac_kit.sh`, pool), measured set up from its zip on a Mac mini (M6):
- set-up by clicks, save, second start with HD Textures, load, Turtle Woods: passed;
- HD counts (`docs/hd-coverage.json`): 99.1 % at the lowest, 35 level ids entered by number from the warp room, each counted on arrival and
  after walking. Crash answers the pad after entry by number (the camera moved, or he died and came back), so portals are not needed here.
  `coverage.py levels` stops at 2E: the warp room does not come back from it;
- 20 minutes, 10 levels (`kit.sh soak`), twice: 49.71 then 49.70 VBlanks a second in the slowest half minute, 0 unknown dispatches; sound
  gaps 1 (at 529 s, level 0x23) then 0.
`kit.sh` now only talks to, and only stops, a game started from the kit's own folder: once another program held port 4474 and the script
read its memory.

## Kit 0.2.0 over the public 0.1.0 (2026-12-29)

`kit.sh update` on SKYNET: the public macOS zip of 0.1.0 (sha256 5e89aa78...) set up, HD on, a save on the card and a save state, then
the kit of 45c480a (sha256 f6b64dc2...) unpacked over the folder:
- the launcher asks for Generate & rebuild, the program is 0.2.0, settings and mod choice unchanged;
- the card: unpacking changes nothing; after the first start only frame 63 (the write-test frame) differs, directory and saves identical;
- the old save state loads (tried once), HD Textures on with 12524 pictures, the save loads from the card into Turtle Woods;
- five minutes: 5 sound gaps in the run taken beside other jobs, then 0 gaps and 49.73 VBlanks a second in the same five minutes taken
  alone (`pool.py measure`).

## Kit 0.3.0 (2026-12-29)

macOS kit of 2ae0401 (`shared/mac_kit.sh`, pool), Mac mini (M6):
- set-up by clicks, save, second start with HD Textures, load, Turtle Woods: passed. A first run missed the save: the script's walk is timed
  by the host and stopped beside the LOAD/SAVE screen; `route.py` now looks at the camera and steps closer;
- HD counts (`docs/hd-coverage.json`): 99.95 % over 77 scenes, 35 level ids;
- a save state with HD Textures on: 72811 of 72811 draws in HD after loading it, in the same run and after a restart (`hdstate.py`);
- over the public 0.2.0 (`kit.sh update`): rebuild asked, card and settings kept, an old save state loads without its HD pictures until the
  next level (13 % of the draws), five minutes 49.73 VBlanks a second, 0 sound gaps;
- 20 minutes, 10 levels (`kit.sh soak`, alone): 49.73 in the slowest half minute, 0 sound gaps, 0 unknown dispatches, 1029 MB at the end.
  Real play (rule C98): the camera moved in a level for 14.3 of the 20 minutes, sound heard 1056 s. The nine pictures (one every two
  minutes) show Crash alive, mostly in or near the entrance chamber: random moves do not get far. Deaths are not counted: the lives value
  (times 256, at 0x800AD8D4 in Turtle Woods) is at another address in other levels.

## Stretched pictures (seen, 2026-12-29, Mac mini (M6))

`tools/run/name.py` names every picture on screen from the game's drawing list and says how far each is stretched. Eight views (title, warp
room, levels 07, 1E, 1D, two moments a level): every picture known to the disc reader and drawn with its HD picture. What looked coarse is
stretch: the red floor of the fight against Cortex is the hazard stripe, 16x8 texels tinted red, 11 screen pixels a texel; rails are 4x32
gradients stretched 45 to 53 times along their even direction. The engine's bilinear filter (1) smooths them; HD Textures asks for it.
Its "stable" filter draws as nearest unless the geometry correction is on. As it was, the bilinear filter read the black of an HD picture's
empty dots and drew a dark line around cut-out leaves: cured in the engine (branch hd-filter-holes, framework_pins.txt); a change of the pack
cannot cure it (the leaves are see-through pictures, whose empty dots must stay four zeros). The screen shows the picture drawn before: after a change of
filter, wait three pictures of the game (6 VBlanks) before a screenshot, or it shows the old setting.

## Commands

Every generate, build and game run goes to the Mac minis through the shared line (rules C66, C69, C71), in the background; `N` is the common
notes folder. Debug port 4474. The disc is read from `ISO/`, which git ignores.

```bash
python3 -I "$N/shared/pool.py" build . crash2-build 'tools/run/generate.sh && tools/run/build.sh && tools/run/run.sh build-release tools/run/first_run.py 200 60' logs
# American program: the same scripts with DISC=2 in front of each.
```
