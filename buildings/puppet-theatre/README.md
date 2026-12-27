# Puppet Theatre (Abdulla Şaiq adına Azərbaycan Dövlət Kukla Teatrı)

Built in 1910 as the cinema Phenomenon, later rebuilt as the puppet theatre. The model shows the house as photographed in October 2014, after its repair:
pale yellow walls, white ornament, a foot of yellow stone.

Laid from code. `hall.py` is the building, `ornament.py` its carved parts, `yard.py` the fence and the green, `view.py` holds the eyes for the test pictures, `check.py` its numbers for the
proof. Walls, balustrade and scale roofs come from `kit/painted.py`, the clay for the carved parts from `kit/baroque.py`. Sources: `SOURCES.md`.

| | |
| --- | --- |
| House, fence and hedges | 786,069 triangles, 34.8 MB |
| Hull for cars (`PuppetTheatreHit.glb`) | 168 triangles, closed, thinnest part 0.56 m (the fence) |
| Build on a Linux laptop | About 60 s on the processor; two builds gave the same file |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/pt/PuppetTheatre.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/pt/PuppetTheatre.glb hit=/tmp/pt/PuppetTheatreHit.glb
nice blender -b --factory-startup -P view.py -- /tmp/pt/PuppetTheatre.glb /tmp/pictures front side corner street door window head near left back above above2 sky=<some .hdr>
```

`gpu=OPTIX`, `quick`, `keep=1` and `fine=2` are for trials.

## Round 2, 27 December 2026

Laid beside "Kukla Teatrı, Bakı" (9 May 2013), taken from the far side of the avenue. The five largest differences, worst first, all worked off:

1. The windows were milky. Now dark rooms behind wooden frames, a few with curtains or a blind (`textures.py`; photograph 31 32 30).
2. The walls were almost white. Now cream yellow.
3. Nothing stood before the house. Now the iron fence with rings along the kerb, clipped hedges behind it, round bushes and hip-high lamps at the wall (`yard.py`).
4. The foot was a greenish patchwork with deep joints. Now flat, warm yellow stone with fine joints and almost one tone.
5. The two plaques were gold and the blocks under the cornice heavy. Now dark plaques and slimmer blocks.

**More room: the fence and hedges reach out to y -33.24, from x -27.1 to 30.1** (the house itself ends at y -22.77 as before). By the street map the kerb lies at about
y -34, so the fence stands on the pavement about 0.7 m behind it. The hull has the fence as a wall 1 m high; without it (`yard=yard.build` in `hall.py`, one box in `hull()`) the old outline is back.
Place, turn, zero and height over the street are the same.

`ground.json` (written by `ground.py`) has the pale paving, the lawns and 25 trees. Lawns and ways are from the street map; the single trees are placed after photographs, to about 4 m.
The tall lamps with globes and the round advertising column are left to the map.

## How the sizes were found

x runs to the right along the front, y to the back, z up, metres; the middle and the turn are those of the first model. z = 0 is the paving at the front.
The cameras of three photographs of 2014 were solved together with the main sizes (mean error 1.7 to 3 pixels); `view.py` keeps them as `front`, `side` and
`corner`, so a render can lie next to its photograph. The street map gave the scale and the lines at the back.

| | |
| --- | --- |
| Front | wings at y -18.55, middle part at y -19.53 with round corners, from x -13.76 to 13.96 |
| Right side | x 13.86, the bay of the side door 14.06, the last part steps back to 11.86 at y 5.0 |
| Back | y 15.85, the stage 18.40 |
| Heights | stone foot 1.75, capitals 7.55, cornice 9.32, balustrade 9.80 to 10.62, roof 12.45, needles of the domes 17.85 |

### Where it leaves the first model, and why

- Two domes, at x -6.11 and 11.40 (y -16.0). The first model had a third in the middle; the photographs show a low hipped roof there.
- The middle of the front stands 1 m before the wings, with quarter-round corners. The first model had a flat front.
- The left wing has two windows, the right wing one.
- The last part of the right side steps back 2 m at y 5.0. The street map has the same step.
- Outer lines at the walls, 3 to 5 m up: x -13.91 to 14.21, y -19.72 to 18.55.

### The street map

The house replaces OpenStreetMap way 152184311. Its outline lies within half a metre of the model everywhere except at the front, where the map
draws one straight line at y -19.45.

## What was decided

- **The left side and the back are a guess.** No photograph shows them. They repeat the bays of the right side in a plainer form, with one stage door at the back.
- The letters KT over the door stay: they stand for the theatre, not for a firm. The two plaques beside the door carry lines, no words.
- Left out: posters, the banner, the house number, the cartoon goat beside the door.
- Colours were compared as numbers in linear light. The sunlit wall in the photograph is .61 .57 .45, the white .67 .68 .66, the stone .43 .37 .24.

## What still differs from the photographs

- The kind of tree behind the house is a guess where the photographs show only a dark crown; the bushes at the right are thinner than the real hedge.
- The hipped roof shows less over the balustrade than in the photograph of 2013.
- The carved parts are simpler than the plaster ones; the lions share one face.
- The flat lamps on the foot of the pilasters do not shine.
- The ground is flat. In reality it rises about 35 cm from the front right corner to the back right corner; the foot goes down to -3 m, so the land may rise.

## The proof

`check.py` ends with 0 on the finished build. A copy built on purpose without slabs, balustrade and steps (`build.py -- walls plinth roofs`) fails: wrong outer lines, open edges, no balusters.

## What the map needs

- `ground.json`: paving, lawns, trees. The fence, hedges, bushes and low lamps are in the model: do not put them there twice.
- Tall black and gold street lamps with two globes along the kerb; a round advertising column at the front left (without words).
- Ground level: 0 at the front, 0.2 at the front right corner, 0.55 at the back right.
