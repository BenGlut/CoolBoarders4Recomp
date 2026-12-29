<p align="center"><img src="docs/logo.svg" width="420" alt="Cool Boarders 4 Recompiled"></p>

<h1 align="center">Cool Boarders 4 Recompiled</h1>

<p align="center">
  <b>The 1999 PlayStation snowboard game, running as a native program on your computer.</b><br>
  No BIOS to find. Built from <i>your own</i> disc.
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/cool-boarders-4/"><img src="docs/readme/site.svg" width="460" alt="Visit the game page: videos, features and install guide"></a>
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/cool-boarders-4/install/macos/"><img src="docs/readme/macos.svg" height="44" alt="Install on macOS"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/cool-boarders-4/install/windows/"><img src="docs/readme/windows.svg" height="44" alt="Install on Windows"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/cool-boarders-4/install/linux/"><img src="docs/readme/linux.svg" height="44" alt="Install on Linux"></a>
  <a href="https://discord.gg/Ad9BwSzctP"><img src="docs/readme/discord.svg" height="44" alt="Join the Discord"></a>
</p>

<p align="center">
  <a href="https://github.com/BenGlut/CoolBoarders4Recomp/releases/latest"><img src="https://img.shields.io/github/v/release/BenGlut/CoolBoarders4Recomp?label=version&color=e8820c" alt="Latest version"></a>
  <a href="https://github.com/BenGlut/CoolBoarders4Recomp/releases"><img src="https://img.shields.io/github/downloads/BenGlut/CoolBoarders4Recomp/total?color=555" alt="Downloads"></a>
</p>

<p align="center">
  <img src="docs/readme/hero.webp" alt="A rider goes down a snowy mountain past two others, a wooden cabin and frosted trees" width="760">
</p>

<p align="center"><sub>Recorded from this port, at four times the console's resolution with HD textures on.</sub></p>

> [!IMPORTANT]
> **You need your own copy of the game.** This project contains no game code or data
> from the disc. The game is built on your computer from your disc image.

## Contents

