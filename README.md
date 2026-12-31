# Second Earth

![Contact sheet](docs/contact-sheet.jpg)

A first-person browser game. You are an ordinary person in Midtown Manhattan when another Earth starts to hit ours. A rescue ship is waiting in Madison Square Park, sixteen blocks downtown. You have seven minutes, and no two runs are the same.

**Play in your browser, on a computer or a phone:**

- Newest version: https://kyrob321.github.io/second-earth/latest/ (`tools/publish.sh` updates it)
- Saved version from before the 30 Dec 2026 upgrade (stage 42, git tag `stage-42`): https://kyrob321.github.io/second-earth/stage-42/ (never changes)
- Saved version from 26 Dec 2026: https://kyrob321.github.io/second-earth/ (git branch `public-v1.1`: the same game as `public-v1`, plus the phone memory fix from 27 Dec so iPhones stop crashing)

**Play on a Mac:** double-click `Play Second Earth.command` and use a keyboard and mouse.

**Play on a phone or tablet:** open the link above. Without the internet link, double-click `Play on Phone.command`, then open the address it shows on a phone that is on the same Wi-Fi. Hold the phone sideways.
- Left thumb: slide to walk, push further out to run.
- Right side: drag anywhere to look around.
- Buttons: Jump, the phone map, pause (with the music switch), and a white button that appears when there is something to use.
- On an iPhone, sound needs the ring/silent switch set to ring. Add the page to the Home Screen to play without the browser bars.
- Phones get lighter graphics: their own small copies of the pictures (`game/assets/lo/`, made by `tools/pack_lo.py`), half-size signs, smaller shadows, no motion blur, and lower sharpness if the phone falls behind. This keeps an iPhone 12 at about 200 MB of graphics memory instead of 515 MB, which Safari used to kill. If the page still crashes on a phone, or the graphics drop out on any device, the next start uses an even lighter setting and says so on the title screen (`env.js`, kept in the browser as `se-tier`, or `se-tier-pc` on a computer). When the graphics drop out mid-run, the game waits on the pause screen and carries on once the browser brings them back. `?q=high`, `?q=low` or `?q=lowest` forces a setting, and `?touch=1` shows the touch controls on a computer.
- After changing any picture in `game/assets/`, run `python3 tools/pack_lo.py` so the phone copies match.

| Control | Does |
|---|---|
| Mouse | Look |
| W A S D | Walk |
| Shift | Run (uses breath) |
| Space | Jump |
| E | Use a bike, food cart, deli counter or subway. Hold it to free someone. |
| M | Phone map with your route and closed streets |
| Esc | Pause and How to play |

The first play teaches the controls before the clock starts, and each new thing explains itself the first time you meet it. How to play is on the title and pause screens.

## What changes every run
Where you start, where the ship is, which streets are closed, which buildings fall, the shops and traffic, bikes and their battery, food carts, open delis, subway entrances, trapped strangers, rifts, when the heroes arrive and how they fight, how you are saved, when gravity slips, and who texts you. Add `?seed=8` to the address to replay one city. Dangers during the run are still random.

## Recording
`?hud=0` hides the interface. `?cam=hero|start|front|total|mid|late|park|people|back|high` shows a fixed shot.

