# Changelog

Newest first. Versions follow `0.MINOR.PATCH`: MINOR for something new for the player, PATCH for corrections only.

## 0.3.0 (2026-12-29)

- The console's dithering is off by default: at four times the resolution it showed as a checkerboard, most on dark walls, water and fog.
  You can turn it back on in the launcher or in the game.
- A save state made and loaded with HD Textures on keeps them: before, the game was drawn without them until it loaded its textures again.
- The engine shared by the family's games (kit-common-next-4).

## 0.2.0 (2026-12-29)

- HD Textures: where the game stretches a small picture, the edges are now smooth instead of stepped (the hazard stripes on the floor of the
  fight against Cortex, close scenery). The engine's bilinear texture filter comes with HD Textures; your Texture filtering setting wins.
  Cut-out leaves keep their outline: the engine no longer lets the empty dots of an HD picture darken it.

## 0.1.0 (2026-12-28)

First public version.

- Crash Bandicoot 2 - Cortex Strikes Back as a native program, built on your computer from your own disc: European (SCES-00967, five
  languages) and American (SCUS-94154).
- Saves on the memory card.
- HD Textures (from your disc): the textures 4 times larger, in two passes, made on your computer. Off until you turn it on.
- OpenBIOS comes with the kit: no PlayStation BIOS is needed.
