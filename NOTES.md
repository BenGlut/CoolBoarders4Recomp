# Cool Boarders 4 (PAL and USA): notes

"Read" means read in the code or on the disc, "seen" means seen in the running game. All of the below is read (2026-12-28) unless it says seen.

## Discs

- Europe, SCES-02283: one data track, 233,184,336 bytes, MD5 0f7d8b831f43e79d5a831b1b412aec63. Program SCES_022.83: load 0x80010000, entry 0x8005A594, size 0x63800.
- USA, SCUS-94559: one data track, 228,329,808 bytes, MD5 0db300017b85779a26f560a128bddd3f. Program SCUS_945.59: load 0x80010000, entry 0x8005A220, size 0x63800.
- No CD audio. Nine files on each: program, CD.DAT, FRONTEND.BIN, MOVIE.BIN, INTRO.STR, 989STUDI.STR, IM.STR, DUMMY.STR, SYSTEM.CNF.
- No sign of LibCrypt in the plain code of either disc (no write to a debug register).

## Two editions, two programs

- 1 = Europe (`game.toml`, `generated/`, `Cool_Boarders_4_Europe`), 2 = USA (`Cool_Boarders_4_USA.game.toml`, `generated-disc2/`). `DISC=2` in front of a
  `tools/run` command takes the second one. A player needs one of the two.
- Both programs are built the same day from the same sources, but they are not the same code: 623 functions in Europe's, 618 in the other
  (`tools/study/two_programs.py` pairs by order and so cannot map addresses here; an address is found again in each). Europe's was compiled on
  11 January 2000, the American one on 3 October 1999.
- CD.DAT: an archive with a u32 offset table (71 members). 69 members are the same on both discs; member 1 and member 70 (the large one, almost the
  whole file) differ. FRONTEND.BIN, MOVIE.BIN differ.
- Save names differ (BESCES-02283 and BASCUS-94559): a save does not go from one edition to the other.
- Languages: no text in another language found in the program, the two overlays or CD.DAT of either disc. To be seen on the screen.

## Code

- Code is in three files only (`tools/study/scan_code.py`): the program, FRONTEND.BIN and MOVIE.BIN. Compressed code would not be seen by it.
- FRONTEND.BIN and MOVIE.BIN are loaded at 0x800AB000, one at a time, above the program (end 0x80073800): the `jal` targets fall on function starts
  at that base only. Recipes: `aot/overlays.json`, `aot/overlays-disc2.json`.
- VSync: 0x8005C06C (Europe), 0x8005BCF8 (USA). Two calls ask for 2 VBlanks (0x80010A6C and 0x80012550 in Europe): likely a new picture every other
  field, 25 a second in Europe and 30 in the USA. To be measured.
- gp: 0x800723A0 (Europe), 0x80071EE0 (USA).
- Neither program reads the BIOS region letter, so OpenBIOS cannot turn the European game to 60 Hz that way.

## Players

The menus have texts for controller 1 and 2 and a list that goes up to PLAYER 4. How four players share the pads (in turns or with a multitap)
is to be seen in the running game.

## Commands

Heavy jobs go through the queues (`tools/heavy_lock.sh` here, `shared/pool.py` for the Mac minis). Debug port 4389. The discs are read from `ISO/` and
`ISO/USA/`, which git ignores. `tools/run/farm.sh first` does everything from the discs on one machine.

```bash
tools/heavy_lock.sh coolboarders4-gen tools/run/generate.sh
tools/heavy_lock.sh coolboarders4-build tools/run/build.sh
tools/heavy_lock.sh coolboarders4-first tools/run/run.sh build-release tools/run/first_run.py
```
