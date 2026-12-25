# Tower of the Ministry of Economy and the State Tax Service, Heydar Aliyev Avenue 155

Five glass blocks turned against each other on a low glass house, a hall with the flag in its window, and what stands on the forecourt. Architects FXCollaborative, built 2016 to
2020, opened 29 May 2021 (first planned for the Ministry of Taxes).

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/tax/TaxTower.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/tax/TaxTower.glb hit=/tmp/tax/TaxTowerHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/tax/TaxTower.glb /tmp/pictures flag avenue yard drone street close corner back above sky=<some .hdr>
```

`gpu=OPTIX` takes the corner shade from the graphics card and `quick` leaves it out, both for trials. Zero is the middle of the tower on the forecourt; x runs to the right
of the front (the avenue), y to the back, z up. Place and turn of `first-outlines.json` stay (4622.0, 4711.9, 15.3; -29 degrees). Walls and legs go on 3 m below zero.

**313,963 triangles, 9 materials, 7 pictures, 23.7 MB, hull 388 triangles; a build takes about 18 s and 0.4 to 0.7 GB.** Two builds give the same file; `check.py` ends with 0 (31 checks).

## In what state it is built

As on the photographs of the opening, May 2021: finished, no crane, no scaffolding, the flag in the window of the hall. No newer photograph with a free licence was found.

## How the sizes were found

There was no first model, only a square from OpenStreetMap. Five photographs (avenue, drone from the side, drone from above, dusk, forecourt) were solved together: 110 corners of the
blocks, camera spots free, the top held at the known 168.4 m. They fit within 4 pixels. The five cameras are in `view.py`, so render and photograph can be laid on each other.

| | Built | Compare |
| --- | --- | --- |
| Top of the frame round the roof | 168.4 m | Council on Tall Buildings 168.4 m; the map says 170 |
| Width of the lowest block, coat included | 34.4 m | engineers: floors 33 m wide at the foot |
| Width of the top block | 27.8 m | engineers: 27 m at the top |
| Turn | 0.25 degrees a metre, 36.5 degrees to the top, against the clock seen from above | architects: 40 degrees in all, 1.2 a floor |
| One block / from block to block | 26.0 m / 29.7 m | five floors of 4.42 m and a terrace |
| Low house | 18.9 m high, 46 m wide at the ground, 35 m at its top edge, 37 m deep | the square of the map (39.3 m) lies between |
| Hall | 30 m wide in front, 25 m at the back, 32 m long, top at 19.7 m, lowest edge at 6.4 m | |

`first-outlines.json` holds a box of 81 by 46 m. The built one runs from x -67.8 to 21.3 and y -31.7 to 26.0, because the low wing behind the hall and the two garage stairs belong to it.

## What is guessed

- The back of the low house (no photograph): the same frame and glass as in front, with a balcony. The end of the hall towards the back is seen on one photograph: blue glass.
- The low wing: seen from the front and from behind, its length (22 m) is estimated.
- Plants on the terraces: the architects write of green terraces; the photographs show the boxes too small to tell. They are low shrubs in white boxes, with benches.
- The dark line in each glass wall (one upright, one level) is measured on two walls and mirrored on the others.
- The flag is printed on the panes as in 2021.

## Colour

Slats and frames: warm white, matched to the sunlit side of the daylight photograph (about 200, 190, 180 in the picture). Glass: blue, sends back about 32, 42 and 50 percent
of the sky in red, green and blue. Slats of the hall: sand and brick red in turn.

## What lies round it (for the map, in metres of the model)

The avenue runs along the front, its near kerb at about y -52. From the avenue to the house:

- y -52 to -40: pale paving, small slabs, almost white (0.50 grey), with old round lamps of the avenue at the kerb.
- y -40 to -33: a strip of shrubs and young trees in grass, broken by two paved ways.
- y -33 to -26, x -55 to 10: grass with the two garage stairs (they are part of this model, at x -46 and 0.6, y -29.6). Do not lay a road there.
- y -26 to -20: a one-way drive, dark asphalt, white dashed line, yellow arrows from right to left; it bends round the right side at x 24 to 30 (there under the overhang up to
  x 22, 5 m clear) and goes on to the back. On the left it turns out at x -60.
- y -20 to the house: pale grey paving with thin square lamp posts, 6 m high, two and two; grass wedges under the hall at x -38 to -24, y -20 to -14.
- Left, x under -70: a large lawn, slightly raised behind a low white wall, bare small trees. Behind the lawn the long white building with columns (not in this model).
- Right, x 32 to 45: a second narrow drive with a hedge, then the ramp of Muzaffar Narimanov Street that dives under the avenue from x 49 on, with concrete walls.
- Back, y over 30: a car park, asphalt with white bays, to y 80.
- Must not be there: any other house within 45 m of the tower, fences in front, the building site of the older satellite pictures. The Azersu tower stands about 100 m to the right.
