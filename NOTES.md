# Crash Bandicoot 2 (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 259,602,000 bytes, MD5 10dabebd6a3efc1e1e9db4f8f3b864cb, SHA-1 b077862d2c6e1b8060c2eae2fe82e708b228de7c, CRC-32 f5e2ec49.
- Serial SCES-00967, volume SCES-00967. Program SCES_009.67: load 0x80010000, entry 0x80049DC4, size 0x4F800.

## Code

To be studied: other code files (`tools/study/scan_code.py`), overlays and their load addresses, frame step, pads.

- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x8005F800, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4474. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh crash2-gen tools/run/generate.sh
tools/heavy_lock.sh crash2-build tools/run/build.sh
tools/heavy_lock.sh crash2-first tools/run/run.sh build-release tools/run/first_run.py
```
