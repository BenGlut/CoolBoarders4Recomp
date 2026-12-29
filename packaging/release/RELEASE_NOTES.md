Cool Boarders 4 Recompiled 0.3.1. A repair of the HD textures; nothing else changes.

- What was wrong since 0.2.0: with HD textures on, the pack was made again at every start of the game. The launcher expected another version of the
  pack than the one its tool writes.
- For the same reason, a pack made by 0.1.1 was never replaced: its player did not get the newer pictures.
- Now the pack is made once, and again only when its pictures change.

Updating from 0.3.0: unzip over your folder, open the program of your disc and click "Generate & rebuild". Your saves, your mods and your pack stay.

Tried by scripts from the macOS kit on a Mac mini M4 (European disc, HD textures on, through the launcher's Play):
- A first start with no pack makes it (5 minutes here). The second start keeps it: the game ran after 4 seconds, no file of the pack changed.
- Updated over 0.3.0 with its pack: kept, the game ran after 6 seconds, no file of the pack changed.
- A pack marked as version 3 (the number of 0.1.1) was made again once, then kept.
- The 0.3.0 kit in the same test made its pack again at its second start: that is the defect.

The game and its engine are the same as in 0.3.0: play, speed and sound were measured with 0.3.0 and earlier and not again. 30 minutes of big air
events without a gap in the sound were measured with 0.1.1 (European disc).

Early version: no person has played it yet. A real controller is not tested. Windows and Linux kits are built by machines; a machine checks that the
Windows kit unpacks and starts, without a disc. This version was not set up or played on Windows or Linux.
