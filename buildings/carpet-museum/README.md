# Carpet Museum (Azərbaycan Milli Xalça Muzeyi)

The museum in the shape of a rolled carpet in the seaside park, 2014, architect Franz Janz. Made from code. `shape.py` is the form as numbers, `roll.py` the carpet
with its plates, ribs and glass, `base.py` everything under and beside the roll, `textures.py` the pictures, `view.py` the eyes for the test pictures, `check.py`
the proof, `lines.json` the outer lines it holds. Shared code is in `../kit`. Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB | Build |
| --- | --- | --- | --- | --- |
| `CarpetMuseum.glb` | 256,835 | 8 | 19.5 | 11 s, 0.6 GB |
| `CarpetMuseumHit.glb` | 540 | | | closed bodies; the way under the canopy is open |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/museum/CarpetMuseum.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/museum/CarpetMuseum.glb hit=/tmp/museum/CarpetMuseumHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/museum/CarpetMuseum.glb /tmp/pictures street close corner back above end sky=<some .hdr>
```

`gpu=OPTIX` takes the corner shade from the graphics card and `quick` leaves it out, both for trials. Two builds gave the same file.
Zero is as in `first-outlines.json`: x along the roll, y to the side of the entrance and the park, z up, zero on the paving before the entrance. Place and turn stay.
All walls go on to 4.2 m below zero. That is needed: the ground falls by about 2 m towards the end B (x above 60).

End A is the one with x below zero, at the avenue. End B is the other one.

## What the photographs say, against our first list

- The skin is not red and blue. It is silver-grey metal with bronze stars. The colour comes from the sky in it.
- One field is 3.71 by 3.75 m, of 3 by 3 plates, with one star of eight rays in a double frame. 31 fields lie along the roll, eleven and a bit go round it.
- A dark groove runs along the roll on the park side at 13.7 m. One row of fields and the top lie above it, two rows below. Its strip window (x -11.3 to 11.1) sticks out over it.
- Both ends are cut straight, with a plain gold band 3 m wide. Six gold ribs with dark gaps run along every cut edge, round the roll and round both flaps.
- The carpet unrolls twice: at the end A up into the canopy over the entrance, at the end B down to the lawn.
- At both ends a glass wall with slanted white bars stands 2.4 m behind the cut.
- Below and beside the roll: a long blue glass wall, the dark entrance block with two sliding doors and green glass leaning out over it, a restaurant terrace with
  a glass rail, a box for the restaurant's sign, a glass pavilion, a round grey drum and pale stairs with a red runner.

`Rib` is its own material: at night these ribs glow. A game light can sit on it.

## The first model, and the numbers now

The first model (`first-outlines.json`) stood at the right place but was not right in shape. So the outlines were not kept:

| | First model | Measured |
| --- | --- | --- |
| Along the roll | -60.3 to 60.3 | -60.4 to 60.4 |
| Top | 23.2 m | 19.5 m |
| Roll across, at 11.6 m | y -22.6 to 1.2 | y -27.3 to -4.4 |
| Canopy, end A | y to 15.1, x to -28.4 | y to 15.6, x to -24.1, underside 3.3 to 6.1 m |
| Flap, end B | y to 21.1, from x 42.8 | y to 19.6, from x 38.0, tip at 0.5 to 1.6 m |

## How the sizes were found

Nine photographs were solved together: place, turn and zoom of each camera, and the line of the carpet seen from the end. Known points come back within 1 to 2
pixels of a 1920 pixel picture. This gives the form but not its size. The size is set so that the cut ends lie at 60.4 m as in the first model. The outline in
OpenStreetMap (120 to 123 m), doors (2.5 m) and people (1.6 to 1.8 m) agree with it. LIKELY within 2 percent.

- `ROLL` and `FLAP` in `shape.py`: the skin as points across the building. The sheet is 1.10 m thick.
- Bars in the glass of the ends: read from two photographs of the end A. The end B has the same ones here.
- Glass is closed and shiny, no see-through material. What is behind it is painted.

## Colour

Share of the sky's brightness, linear, red / green / blue, under the grey sky of March 2015:

| | Photograph | Render |
| --- | --- | --- |
| Carpet, row below the groove | .33 / .28 / .25 | .27 / .24 / .23 |
| Carpet, row above the groove | .69 / .64 / .62 | .61 / .56 / .53 |
| Carpet, underside | .17 / .13 / .10 | .08 / .08 / .07 |
| Gold end | .12 / .09 / .07 | .17 / .13 / .10 |
| Dark plates of the box and the block | .05 / .05 / .05 | .03 to .07, neutral |
| Glass rail | .09 / .13 / .16 | .08 / .14 / .16 |
| Pavilion glass | .08 / .10 / .11 | .09 / .11 / .11 |
| Glass under the terrace | .01 / .02 / .02 | .03 / .04 / .05 |
| Ribs with their gaps | .08 / .07 / .04 | .10 / .08 / .05 |

## What stands around, within 60 m

- Paving before the entrance and along the building: slabs of dark blue-grey stone, about 1.2 by 0.6 m, with thin pale joints. Low grey kerbs. Some round pale manhole covers.
- Between the paving and the building: lawns that climb to the wall of the terrace and to the flap, up to 1.5 m. A stair of pale stone with a red runner (in the model) goes up between them.
- Near the entrance, before the leaning glass: a row of low cream stone blocks to sit on, 2 to 3 m long.
- Benches of brown wood on a dark slanted foot; wooden plant tubs; barrel-shaped bins with a carpet pattern; round white tubs with a gold line and clipped box balls.
- On the east lawn: a low round wall of pale stone, about 5 m across, with one plane tree in it.
- Lamp posts: black iron, ornate, two arms with half-round globes hanging from them, about 5 m.
- Before the end A: a few dark pines, a lawn, a flower bed with palms, then the avenue with white and yellow lines.
- At the end B: pale steps down to the lower paving, pines.
- Must not be there: the two yellow cranes of 2015 (they stood on another site), advert banners on the end wall, parasols and tables.

## What is guessed

- The back (y below -20): no free photograph shows it. The carpet goes on evenly, below it a plain grey wall with three small doors.
- The top of the canopy: carpet as on the flap of the end B, where a photograph shows it.
- The two doors at the end B and the one at the far corner of the end A.
- The sign box is empty: the name on it changed (2015 and 2020 differ).

## What still differs

- The star is our own drawing. From near, its inner figures are not those of the building.
- The underside of the roll is darker than in the photographs (table above); the real one gets more light back from the ground.
- Real plates mirror the sky more unevenly than here.
- Lamps, menu boards and the museum's small lettering on the entrance block are left out.

## Proof

The last run of `check.py` ends with ALL GOOD (23 checks, 15 s, looks from 55 places).
A copy with the top of the roll 0.8 m higher and the gold inner side of the ends left out fails five: outer lines, 1,167 open edges,
268 looks on the back of a face, top 20.35 m, carpet 81 cm off its line.
