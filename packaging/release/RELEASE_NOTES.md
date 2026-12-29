Crash Bandicoot 2 Recompiled 0.3.0: a clean picture without dithering. For the European disc (SCES-00967) and the American one
(SCUS-94154).

**New:** the console's dithering is off by default: at four times the resolution it showed as a checkerboard on dark walls, water and
fog. A save state made with 0.3.0 keeps HD Textures when it is loaded; one from an older version shows them again
from the next level. The dithering setting stays yours.

**Install:** unpack your system's kit, start the program of your disc (`Crash_Bandicoot_2` or `Crash_Bandicoot_2_USA`), choose your own
`.cue`, then "Generate & rebuild". No game data included; no PlayStation BIOS needed (OpenBIOS is bundled). From an older version:
unpack the new kit over your old folder, start the program and "Generate & rebuild" when asked: your memory card and settings stay.

**What it has:** the game as native code, saves on the memory card, the five languages of the European disc, HD Textures from your disc
(off by default).

**Tested on macOS (Apple Silicon) by scripts, not by a person.** 20 minutes of random moves in 10 levels, mostly near their entrances: full speed, no
sound gap. Linux: 0.1.0 was installed on a fresh Ubuntu 24.04 and played into the
first level. Windows: 0.1.0 was played by a script on a Windows 11 PC up to the start of the first level. On Linux and Windows this
version was built and checked automatically, not played.

**Not tested:** the intro level and Turtle Woods were finished by scripts with save states; the other levels and the bosses were not
played to their end. A real controller and the sound heard by a person: not tried.

**Good to know:** the set-up needs Python 3.11 or newer on macOS and Linux. Save on the memory card: save states may not load in a later
version.

Changes: CHANGELOG.md.
