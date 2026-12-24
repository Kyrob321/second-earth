# Second Earth

![Contact sheet](docs/contact-sheet.jpg)

A first-person browser game. You are an ordinary person on your way home when another Earth starts to hit ours. You have 3:30 to reach the public shelter by the river.

**Play:** double-click `Play Second Earth.command`. Needs a keyboard and mouse.

| Control | Does |
|---|---|
| Mouse | Look |
| W A S D | Walk |
| Shift | Run (uses breath) |
| Space | Jump |
| M | Phone map with blocked streets |
| Esc | Pause and help |

The first play teaches the controls before the clock starts. How to play is on the title and pause screens.

## Recording
`?hud=0` hides the interface. `?cam=start|mid|hero|people|plaza|shelter|back` shows a fixed shot.

## How it is made
- `blender/kit.py` builds the street models and exports `game/assets/kit.glb`. `blender/earth_maps.py` and `blender/game_maps.py` make the planet, brick and noise textures.
- `blender/scene.py` renders the look frames in `renders/`.
- `game/src/`: `layout` (street plan, blocked streets), `world`, `sky` (planet and collision), `fx`, `people`, `audio` (all synthesised), `main` (player, clock, tutorial, endings).
- `tools/bot.js` plays the real game for balance checks. Serve it and load it from the console, then run `__botMany(0.55, 8)`.

## Credits
- three.js r187, MIT.
- Asphalt031 and Concrete034 textures, ambientCG, CC0.
- Everything else was made for this project. Inspired by the Avengers: Doomsday trailer; no footage or art from it is included.
