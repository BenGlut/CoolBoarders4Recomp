# Cool Boarders 4 (PAL and USA): notes

"Read" means read in the code or on the disc, "seen" means seen in the running game. The first sections are read (2026-12-28) unless they say seen.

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

## Seen in the running game (2026-12-28)

- Both discs: publisher logos, intro video, title, main menu. 49.9 VBlanks a second in Europe, 59.8 in the USA. English on both. The race display
  reads TIME and KPH in Europe, G-SHOCK and MPH in the USA.
- Both overlays run as native code on both discs: 7 interpreted instructions, no unknown dispatch.
- Europe: ONE PLAYER, then name entry, game type (single event, practice, tournament, trickmaster, statistics), difficulty, mountain (Vermont,
  Colorado, France, Japan, Alaska), event (down hill, slope style, half pipe, big air, CBX, special), rider type, rider, board, stance, loading, race
  with its pause menu.
- Save (Europe): options menu, SAVE OPTIONS, "Save records&options file?", a block of card 1, "Saved successfully". At the next start the game loads it
  by itself ("Records & options autoloaded") and waits for CROSS. The card file holds BESCES-02283.
- Save (USA): the same, BASCUS-94559, read back after a restart.
- Big Air, both discs: the jump, the finish gate, the replay screen (CROSS replays, TRIANGLE goes on). The OpenGL and software renderers draw the same
  pictures there. No sound gap with OpenGL.
- Down hill, Europe, 7 minutes without steering: no unknown code, no sound gap; the rider ends up stuck in a gully and never reaches the finish.
- New pictures a second in an event (Big Air): 24.7 in Europe (one every 2.01 VBlanks), 29.9 in the USA (2.00). The time limit of a Big Air run
  reads 36 s in Europe and 30 s in the USA, both 900 pictures: it looks as if Europe plays the same steps at 25 a second, so 17 % slower. Not timed
  against a clock yet. The American disc is the better choice for a player.
- A whole event, both discs: three Big Air runs, "Big Air results", then "Save records&options file?" (Europe: "Saved successfully").
- Screen shown by the front end: a pointer at 0x800D5D98 (Europe) and 0x800D62B0 (USA), see `tools/run/cb4.py`.

To check:
- The first race walk had 4 sound underruns in the race; none in the 7-minute run or in Big Air since (`tools/run/route_race.py` writes the time of each).
- Big Air, Europe, build8: 3 sound gaps in 107 s (USA: 0). The routes use the stand-in sound device, to be measured again with a `measure` job.
- In two pictures of that walk, at 0:26 and 0:27 of the race, a tree close to the camera and the left edge are drawn as large blocks. Not yet
  compared with the software renderer.

## Pictures on the disc (2026-12-28, Europe)

Found by asking the running game what it sends to the video memory (`tools/run/vram.py`, engine command `hd_uploads`) and searching those bytes on
the disc. Read by `tools/assets/cb4_textures.py`.

- Pictures are stored as the video memory takes them: x, y, width in 16 bit words, height (4 x u16), then the words.
- Member 70 of CD.DAT holds a table; its 8th part is one long file with the mountains one after the other. Per mountain: textures (0,256,1024x192,
  8 bits; 32 x 32 tiles on the left half of rows 0-159, signs and people on the right), panorama (0,448,1024x64)
  and its palette (640,250,384x1), then a sheet with its own small palettes (896,0,128x250).
- The textures' 256-colour palette sits at a place of its own in each mountain's block (rows 0 to 160, at x a multiple of 16): the tool takes
  the window that gives the smoothest picture. Checked on the 33 mountains of the European disc; a fixed row 160 gave wrong colours on some.
- Front end: backgrounds (0,256,256x240 words = 512x240 dots), each after its palette (0,511,256x1); one sheet of 753x257 words at (256,256) that
  holds letters, icons and their palettes.
- Riders: members 1-69 that are packed (u32 size, u32 unpacked, zlib without its check) and start with a (0,0,64x250) picture; their second part
  is 384 colours a row, the first 256 a palette. The game sends the top 64 rows a second time, so the pack holds that piece too.
