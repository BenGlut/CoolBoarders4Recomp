# Cool Boarders 4 (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 233,184,336 bytes, MD5 0f7d8b831f43e79d5a831b1b412aec63, SHA-1 8d1dc7c120e084b94b6bf1feb6558f2af11a13d7, CRC-32 32a15662.
- Serial SCES-02283, volume . Program SCES_022.83: load 0x80010000, entry 0x8005A594, size 0x63800.

## Code

To be studied: other code files (`tools/study/scan_code.py`), overlays and their load addresses, frame step, pads.

- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x80073800, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4389. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh coolboarders4-gen tools/run/generate.sh
tools/heavy_lock.sh coolboarders4-build tools/run/build.sh
tools/heavy_lock.sh coolboarders4-first tools/run/run.sh build-release tools/run/first_run.py
```