- [What it looks like](#what-it-looks-like)
- [What works](#what-works)
- [Play in four steps](#play-in-four-steps)
- [Controls](#controls)
- [Troubleshooting](#troubleshooting)
- For developers: [build from source](#build-from-source), [framework](#framework)
- [Credits](#credits), [license](#license) and [legal](#legal)

## What it looks like

| | |
|:---:|:---:|
| <img src="docs/screenshots/menu.jpg" alt="The main menu: one, two or four players, options, credits"> | <img src="docs/screenshots/board.jpg" alt="The choice of the board, with its speed, response and stability"> |
| <img src="docs/screenshots/riders.jpg" alt="The start of a run, with two other riders"> | <img src="docs/screenshots/cabin.jpg" alt="A turn between frosted trees and a wooden cabin"> |
| <img src="docs/screenshots/fall.jpg" alt="A fall, the board in the air"> | <img src="docs/screenshots/slope.jpg" alt="Fast down a narrow part of the slope between fences"> |

<p align="center"><sub>Pictures from this port: European disc, four times the console's resolution, HD textures on.</sub></p>

## What works

| | |
|---|---|
| **Two editions** | European disc (SCES-02283) and American disc (SCUS-94559), one program for each. The American one shows about 30 new pictures a second, the European one about 25: take the American disc if you have both |
| **Events** | Down hill, slope style, half pipe, big air and CBX, each played to its results by script on the European disc; big air on the American one too. A whole tournament played to its final standings on the European disc |
| **Speed and sound** | Big Air events from the macOS kit at the console's speed, without a gap in the sound: five minutes with this version, 30 minutes with 0.1.1, whose engine differs from this one only in the HD textures (European disc, four times the console's resolution) |
| **Memory card** | Options and records saved, then loaded after a restart, on both discs |
| **HD textures** | Made on your computer from your own disc: mountains, skies, riders and menus. Off until you switch them on in the launcher's **Mods** page. Only the small figures of the clock and of the top bar stay as on the disc |
| **Several players** | Two and four players, each played through a down hill race to the save of the records by script on the European disc, with two controllers; not tried by a person |
| **BIOS** | None to find: the free OpenBIOS is built in |

This is an **early version**. Scripts played it on macOS (Apple Silicon); no person has played it yet, and a real controller
is not tested. On a Windows 11 PC (Core i5-6500, Intel HD Graphics 530) a script built the 0.1.1 kit, went through the menus and down the start of a slope (speed and sound were not measured there). Linux: installed from the kit on a fresh Ubuntu 24.04 (x86-64) with the packages below; the game starts.
Speed, sound and a graphics card were not tested there. [NOTES.md](NOTES.md) says what is known.
Tell us how far you get: [open an issue](https://github.com/BenGlut/CoolBoarders4Recomp/issues) with your system and the place
in the game.

## Play in four steps

### 1. Download the game for your system

macOS (Apple Silicon), Windows 10 / 11 (64-bit) and Linux (x64): take the zip of your system on the
**[latest release page](https://github.com/BenGlut/CoolBoarders4Recomp/releases/latest)** and unzip it into a folder of its own.

### 2. Have your disc image ready

One of these two discs, as a `.cue` file with its `.bin` file beside it:

| Disc | Number on the disc | Name of the image | Program to open in step 4 |
|---|---|---|---|
| Europe | **SCES-02283** | `Cool Boarders 4 (Europe)` | `Cool_Boarders_4_Europe` |
| America | **SCUS-94559** | `Cool Boarders 4 (USA)` | `Cool_Boarders_4_USA` |

To make an image from your own disc, use [redumper](https://github.com/superg/redumper) with a CD drive.

### 3. Install the build tools (once)

The game is compiled on your computer, so it needs a C compiler and a few tools.

| System | What to do |
|---|---|
| **macOS** | Open **Terminal** and run the two lines below. The first one opens an Apple installer: click *Install*. The second needs [Homebrew](https://brew.sh). |
| **Windows** | Nothing: the kit fetches its own tools. |
| **Linux** | Debian or Ubuntu: run the last block below. Other systems: the same packages from your package manager (`python3` 3.11 or newer). |

```bash
xcode-select --install
```

```bash
brew install cmake ninja python
```

```bash
sudo apt install build-essential cmake ninja-build pkg-config python3 zlib1g-dev \
  libgl1-mesa-dev libopengl0 libx11-dev libxext-dev libxrandr-dev libxcursor-dev \
  libxfixes-dev libxi-dev libxss-dev libxtst-dev libxkbcommon-dev libwayland-dev \
  wayland-protocols libdecor-0-dev libasound2-dev libpulse-dev libudev-dev
```

### 4. Start the game and let it build itself

1. In the folder you unzipped, open the program of your disc: **`Cool_Boarders_4_Europe`** or **`Cool_Boarders_4_USA`**
   (`.exe` on Windows).
2. In the setup window, click **Browse Disc** and choose your `.cue` file. Leave the BIOS as it is.
3. Click **Generate & rebuild…** and wait a few minutes.
4. The launcher opens by itself. Click **Confirm BIOS and Disc**, then **▶ PLAY**.

Your saves are the memory card files in the folder you unzipped: in **`saves`**, or in **`build-release/saves`** if you changed
settings in the setup window. Keep a copy of them before you change version.

> [!TIP]
> **macOS says the app "cannot be opened" or "is damaged"?** The download is not signed by Apple. In Terminal, run this once
> on the folder you unzipped (adjust the path), then open the game again:
> ```bash
> xattr -dr com.apple.quarantine ~/Documents/CoolBoarders4
> ```

## Controls

The buttons of the original pad, on the keyboard. What they do is what the game's own screen **Options → Controller 1** shows:

| Pad | Key | On the ground | In the air |
|:---:|:---:|---|---|
| D-pad | Arrow keys | Steer; down: speed crouch | |
| Cross | `X` | Powerup, jump | Board grabs |
| Square | `Z` | Hard carve | Tweak grabs |
| Circle | `S` | | Flips |
| Triangle | `A` | Railslide, handplant | Railslide, handplant |
| L2 | `E` | Slow down | Spin left |
| R2 | `R` | Fakie switch | Spin right |
| L1 / R1 | `Q` / `W` | Punch left / right | Punch left / right |
| Select / Start | Right `Shift` / `Enter` | Start: pause | |

Every key can be changed in the launcher's **Controller** page.

## Troubleshooting

<details>
<summary><b>The build does not accept my disc</b></summary>

Each program takes its own edition: SCES-02283 for the European one, SCUS-94559 for the American one. Choose the `.cue` file,
not the `.bin`.
</details>

<details>
<summary><b>"No module named 'tomllib'", or the setup stops at once</b></summary>

Python is too old: it must be 3.11 or newer, and the one that comes with macOS is not. Install a newer one with
`brew install python`, then open the game from a new Terminal window.
</details>

<details>
<summary><b>Still stuck?</b></summary>

[Open an issue](https://github.com/BenGlut/CoolBoarders4Recomp/issues) with your system, the step where it stops and the last
lines shown in the terminal.
</details>

## Build from source

The kit is the simple way to play. To work on the project, with the tools of step 3:

```bash
git clone --recursive https://github.com/BenGlut/CoolBoarders4Recomp
```

```bash
cd CoolBoarders4Recomp
```

```bash
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
```

```bash
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Cool_Boarders_4_Europe
```

For the American disc, use `Cool_Boarders_4_USA.game.toml` and `Cool_Boarders_4_USA`, and add `--target psx-runtime-usa` to the last line.

## Framework

The game's MIPS code is translated to C ahead of time by [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), then
compiled for your computer. The launcher is [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui).
[NOTES.md](NOTES.md) explains how the disc is laid out and where its pictures are.

## Credits

- **[psxrecomp and recomp-ui](https://github.com/RetroPortingToolKit)**: the recompiler, the runtime and the launcher.
- **[OpenBIOS](https://github.com/grumpycoders/pcsx-redux/tree/main/src/mips/openbios)** of the PCSX-Redux project (MIT): the free PlayStation BIOS.
- **[Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN)** (BSD-3-Clause): the second pass of the HD textures, downloaded when you make them.

## License

[PolyForm Noncommercial 1.0.0](LICENSE) for this project's own work. The submodules keep their own licenses.

## Legal

This is an unofficial fan project, not affiliated with or endorsed by the owners of Cool Boarders 4. Names and pictures belong
to their owners. No game data is distributed here: use a disc you own, and keep the built game for yourself.
