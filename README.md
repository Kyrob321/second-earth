# Second Earth
A first-person world: an ordinary person on a city street while another Earth collides with ours. Stage 1 = look frames (Blender, all modelled/generated from code, no downloads).

- `blender/earth_maps.py` makes the other Earth's day, night and cloud maps.
- `blender/scene.py -- <beat 1-3> [width] [samples] [save]` builds the street + sky and renders a beat.
- `blender/render_all.sh 1600 40` renders all three (about 30 s). Uses EEVEE: Cycles' first GPU compile takes 5+ min and fills an 8 GB Mac.
- Not done yet: GLB export (materials are procedural and need baking or a shader port), playable build, sound, tutorial.
- `refs/` is local only (film/comic references, never shipped).
