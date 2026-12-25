# Parachute Tower (Paraşüt qülləsi)

The steel tower on the seaside boulevard, built in 1936 for parachute jumps, today with a clock and a thermometer. The model shows it as photographed in **April 2019**, the newest photograph from close by. The lamps follow a
photograph of an evening in January 2016. Made from code: `shape.py` is the tower as numbers, `tower.py` builds it, `textures.py` the two pictures, `view.py` the eyes for the test pictures, `check.py` the proof, `lines.json`
the outer lines it holds. Shared code is in `../kit`. Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB | Build |
| --- | --- | --- | --- | --- |
| `ParachuteTower.glb` | 348,004 | 10 | 25.8 | 18 s |
| `ParachuteTowerHit.glb` | 228 | | 0.02 | closed bodies: stone house, steps, flower stands, tower in three steps, decks, balconies, mast |

```
nice blender -b --factory-startup -P textures.py
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/baku/ParachuteTower.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/baku/ParachuteTower.glb hit=/tmp/baku/ParachuteTowerHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/baku/ParachuteTower.glb /tmp/pictures street far door foot clock under back above top p19 n16 clock19 foot19 sky=<some .hdr>
```

`gpu=OPTIX` and `quick` are for trials.

## Place

| | First guess | Now | From |
| --- | --- | --- | --- |
| at | 127.4, -158.8, -22.9 | **127.8, -159.3**, -22.9 | OpenStreetMap node 4720927490. The height is the first guess; no photograph gives it to better than about 0.5 m |
| turn | 150.7 | **-23.0** | Here -y, the front, looks to the sea (compass 157). In the terms of the first guess, with the front to the avenue, this is 157, so the guess was 6 degrees off |

- The tower does not stand square to the paths of the park (compass 151). Three things say so: the places written in two photographs (157 and 160), the corner of the glass building behind it in the evening photograph (158), and the view
  from Maiden Tower, which looks nearly straight at one side (155, to 4 degrees). The turn is good to about 3 degrees.
- Zero is the terrace round the stone house, in the axis of the tower. In metres of the model: east = 0.9205 x - 0.3907 y, north = 0.3907 x + 0.9205 y.
- Replaces nothing in OpenStreetMap but the node.

## How the sizes were found

The cameras of three photographs (2010, evening 2016, 2019) were solved together with the tower: 15 heights with three corners each, mean error 5 points in a picture 5,720 high. The scale is the known height of 75 m from the
promenade to the tip. It fits two things that were not put in: the camera of the evening picture lands 52 m from the axis, its written place says 51 m, and the door comes out 2.0 m high.

| What | Size above the terrace |
| --- | --- |
| Stone house | 4.8 m high, 6.6 m wide, crown 6.96 m |
| Legs | on one straight line from 3.10 m from the axis at the foot to 1.46 m under the lookout |
| Levels | 9.2, 17.6, 26.0 (lower gallery), 34.6, 41.9, 53.7, 59.3, 63.7 m |
| Clock | two decks of 9.1 x 9.1 m, 43.6 to 46.2 and 46.8 to 49.3 m |
| Lookout | 5.0 x 5.0 m at 63.7 m, a balcony 1 m deep to the left and to the right |
| Cage, mast | to 69.7 m, tip 74.4 m |
| Stair | straight flights to and fro, 3.05 m each, a landing on the left and on the right by turns |

## Lamps

Six materials carry a weak light of their own in the file (`emissiveFactor`), too weak to show by day. The game sets their strength at night.

| Material | What | Colour at night |
| --- | --- | --- |
| `Clock` | the pieces of the upright bars that form the figures: time above (16:30), warmth below (24 °C), on all four sides | red |
| `Frame` | the line round each panel | white |
| `Line` | thin strips on legs, long braces and level bars up to 42 m, and short tubes on the crown of the house | white |
| `Green`, `Red`, `Blue` | small floodlights on the landings that shine on the stair: green below 26 m, red up to the clock, blue above. `Red` is also the lamp on the tip | as named |

By day the figures cannot be told from the other bars, as in the photograph of 2019. For the glow on the stair the game can put a point light at each landing: x 2.4 or -2.4, y 0, one every 3.05 m.

## Colour

Compared as numbers in linear light, under the even grey sky of 2019, sky set to 1. Steel legs .56 .51 .42 in the photograph, bars of the clock .30 .26 .21, stone .56 .33 .12. The photograph is worked over and very yellow, and
sunlit stone of 2010 is paler, so the stone here is less yellow than in 2019.

## What the map needs, within 60 m

Metres of the model. Forms from OpenStreetMap, looks from the photographs.

- **Terrace** round the house: flat, pale grey slabs, at 0. Hewn yellow stone wall about 0.9 m above it along the sea side, broken by wide steps of dark grey stone (4 steps, 0.6 m) with small lamps set in them. Retaining walls at (-29, -10) to
  (-28, -19) and steps from (-25, -7) down to (-24, -20).
- **Promenade** towards the sea, from about y -20 on: pale grey slabs of 40 cm with bands of darker grey, laid as large diamonds.
- Lawn: (-11, -25), (-11, -31), (30, -28), (29, -21), with a low dark kerb and five or six slim clipped cypresses, 5 m high. Behind, towards the avenue: (-24, 30), (50, 37), (69, 65), (68, 103), (-28, 103).
- Paved square to the left: (-62, 23), (-29, 27), (-25, -7), (-58, -11). Paths: (-27, 12) to (28, 18) to (52, 18), and (54, -13) to (-24, -22) to (-56, -25).
- Trees: dark pines and planes, 8 to 12 m, from y 25 on towards the avenue. None within 12 m of the house. In 2016 clipped spiral bushes stood right of the steps.
- Lamps: black posts of 6 m with four hanging globes on the promenade; on the terrace a stone column with five upright white globes.
- The glass office house (way 152192304) stands 58 m to the right; its pointed grey end shows behind the tower.
- Must not be there: the containers, the board and the shop kiosk of 2019, the parasols of 2010.
- Free room: nothing higher than 1 m within 8 m of the house.

| x, y | Height | How known |
| --- | --- | --- |
| 0, -4.7 (before the front) | 0 | zero |
| 6.5, -0.7 (foot of the door steps) | 0 | photograph 2010, to 0.2 m |
| 4.7, 0 and -4.7, 0 | 0 | photographs 2010 and 2016 |
| 0, 4.7 (avenue side) | 0 | guessed |
| 12, 12 and -12, 12 | 0 | guessed |
| 0, -16 (terrace) | 0 | photograph 2019 |
| 0, -24 (promenade) | -0.6 | photograph 2019, four steps counted |
| -24, -20 (foot of the steps) | -0.6 | the same steps, the place from OpenStreetMap |

All walls go down to -3 m, so the ground may lie lower.

## What was decided

- Flower stands with two sago palms stand on all four corners. Photographs show three of them; the one behind, on the left, is repeated.
- The side towards the avenue is in no close photograph. The lattice is the same on all sides; the stone wall there is plain.
- Which aerials, boxes and dishes hang where follows 2019 roughly; they change from year to year. No firm's name is on them.
- Net fences are real wires of 8 mm, a little thicker than in truth, so that they last to the eye.

## What still differs from the photographs

- More loose cables and small clamps hang in the real tower.
- Rust is painted by chance, not where it is.
- The bars of the clock are 9 cm apart and even; the real ones are bent here and there.

## Proof

Checked with `check.py`: all checks pass, two builds give the same files.

A copy with a mast one metre too high fails, as it should:

```
FAIL top at 75.40 m, 74.4 in the photographs (within 0.1)
```
