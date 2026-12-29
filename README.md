<h1 align="center">Crash Bandicoot 2 - Cortex Strikes Back Recompiled</h1>

<p align="center">
  <b>The 1997 PlayStation platform game, running as a native program on your computer.</b><br>
  High resolution, original speed, no BIOS to find. Built from <i>your own</i> disc.
</p>

<p align="center">
  <img src="docs/logo.svg" width="460" alt="Crash Bandicoot 2 - Cortex Strikes Back, recompiled">
</p>

<p align="center">
  <img src="docs/readme/hero.webp" alt="Crash runs and spins along a jungle path in the rain, among crates and an armadillo" width="640">
</p>

<p align="center"><sub>Recorded from this port at four times the console's resolution, with HD textures on. A script held the controller.</sub></p>

<div align="center">

**Languages in the game (European disc):** 🇬🇧 English · 🇫🇷 French · 🇩🇪 German · 🇪🇸 Spanish · 🇮🇹 Italian

**The disc you need:** European (SCES-00967) or American (SCUS-94154). The reference is printed on the disc and on its box.

</div>

> [!IMPORTANT]
> **You need your own copy of the game.** This project contains no game code or data from the disc. The game is built on your computer
> from your disc image.

## Contents

- [What it looks like](#what-it-looks-like)
- [What works](#what-works)
- [HD textures](#hd-textures)
- [Play in four steps](#play-in-four-steps)
- [Controls](#controls)
- [Troubleshooting](#troubleshooting)
- For developers: [build from source](#build-from-source), [repository layout](#repository-layout)
- [Credits](#credits), [license](#license) and [legal](#legal)

## What it looks like

Captured from this port, at four times the console's resolution with HD textures on. Scripts played these scenes.

| | |
|:---:|:---:|
| <img src="docs/screenshots/title.jpg" alt="The title menu with New Game, Load Game and the language choice" width="380"><br>Title menu | <img src="docs/screenshots/warp-room.jpg" alt="Cortex appears as a hologram before Crash in the warp room" width="380"><br>Warp room |
| <img src="docs/screenshots/turtle-woods.jpg" alt="Crash runs along a path in the rain among mushrooms and crates" width="380"><br>Turtle Woods | <img src="docs/screenshots/snow-go.jpg" alt="Crash on an icy path between blue rocks" width="380"><br>Snow Go |
| <img src="docs/screenshots/sewer.jpg" alt="Crash wades through a green-lit sewer toward a Nitro crate" width="380"><br>The sewers | <img src="docs/screenshots/boss-tiny.jpg" alt="Tiny Tiger stands on a platform in space" width="380"><br>Tiny Tiger |

## What works

| Area | State |
|---|---|
| **Start** | Legal screens, title menu, New Game, Cortex's scene, the intro level and the warp room, on macOS by script |
| **Levels** | The intro level and Turtle Woods were played to their end by scripts with save states. Scripts entered 35 levels and scenes of the disc and walked a few steps in each. On the 0.3.0 macOS kit, a 20-minute run made random moves in 10 levels at full speed with no sound gap: the camera moved in a level for 14.3 of the 20 minutes, mostly near the level entrances; deaths were not counted. The levels were not played to their end |
| **Memory card** | Saved, quit, loaded the saved game, on the European and on the American disc |
| **Sound** | Music, effects and voices are played by the console's sound chip, from the files of your disc. The title music was measured against its notes (0.2 dB apart); not listened to by a person |
| **macOS** | Built and played by script on Apple Silicon |
| **Windows** | The 0.1.0 kit was built on a Windows 11 PC (Core i5-6500, Intel HD Graphics 530): the title, the warp room and the start of Turtle Woods played by a script. Speed and sound were not measured there |
| **Linux** | The 0.1.0 kit was installed on a fresh Ubuntu 24.04 (x86-64) and played into Turtle Woods (software rendering, 15 minutes). Speed, sound and a graphics card were not tested there |
| **BIOS** | None to find: the free OpenBIOS comes with the kit |
| **Languages** | The title menu has a language choice (European disc). English is what was played; French, German, Spanish and Italian were run by script into the intro level |
| **Not tested** | Finishing the other levels and the bosses, controllers |

This is an **early version**. Scripts played it; no person has played it yet. No higher frame rate: the game runs as on the console,
drawn at a higher resolution. Tell us how far you get: [open an issue](https://github.com/BenGlut/CrashBandicoot2Recomp/issues) with
your system and the place in the game.

## HD textures

**Off** until you turn them on, in the launcher, under **Mods**: **HD Textures (from your disc)**. The game's textures, made 4 times
larger on your computer from your own disc. No artwork is downloaded or included. Turn the switch on, wait for the progress bar, then
press **Play**. It is made once.

The first pass cleans up and rounds the outlines, the second is an AI (Real-ESRGAN, about 50 MB downloaded once). It needs the OpenGL
renderer and, for the second pass, a graphics card with Vulkan or Metal; without one you get the first pass alone.

Counted in the running game on a Mac: of the textured draws, 99 to 100 % are replaced at the start, in the title menu of the five
languages, in the warp room and in 35 levels and scenes of the disc, at their entrance and again after Crash walked on a few steps
([the counts](docs/hd-coverage.json)). Under 1 % of the start screens, two strips of text, stays as on the disc.

**Stretched pictures.** The game draws some small pictures over large shapes: the hazard stripes on the floor of the fight against Cortex
are 16×8 dots shown eleven times larger. With HD textures on, the textures are therefore filtered too (the engine's bilinear filter): the
edges are smooth instead of stepped. To see the dots as they are, set Texture filtering to Nearest in the settings.

<p align="center"><img src="docs/screenshots/floor-before-after.jpg" alt="The striped floor under Crash, with stepped edges above and smooth edges below" width="640"></p>

<p align="center"><sub>The floor of the fight against Cortex, both with HD textures: dot by dot (above), filtered as in 0.2.0 (below).</sub></p>

**Save states** keep the HD pictures from 0.3.0 on. A state made by an older version is drawn without them until the game loads its
textures again (a new level brings most of them back). A memory card save is not concerned.

## Play in four steps

### 1. Download the game for your system

| macOS | Windows | Linux |
|:---:|:---:|:---:|
| Apple Silicon (M1 or newer) | Windows 10 / 11, 64-bit | x64 |
| `…-macos-arm64.zip` | `…-windows-x64.zip` | `…-linux-x64.zip` |

All three are on the **[latest release page](https://github.com/BenGlut/CrashBandicoot2Recomp/releases/latest)**. Unzip yours into a
folder of its own, for example `Documents/Crash2`.

### 2. Have your disc image ready

You need the disc as a `.cue` file with its `.bin` file beside it. To make an image from your own disc, use
[redumper](https://github.com/superg/redumper) with a CD drive.

### 3. Install the build tools (once)

The game is compiled on your computer, so it needs a C compiler and a few tools.

| System | What to do |
|---|---|
| **macOS** | Open **Terminal** and run the two lines below. The first one opens an Apple installer: click *Install*. The second needs [Homebrew](https://brew.sh). |
| **Windows** | Nothing: the kit fetches its own tools. |
| **Linux** | A compiler, CMake, Ninja, Python 3.11 or newer, and the development files of zlib, OpenGL, X11, Wayland and the sound system. On Ubuntu 24.04: `sudo apt install build-essential cmake ninja-build pkg-config python3 zlib1g-dev libgl1-mesa-dev libopengl0 libx11-dev libxext-dev libxrandr-dev libxcursor-dev libxfixes-dev libxi-dev libxss-dev libxtst-dev libxkbcommon-dev libwayland-dev wayland-protocols libdecor-0-dev libasound2-dev libpulse-dev libudev-dev` |

```bash
xcode-select --install
```

```bash
brew install cmake ninja python
```

On macOS, if you use a Python from python.org instead, open its `Install Certificates.command` (Applications, Python folder) once
**before** the setup.

**Ubuntu 24.04:**

```bash
sudo apt install build-essential cmake ninja-build pkg-config python3 zlib1g-dev \
  libgl1-mesa-dev libopengl0 libx11-dev libxext-dev libxrandr-dev libxcursor-dev \
  libxfixes-dev libxi-dev libxss-dev libxtst-dev libxkbcommon-dev libwayland-dev \
  wayland-protocols libdecor-0-dev libasound2-dev libpulse-dev libudev-dev
```

### 4. Start the game and let it build itself

1. In the folder you unzipped, open the program of your disc: **`Crash_Bandicoot_2`** for the European disc,
   **`Crash_Bandicoot_2_USA`** for the American one (`.exe` on Windows).
2. In the setup window, click **Browse Disc** and choose your `.cue` file. Leave the BIOS as it is.
3. Click **Generate & rebuild** and wait. The first build needs an internet connection: it fetches the sources of two small libraries
   (libwebp and lz4).
4. The launcher opens by itself and asks you to **confirm the BIOS and the disc** once more: click **Confirm BIOS and Disc**, then
   **Play**.

Your saves are the memory card files in the folder you unzipped: in **`saves`**, or in **`build-release/saves`** if you changed
settings in the setup window. Keep a copy of them before you change version.

> [!TIP]
> **macOS says the app "cannot be opened" or "is damaged"?** The download is not signed by Apple. In Terminal, run this once on the
> folder you unzipped (adjust the path), then open the game again:
> ```bash
> xattr -dr com.apple.quarantine ~/Documents/Crash2
> ```

## Controls

A gamepad, or the keyboard:

| Pad | Key | In the game |
|:---:|:---:|---|
| D-pad | Arrow keys | Move; choose in the menus |
| Cross | `X` | Jump; confirm |
| Square | `Z` | Spin |
| Circle | `S` | Crouch, slide |
| Start | `Enter` | Pause |

Every key can be changed in the launcher.

## Troubleshooting

<details>
<summary><b>The build does not accept my disc</b></summary>

The European disc (SCES-00967) and the American one (SCUS-94154) are supported, each by its own program. Choose the `.cue` file, not
the `.bin`, and keep both in the same folder with their names unchanged.
</details>

<details>
<summary><b>"No module named 'tomllib'", or the setup stops at once</b></summary>

The setup needs Python 3.11 or newer. The Python 3.9 that comes with macOS is not enough. Install a newer one (`brew install python`
on macOS), then start the setup again.
</details>

<details>
<summary><b>Still stuck?</b></summary>

[Open an issue](https://github.com/BenGlut/CrashBandicoot2Recomp/issues) with your system, the step where it stops and the last lines
shown in the terminal.
</details>

## Build from source

```bash
git clone --recursive https://github.com/BenGlut/CrashBandicoot2Recomp
```

```bash
cd CrashBandicoot2Recomp
```

```bash
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
```

```bash
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Crash_Bandicoot_2
```

For the American disc, use `Crash_Bandicoot_2_USA.game.toml`, `--target psx-runtime-usa` and the program name `Crash_Bandicoot_2_USA`.

## Repository layout

| Path | Contents |
|---|---|
| `game.toml`, `Crash_Bandicoot_2_USA.game.toml`, `seeds/` | Configuration of the two programs and lists of their functions |
| `tools/` | Checks, the HD pack maker, and the scripts that play the game and measure it |
| `mods/` | The game's own mod: HD Textures |
| `packaging/`, `scripts/` | How the kits are made |
| `docs/` | The pictures of this page |
| `site/` | The facts shown on the players' site |
| `psxrecomp/`, `recomp-ui/` | Framework submodules |
| [`NOTES.md`](NOTES.md), [`CHANGELOG.md`](CHANGELOG.md) | How the game works; what each version brought |

## Credits

- **[psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp)**, the translator and runtime (PolyForm Noncommercial), and its launcher
  **[recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui)** (MIT, Matthew Stanley).
- **[OpenBIOS](https://github.com/grumpycoders/pcsx-redux)** by the PCSX-Redux authors (MIT): the free PlayStation BIOS.
- **[Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN)** by Xintao Wang and others (BSD-3-Clause): the second HD pass, downloaded on
  your computer when you turn it on.
- Another public recompilation project of this game, its page looked at, no code or data taken:
  [omegakatana92](https://github.com/omegakatana92/CrashBandicoot2Recomp).
- The level files of this studio's games were studied by the authors of [CrashEdit](https://github.com/cbhacks/CrashEdit); no code or
  data of theirs is in this project.

## License

[PolyForm Noncommercial](LICENSE) for this project's own work. The submodules keep their own licenses. Required Notice: Copyright BenGlut
(https://github.com/BenGlut/CrashBandicoot2Recomp)

## Legal

Unofficial fan project. Crash Bandicoot 2 - Cortex Strikes Back belongs to its owners; this project is not affiliated with them.
No game data is distributed here: use a disc you own, and keep the built game for yourself.
