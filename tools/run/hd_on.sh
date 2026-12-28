#!/bin/bash
# hd_on.sh: the build's HD pack, made from the disc with both passes if it is not there, and the mod switched on. For the coverage runs.
source "$(dirname "$0")/env.sh"; P=build-release/mods/texture-packs/SCES-00967-dualpass; ED=Europe; [ "$DISC" = 2 ] && ED=USA
"$PY" -I -B tools/assets/crash2_hdpack.py "$CUE" --out "$P" --ai --ai-cache work/ai || exit 1
echo $ED > "$P/edition.txt"; cat "$P/status.txt"
printf 'format_version = 2\n\n[[package]]\nid = "crash2.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "crash2.hd-textures"\nid = "hd-textures"\nenabled = true\n' > build-release/mods/state.toml
