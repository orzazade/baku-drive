# Puppet Theatre (Abdulla Şaiq adına Azərbaycan Dövlət Kukla Teatrı)

Built in 1910 as the cinema Phenomenon, later rebuilt as the puppet theatre. The model shows the house as photographed in October 2014, after its repair:
pale yellow walls, white ornament, a foot of yellow stone.

Laid from code. `hall.py` is the building, `ornament.py` its carved parts, `view.py` holds the eyes for the test pictures, `check.py` its numbers for the
proof. Walls, balustrade and scale roofs come from `kit/painted.py`, the clay for the carved parts from `kit/baroque.py`. Sources: `SOURCES.md`.

| | |
| --- | --- |
| House | 722,331 triangles, 6 materials, 8 pictures up to 2048 px (all from other folders), 31.4 MB |
| Hull for cars (`PuppetTheatreHit.glb`) | 156 triangles, closed, thinnest part 1.40 m |
| Build on a Linux laptop | About 60 s on the processor; two builds gave the same file |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/pt/PuppetTheatre.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/pt/PuppetTheatre.glb hit=/tmp/pt/PuppetTheatreHit.glb
nice blender -b --factory-startup -P view.py -- /tmp/pt/PuppetTheatre.glb /tmp/pictures front side corner street door window head near left back above above2 sky=<some .hdr>
```

`gpu=OPTIX`, `quick`, `keep=1` and `fine=2` are for trials.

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

- The carved parts are simpler than the plaster ones; the lions share one face.
- The flat lamps on the foot of the pilasters do not shine.
- The ground is flat. In reality it rises about 35 cm from the front right corner to the back right corner; the foot goes down to -3 m, so the land may rise.

## The proof

`check.py` ends with 0 on the finished build. A copy built on purpose without slabs, balustrade and steps (`build.py -- walls plinth roofs`) fails: wrong outer lines, open edges, no balusters.

## What the map needs within 60 m

- Round the house: a strip of lawn about 2 m wide with a low kerb, cut by the steps at the front (x -3 to 8, out to y -22.8) and at the right side (y -10.3 to 0, out to x 16.5).
- Free room: nothing above 1 m within 6 m of the front, so the ornament can be seen.
- Before the front and on the right side: pale grey-beige block paving. Clipped round and square bushes stand on it, with black bollard lamps about 0.9 m high.
- Along the kerb at the front: a black iron fence with a pattern of rings, and planters. Behind it the avenue with several lanes.
- Tall black and gold street lamps with two globes; a round advertising column (leave it without words).
- Trees at the left, at the back right corner and behind the house; hedges and larger bushes at the front right.
- Ground level: 0 at the front, 0.2 at the front right corner, 0.55 at the back right.
