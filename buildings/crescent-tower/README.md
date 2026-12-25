# Crescent City tower

The tall glass tower of the Crescent development on Neftchilar Avenue, shaped like a barrel with two seams and cut off slanting. Made from code. `shape.py` is
the form as numbers, `tower.py` the glass, the seams, the hall and the open top, `foot.py` the entrances and the paved ring, `textures.py` the pictures,
`view.py` the eyes for the test pictures, `check.py` the proof, `lines.json` the outer lines it holds. Shared code is in `../kit`. Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB | Build |
| --- | --- | --- | --- | --- |
| `CrescentTower.glb` | 215,330 | 7 | 16.5 | 13 s, 0.6 GB |
| `CrescentTowerHit.glb` | 476 | | | the barrel, two porches, two canopies; the kerb is left out |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/crescent-tower/CrescentTower.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/crescent-tower/CrescentTower.glb hit=/tmp/crescent-tower/CrescentTowerHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/crescent-tower/CrescentTower.glb /tmp/pictures street close corner back above sky=<some .hdr>
```

`gpu=OPTIX` takes the corner shade from the graphics card and `quick` leaves it out, both for trials. Two builds gave the same file.
Zero is as in `first-outlines.json`: x to the right seen from the avenue, y to the back (the bay), z up, zero on the pavement. Place and turn stay.
Plinth and kerb go on 3.2 m below zero.

## In what state it is built

As in September 2026 (Formula 1 photograph): all glass is in, the top is open, no crane, no scaffolding. The photographs of March and May 2024 show the same glass.

## The map is wrong about the height and a little about the outline

| | Map | Measured, and built |
| --- | --- | --- |
| Upper edge | 210 m, 50 levels | slanting: 171.0 m at the south-west seam, 190.7 m at the north-east seam |
| Storeys | | 4.235 m each; 45 of them reach the highest point |
| Outline at the foot | a six-cornered shape, x -26.3 to 23.1, y -17.0 to 20.4 | a leaf with two seams, x -26.2 to 23.0, y -21.2 to 16.1 |
| Half way up | the same | x -29.0 to 26.3, y -27.2 to 18.7: the tower swells to 110 m and shrinks again |

So the length fits the map. The face to the avenue bulges about 4 m more than the map says and the face to the bay about 4 m less.
Probably the 210 m and 50 levels count the storeys below ground: the hotel (166 m on the map, 145 m in photographs) and the tower on the mall (170 m, about 156 m) miss by the same kind of step.

### How the sizes were found

The cameras of ten photographs were solved together with the shapes of this tower, of the tower on the mall, of the mall front and of the hotel. The tower itself
hangs on seven of them, from the hill (2.9 km) and from the street (150 m). The miss is mostly 0.3 to 1.6 times the reading error allowed for each picture (0.5 to 2 pixels of 1920). `lines.json` holds the outer lines of the model at five heights; at four
of them they are within 11 cm of the measured shape in `shape.py`, the rest being the frames. `check.py` compares every seventh corner of a pane with `shape.py` directly.

The photographs alone would move the tower 10 m, but they cannot fix it better than that; the map lies in the middle of what they allow, and a service road on the map
passes 8 m west of it. So the place on the map is kept.

## Glass

- Panes 1.67 m wide; in each storey one tall pane of 3.24 m and a closed strip of 1.0 m, one dark line on each side of the strip.
- Seams: a groove of 1.2 m with dark blue glass at its back between two warm grey metal bands of 0.5 m.
- Dark louvres in groups of five panes: one on the bay face near the north-east seam, 83 to 87 m up, seen in the photographs; two more higher up.
- Glass is closed and shiny, no see-through material. Each pane lies flat, leans by about a milliradian and is bowed a little. The rooms and blinds are painted.
- 16 panes stand a little open.

## Colour

Share of the sky's brightness, linear, red / green / blue, under a grey sky (March 2024):

| | Photograph | Render |
| --- | --- | --- |
| Glass to the avenue | .47 / .57 / .62 | .37 / .47 / .52 |
| Groove of the seam | .03 / .05 / .07 | .08 / .09 / .10 |
| Metal band beside it | .18 / .19 / .21 | .22 / .21 / .21 |

The glass is left a little darker on purpose: that photograph has a bright sky behind the camera, and in the sunny one of 2026 the glass is darker than the sky by about half.

## What stands around, within 60 m

- North: a pavement of grey slabs with a low white kerb, then Neftchilar Avenue, eight lanes of asphalt. Grey curved lamp posts. Across it the old Sailors' House (beige stone, grey roof) and the Port Baku mall.
- West: a narrow service road, 8 m from the glass at the nearest (way 503888266 on the map), and steps (way 1378423615).
- East: the shopping mall (`crescent-mall`), about 60 m away, with a paved gap between.
- South, towards the bay: the new square with stripes of grey and pinkish paving, round planters with grey kerbs, young trees on stakes, low lights, a shallow pool with fountains.
- The paved ring of 4.5 m round the glass, its kerb and the bollards on the avenue side are part of the model. The land must lie level at zero under it.
- Must not be there: cranes, scaffolding, building fence, a house that copies the old outline of the map.

## What is guessed

- The foot. No photograph shows the lowest 12 m from close by: the tall hall, two entrances with hanging glass canopies, the plinth, the paved ring. They follow the entrances of the mall next door.
- The roof 27 m below the highest point with its machines, and how the steel beams lie in the open top; only light beams and a light inner side are seen from the hill.

## What still differs

- Real panes wobble inside, so reflections of houses break up more than here.
- In the sunny photograph whole storeys look lighter by their blinds. Here some do, by less.
- The photographs show a little more blue-green in the glass.

## Proof

The last run of `check.py` ends with ALL GOOD (22 checks, 6 s). A copy with the slanting cap 1.5 m higher and every tenth pane turned inside out fails: open edges, thousands of looks
on the back of a face, the slanting edge.