## How it is made
- `blender/kit.py` and `blender/nyc.py` build every model and export `game/assets/kit.glb`. `blender/extras.py` adds the slab, its rubble, the cart food and the street trees with round trunks and branches in `game/assets/extras.glb`. `blender/earth_maps.py` and `blender/game_maps.py` make the planet, brick and noise textures.
- `game/src/`: `layout` (the plan of a run), `world` (city), `sky` (planet and eclipse), `space` (the collision behind the menus), `fx` (fire, dust, falling buildings), `heroes`, `events` (what happens next, rifts, birds), `people`, `audio` (synthesised, apart from the song), `ui`, `main` (player, clock, light, endings).
- The look: `surface` (scanned materials, dirt, puddles, ripples and wet reflections, ground mist, rooms behind the shop windows), `weather` (rain, splashes, leaves, embers), `post` (contact shadows, glow, AgX film colour, light motion blur).
- The last act: burning rooms behind windows and firelit towers (`surface`, `world`), smoke columns and grass (`weather`), and the park landing zone with floodlights, barricades and a crowd boarding the ship (`world.landing`, `people.parkStep`).
- A news helicopter (`events.Heli`) follows the player with a searchlight and in some runs is knocked down. It lands ahead of the player, never on a trapped person. Shops, shutters, posters and murals wrap the block ends (`world`, `materials.decalM`).
- Explosions and fires are soft burning clouds (`fx.Blaze`), sorted far to near and thinned close to the camera so the player can still see. Car paint mirrors the street (`surface`, kind `car`), and taxi stripes, plates and the news name come from one printed sheet (`materials`, `K print`).
- You have a body (`people`, the last figure in the crowd): arms, legs and a full shadow. Only the camera's view hides its head.
- On the e-bike your hands reach for the grips (`people`, `reach` and `curl`), your feet pedal, and a small screen shows speed and battery (`main`, `dash`).
- Fallen buildings break along jagged brick edges and leave floors and inner walls standing (`materials`, `clipMat`; `fx.ruin`). Buses have seats behind the glass and a lighter copy for far away; they are built in `blender/autos.py` (`bus`) with their own paint sheet (`bus.jpg`).
- Sixteen kinds of shop, each with its own lit sign and a room behind the glass (`materials`, `SHOPS`). The rooms are modelled in Blender (`blender/shops.py`) and rendered as a back wall and a see-through counter layer; `tools/pack_shops.py` packs them into `shops.jpg` and `shops_f.webp`, and `surface` places both in depth. Render them a few at a time with `blender/shops_safe.sh`, which stops Blender before it can fill the Mac's memory. Shutters and corner walls carry weathered graffiti, murals and notes (`decalM`).
- You can see into car and truck cabs, and whichever car is racing past has a driver (`materials`, `DRV`).
- Running out of time (`end.js`): the blast comes down your avenue, turns the corner if you are on a cross street, crosses the park, or fills the subway. It throws the cars and brings down one building on its way.
- Getting out (`end.js`, `Blast`): 11.6 seconds after you board, the worlds strike. There is a flash, a pressure wave, then three walls of fire roll over the city and catch the view at 15 seconds. `STRIKE` and `REACH` set the timing.
- The great fire on the horizon (`sky.js`, `Puffs` with `far`): white-hot low down, dark with soot at the top.
- The subway (`subway.js`): one shader lights the whole station from its ceiling lamps, the train, the stairs and the blast. The station takes the name of the street you came from.
- People underground (`people.js`, `station` and `below`): while you are in the subway, part of the crowd moves to the benches, walls and platform. When the blast comes, most people on the street run from it and some crouch; in the station the runners turn back, the people standing crouch, and people on the benches either get up and run or duck where they sit. Anyone the fire reaches is no longer drawn (`Wave.dist`).
- Hit cars dent where they were struck, scrape, crack their glass and lose the lamps there; landing on the roof crushes it (`materials`, `DENT` and `CRASH`; `world`, `dent`). Every car has its own number plate, drawn from a strip of letters in the paint sheet.
- Thrown cars bounce off the player, faster cars harder (`events.js`, `cars`), and a car is never drawn from the inside (`world.js`, `cullCars`).
- Sound levels (`audio.js`) were set by rendering each sound alone and comparing it with the background rumble: steps, breath, the helicopter and the falling-rock whistle have to stay above it.
- Buses dent and trucks can lose a front wheel, like the smaller cars (`world.js`, `dent` and `lose`).
- Hard hits knock off bumpers, hoods and wheels and leave glass on the road (`parts.js`; `world`, `lose`). The pieces are sliced from the car models as the game loads, so they keep that car's paint and plate.
- Shadows meet the things that cast them: the sun's shadow offsets are set in `main.js` (`shadow.bias`, `normalBias`). Larger values make objects look like they float; smaller ones streak the walls.
- Park grass is two rings of blades around the player (`weather.js`, `gr` near and `gf` farther out). Trash bags and mailboxes come from `blender/extras.py`.
- A car that lost a wheel sags onto that corner (`world.js`, `lean`).
- Upper windows have rooms, blinds, curtains and sometimes a person looking out (`surface`, `room`). They sway, turn their heads, and some pace. `kit.js` (`windows`) measures each pane as it loads, so new buildings get them without extra work.
- Thrown cars (`events.js`, `cars`): each one rests on its lowest corner and slides clear of other cars.
- Buildings have an inside (`inside.js`): floors, painted rooms and some furniture, seen when one breaks open. The street wall breaks off lower than the rooms behind it (`materials`, `clipMat`).
- The other New York (`other.js`): a rift takes you into a frozen mirror image of the city, with your own burning Manhattan hanging upside down overhead and cars floating off the street. The clock runs at a fifth of its speed there. A front of light eats the street behind you; reach the orange gate and you are home further on, get caught and you are thrown out hurt. The mirror image is made in the last drawing step (`post.js`), and steering is flipped to match.
- Your best escape is remembered in the browser and shown on the title and end screens.
- The last seconds: with 25 seconds left the rescue ship lifts off with its ramp still down, and you have to jump and pull yourself up. Miss it and you watch it leave.
- Close calls: when a fireball, falling building or car just misses you, time slows for half a second and your breath comes back (at most once every 12 seconds).
- The street splits (`rip.js`): in the second half chasms tear open across the avenue ahead of you. A running jump clears one, a short jump or a run without one leaves you hanging on the far edge, and falling in costs health. `RIPF` in `surface.js` is the shape of the gap and `rip.js` has the same sums for the player, so change both together.
- The last minutes (`surface.js`, `uWreck`): glowing cracks spread over the road, and shops lose their power, then their glass, and some burn.
- Your sister Priya (`sister.js`): she texts you where she is stuck, about halfway to the park. Reach her and she runs ahead of you, follows your footsteps where there is no room, rides behind you on the e-bike, warns you about fireballs, patches you up once and boards the ship with you. The run ends differently if you leave without her.
- The sky fight (`heroes.js`, `flare.js`): each flyer leaves a ribbon of light along the path they flew, both wear capes that wave, and clashes flash and tear the air. They fight low over the avenue so you can follow it from the street.
- The evacuation (`camp.js`, `blender/camp.py`): the park is a working camp with aid tents, cots, supplies, dropped luggage and buses, and volunteers in orange wave you to the ramp with light sticks. A second ship lifts off as you arrive, others pass over the avenue during the run, and two climb out behind you if you make it.
- The stand-off (`duel.js`): once a run she drops into the street ahead of you, tells you to go around, and holds the villain's beam back with a wall of light until you are past. Both are jointed bodies that move between poses made in Blender (`flyers.py -- hero stand`), and their capes are real cloth, worked out point by point.
- `blender/flyers.py` builds the two fighters from MPFB bodies: real muscles, a flying pose set bone by bone, horns and armour fixed to the villain. `tools/pack_flyers.py` paints their suits, glow and metal from where each point sits on the body (`materials`, `fly_hero` and `fly_villain`).
- People's skin has a realistic brightness and soft shadow baked into faces and clothes (`blender/people.py`, `tools/pack_people.py`). Runners keep about an arm's length apart (`people.js`, `apart`).
- Once people start running (`people.js`, `spawn`), about half of each new group starts out of sight behind you and runs past. Others come back towards you.
- Wheels turn with the distance a car drives (`materials`, `wheelMat`). A thrown car slides off you, so you never look out from inside it (`events`, `cars`).
- The rescue ship is built by `blender/ship.py`: hull, a stretch of cabin that repeats, the front wall and the harness bars. Blender also works out how the ceiling lights bounce round the cabin, and `tools/pack_ship.py` paints the ship with that light in the picture (`game/assets/ship.jpg`, `ship_m.png`). In the game (`world`, `cabin` and `setBars`) a bar comes down over every seat that is taken. Passengers are lit by the cabin (`people`, `uS`). People are seated before you arrive, and anyone you freed takes a seat when you board (`people`, `board`).
- Sound (`audio.js`): street echo, crowd voices, screams near a blast and your own breath are made in code. The music is a song, "Two Skies", made with Suno for this game (`assets/two-skies.m4a`). `choral` plays its opening, then mostly the parts without words, and times the last stretch so the climax ends as the worlds meet; `sing` joins parts on the beat. If you get out, the lone voice plays. After any ending the song finishes and plays once more in full on the end screen (`encore`). If the file cannot load, the older written score plays instead. The song was made on Suno's free plan, so it is for personal, non-commercial use: turn the music off before recording a video for YouTube. N turns the music on or off; the game always opens with it on. Car alarms are heard for a few seconds from the nearest car only, and a building about to fall groans and cracks for the four seconds before it lands (`topple`).
- The crowd finds its way (`people.js`): someone who meets a wreck looks for the shortest route past everything in the way (`plan`), squeezes between bumpers if there is no other gap, and turns back only when the street is shut from wall to wall.
- Warning circles (`fx`) have a thin edge and an inner ring that closes as the fireball comes in.
- Freeing someone (`rescue.js`): eight people sit with their legs under a slab. Holding E walks you to its edge, you squat and lift it with both hands, and they get out and stand up. Let go early and it falls back.
- The nearest food cart has a vendor until things get bad (`people`, `vendor`).
- Open delis (`store.js`, `blender/deli.py`, `RUN.delis`): up to eleven walk-ups each run have a real room you can run into. Its light is worked out in Blender and stored in the corner colours. Nothing falling reaches you inside, the owner fills health and breath, people shelter there, the TV follows the clock, and the lights flicker with every shock and die near the end. `world.lots` opens the wall and `parts.cut` cuts the building.
- The homes upstairs (`surface.js`, `room`): behind every upper window is one of eight homes or four offices modelled in Blender (`blender/homes.py`), with people at the glass waving, pointing or filming, and cats, plants, lamps, candles, telescopes and signs on the sills. TVs flicker with the news. `tools/window_people_page.js` photographs the people and `tools/pack_homes.py` packs it all into `homes.jpg` and `homes_f.webp`.
- Light from the sky (`hdri.js`, `tools/pack_hdri.py`): three real HDRI photographs light the city, one for the day, one for the eclipse and one for the fire, and blend as the run goes on.
- Contact shadows (`post.js`, `mAO`): horizon-based ambient occlusion, applied only to soft light. `__game.post.gr.sa.value=1` shows it alone.
- Broken ground (`surface.js`, `WRECK`; `tools/pack_wreck.py`): slabs, cracks and their walls come from noise baked into a height picture and a normal map, and each pixel traces its way down into them. `wkd` says how broken a place is: it follows the clock, and every crater and rift. `SNOW` does the frozen world.
- Craters have torn outlines: `lobe` in `world.js` and the same sums in `surface.js` must stay equal, or your feet and the picture disagree.
- Health does not come back by itself (`main.js`, `hurt` scales ordinary hits by .62 to make up for it). Nothing can hurt you on the ramp or in the ship (`aboard`).
- People can be knocked down for good by blasts and cars (`people.js`, `floor`), and blasts throw or fell street furniture (`world.js`, `smash`). Fireballs fall from wherever the other Earth hangs (`hook.from`).
- The ark (`ark.js`): once a run, during the eclipse (`Ark.at`), a huge ship tears its way out from between the worlds and flies over the avenue. It waits until you are outside. The hull is built in code, with its own shader, and hidden behind a cutting plane until it is through the tear. `space.js` (`flee`) flies the same ship across the end screen, only after a win. It is an original design. `__game.ark.go(__game.pl)` starts it by hand.
- Subway stairs are real openings (`world.js`, `stairs`, `WELL`). People run down them, and so can you.
- A fallen building only leaves a way past if a person really fits (`events.js`, `fits`).
- What a fireball leaves (`crater.js`, `crD` in `surface.js`): a real hole in the street you can run through, modelled in Blender (`blender/crater.py`) with layers of earth, heaved asphalt and a snapped pipe. It glows, smokes and cools. Shop fronts within about 9 m lose their glass, ones further off crack, some catch fire or lose power, glass flies out over the pavement, and people nearby drop to the ground, then run away from it.
- What a falling building does (`cols` in `fx.js`, `dust.js`): windows burst floor by floor, it leans, breaks up and drops into the street, then a wall of dust rolls up to 66 m both ways along the avenue. The dust is a real volume drawn in `post.js`. Outrun it, turn a corner or go into a deli; caught in it, you cannot get your breath back. It thins out in about 15 seconds and leaves the street and people grey.
- Locked shops are empty: everyone has left. The open ones are the delis (`store.js`, `RUN.delis` in `layout.js`), up to 17 a run.
- Scattered rubble is turned nearly flat and set on its lowest corners (`fx`, `lay`).
- Cross-town traffic (`traffic.js`): each cross street gets a short line of cars that drives one way across town as you come near. They brake for you, for people and for anything in the lane, honk, and queue behind the buses at the far end.
- People on the cross streets (`people.js`, `spawn` and `held`): some come out of the side streets toward the avenue, and runners wait for a passing car.
- The flight out (`main.js`, `flight` and the `safe` state): `people.js` `board` seats passengers on the ship's benches, with anyone you freed among them in a yellow shirt. `world.south` is the city beyond the park, drawn only during this ending.
- Space at a car climbs onto it (`main.js`, `ledge` and `move`). `topOf` in `world.js` holds the real height of each car along its length, so your feet follow the trunk, roof and hood. Closed streets are too tall to climb.
- `tools/shot.swift` can also photograph the whole page (`await page('name')`), menus and display included.
- A blast close to a fire hydrant can burst it (`events`, `burst` and `water`; `fx.Jets`). The water puts out fires nearby, and running through it gives back breath and some health.
- A police car, and later runaway taxis (`events`, `race`), finds a clear path through the stopped traffic and comes past you, sometimes into a fireball. The siren or horn gets louder as it nears.
- Rubble is torn slabs, bent rods and bricks (`blender/kit.py`, `slab` and `brickat`). Car windows show seats and a steering wheel, drawn in the glass (`materials`, `K carg`).
- `blender/autos.py` builds the sedan (also the taxi), the SUV (also the police car) and the moving truck, plus a lighter copy of each for far away. `tools/pack_autos.py` paints them: glass, lamps, grilles, door gaps and road dirt all sit in one picture (`game/assets/autos.jpg`, `autos_m.png`), so each car takes 3 or 4 draws instead of 10. Rebuild with `Blender -b --factory-startup -P blender/autos.py`, then `python3 tools/pack_autos.py`. The older `blender/cars.py` is still run by `nyc.py`, but the game no longer uses its cars. `blender/people.py` makes the eight people with the MPFB add-on, and `tools/pack_people.py` packs them. `tools/get_textures.py` downloads the Poly Haven scans and makes the smaller copies the game uses.
- The first shock (`shock.js`): the street starts out filming the sky on phones. About 15 seconds in, a wave of dust rolls up the avenue, windows break, car alarms go off, and everyone runs.
- `tools/shot.swift` takes pictures and timings without opening a browser (`swiftc -O tools/shot.swift -o /tmp/shot`).
- `tools/loudness.js` renders every sound off line and reports how loud it is (run it with `tools/shot.swift`).
- `tools/bot.js` plays the real game for balance checks: paste it in the console on a `?cam=start` page and run `__bot(0.8)`.

## The first version
The first playable version (23 December 2026) is kept in `../second-earth-first-version` with its own launcher, `Play FIRST VERSION.command`. It uses a different port, so both can run at once. In git it is the tag `first-version`.

## Credits
- three.js r187, MIT.
- Poly Haven scans, CC0: red_brick, factory_brick, brick_wall_003, brick_wall_10, concrete_wall_008, asphalt_02, concrete_pavement, concrete_debris.
- Poly Haven HDRI skies, CC0: urban_street_04, rathaus, the_sky_is_on_fire.
- People made with MPFB / MakeHuman and its asset packs, CC0.
- Everything else was made for this project. Inspired by the Avengers: Doomsday trailer; no footage, characters or art from it is included.