- Letters, icons and the race's counters: each rectangle has its own palette. `tools/assets/cb4_rects.py` lists the rectangles the game drew
  (coordinates only, made by `tools/run/route_rects.py` and `vram.py`). Where the palette cannot be told from the disc, the pack holds an index
  picture that follows any palette.
- HD pack on the European disc (2026-12-28): in the race, every textured draw takes an HD picture (68,000 to 116,000 a view); menus 87 to 100 %.
  What stays original: pieces under 8 dots wide or high (the clock's digits and the figures of the bar, 6 x 7).
- The boxes of the top bar and the riders' names (12 high, 0.3.0): their edges are a dot wide and Scale2x turns their letters into lumps, so they
  are "soft" (common `dualpass.py`, commit da51568): the AI takes a Catmull-Rom x2 of the disc's dots instead of pass 1 (`hero/hd-bar.png`).
  A dot the AI made brighter than the disc's grey then took the box's blue as the nearest entry: `art.kinds` keeps grey texels to grey entries.
  The names are listed by hand in `cb4_hdpack.py` (`NAMES`): a capture only sees the riders of its run. European sheet: 20 names, American: 16.
  Counts: `docs/hd-coverage.json`.
- CD.DAT member 1 (0.3.0): the pictures that the front end unpacks one at a time (the game calls them "RLE pictures"; they are zlib): 13 event
  signs (182 x 158), 46 boards on the European disc and 44 on the American (200 x 100), and 12 to 14 small ones, all 256 colours. A table of
  offsets; each entry: u16 width, u16 height, u8 1, 3 bytes, the palette, u32 size packed, u32 size unpacked, zlib without its check.
  `vram.py` and the upload hashes showed them (91 x 158 words is 182 dots wide).

- The American sheets of letters and icons are laid out differently from the European ones: each disc has its own tables in `cb4_rects.py`
  (`tools/run/farm.sh rects`, then `tools/assets/rects_from_capture.py`). Up to 0.1.1 the American disc used the European tables; with its own, the
  words of its pause menu are in HD.
- The thin dark marks above SOUND and RESTART (noted in 0.1.1) show in the 1x copy of the video memory, which keeps one dot in sixteen of the picture
  (`logs/walk`), not in the picture at 4x (`logs/stills`, what the player sees). Judge HD on the second one.

## Players

With one pad TWO PLAYER and FOUR PLAYER are greyed; with two pads both can be chosen (the engine has two ports, and the kit declares 2 players).
`MODES="two four tourney" tools/run/farm.sh modes` plays them (European disc, `tools/run/route_modes.py`):

- Two players: split screen, each rider picked with their own pad, down hill to the results, records saved.
- Four players: down hill with the same two pads, the riders two by two in turn, to the save of the records.
- Tournament (easy, the first mountain): five events, the standings after each, "final tournament standings", then the game asks for the game type again.
  The script never steers, so it ends fourth: nothing further is unlocked, and the later mountains of a tournament are not tried.
- Without a window (`GAME_WINDOW=--headless`) the game runs about eight times faster: a tournament fits in one job. No speed or sound counts there.
- The save asks "overwrite file?" with NO selected: the script sees the loop of screens and presses UP first.

## Plan after 0.1.0

1. Done for 0.1.1: the five events of single play reach their results without steering (`tools/run/farm.sh tour`, European disc). Done for 0.2.0: the
   tournament, two and four players, the American disc's own letters in HD. Left: the pace of both editions against a clock.
2. 0.3.0: `dithering = "off"` in both editions (rule C92: the grid shows as a checkerboard on the snow at 4x; off shows no bands). Engine
   315e3cd6 (HD kept after a save state).
3. Other mods.

## Commands

Heavy jobs go through the queues (`tools/heavy_lock.sh` here, `shared/pool.py` for the Mac minis). Debug port 4389. The discs are read from `ISO/` and
`ISO/USA/`, which git ignores. `tools/run/farm.sh first|look|routes` does everything from the discs on one machine.

```bash
tools/heavy_lock.sh coolboarders4-gen tools/run/generate.sh
tools/heavy_lock.sh coolboarders4-build tools/run/build.sh
tools/heavy_lock.sh coolboarders4-first tools/run/run.sh build-release tools/run/first_run.py
```
