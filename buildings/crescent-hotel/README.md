# Crescent Hotel (Aypara hoteli)

The hotel in the shape of a crescent with its tips down, on its own quay in the bay. Made from code. `shape.py` is the form as numbers, `ring.py` the crescent and
the two glass towers inside its legs, `podium.py` the low building, the quay and the boulders, `textures.py` the pictures, `view.py` the eyes for the test
pictures, `check.py` the proof, `lines.json` the outer lines it holds. Shared code is in `../kit`; the glass comes from the new `kit/lattice.py`.
Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB | Build |
| --- | --- | --- | --- | --- |
| `CrescentHotel.glb` | 802,509 | 10 | 52.4 | 39 s, 1.3 GB |
| `CrescentHotelHit.glb` | 2,188 | | | eight closed bodies; the arch is open above the leaf roof |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/crescent/CrescentHotel.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/crescent/CrescentHotel.glb hit=/tmp/crescent/CrescentHotelHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/crescent/CrescentHotel.glb /tmp/pictures street close corner back above sky=<some .hdr>
```

`gpu=OPTIX` takes the corner shade from the graphics card and `quick` leaves it out, both for trials. Two builds gave the same file.
Zero is as in `first-outlines.json`: x to the right seen from the bay, y to the back, z up, zero on the quay. Place and turn stay. The quay wall and the ground
under the boulders go on 3 m below zero and more.

## In what state it is built

Finished, without cranes and without scaffolding.

- Newest photograph, Formula 1 race of September 2026: all glass is in, no crane, the cleaning machine stands on the top on white rails.
- March and May 2024: all glass is in; scaffolding stands only round the top storey under the leaf roof. This storey is built here as the parts that
  show through the scaffolding (glass, brown slats) suggest.

## The first model was wrong

Turn and middle are kept. Height, width and depth are not, so the outer lines are more than 5 cm off and `check.py` holds the measured ones.

| | First model | Measured |
| --- | --- | --- |
| Top of the crescent above the quay | 166.4 m | 145.0 m |
| Greatest width of the glass | 177 m | 168 m, at 60 m height |
| Depth | 33 m everywhere | 41 m at the foot, 27 m at 80 m, 17.5 m at the top: the two faces lean towards each other |
| Arch | | inner curve up to 98.5 m, 131 m wide at the widest |
| Between the legs | open | two rounded glass towers, 69 m apart, up to the arch |
| Foot | | a wavy white low building, 167 by 83 m, with a leaf-shaped roof between the legs |

### How the sizes were found

The cameras of six photographs were solved together with the shape: the outer and the inner curve as smooth lines, the depth as a function of height.
The pictures lie over the photographs from all six places (`p2022_hill`, `p2024_hill`, `p2026_race`, `p2024_back`, `p2024_quay`, `p2024_near` in `view.py`).
Average miss: 0.3 to 1.6 pixels for the far ones, 2.0 to 2.6 pixels (about 0.3 m) for the near ones, all 1920 pixels wide.

The scale hangs on three things that agree:

- the hill photograph of 2024 knows its place (2.87 km away) and its lens;
- the outline of the low building in OpenStreetMap;
- the storeys: 4.41 to 4.43 m from the photographs, 4.39 m from the firm that made the formwork ("123 m, 28 storeys"). The model takes 4.393 m.

Wikipedia and the Skyscraper Center give 166 m. That needs storeys of 4.8 m or a zero 21 m lower, and it fits none of the photographs. If the game wants
the famous number, scale the whole building by 1.145; then its width becomes 192 m and no longer fits the map.

## Shape and glass

- Faces: panes 1.45 m wide, for each storey a tall pane and a closed strip of 1.09 m. Rows are level, uprights are upright; both are cut along the curves.
- Side strip: the same storeys on 36 panes of depth at most; over the top the rows go by length.
- Metal edges: 1.05 m along the outer curve with two dark grooves (they hold the night lights), 1.75 m along the inner one.
- Under the arch: dark blue-grey plates, 2.4 by 0.9 m.
- Open vents: 16 dark panes in front, 15 at the back, where the photographs show them.
- Glass is closed and shiny, no see-through material. Each pane lies flat, leans by about a milliradian and is bowed a little. What is behind is painted.

## Colour

Share of the sky's brightness, linear, red / green / blue, under a grey sky (March 2024):

| | Photograph | Render |
| --- | --- | --- |
| Front glass, high | .30 / .37 / .42 | .32 / .37 / .41 |
| Side glass, high | .29 / .38 / .45 | .26 / .34 / .38 |
| Side glass, middle | .28 / .33 / .36 | .24 / .31 / .35 |
| Metal edge | .21 / .25 / .28 | .23 / .25 / .28 |
| Glass of the low building | .03 / .05 / .07 | .05 / .07 / .08 |
| Glass towers | .07 / .14 / .21 | .04 / .08 / .12 |

## What stands around, within 60 m

- West and south, towards the bay: a slope of rounded beige and grey boulders, 0.6 to 1.5 m, from the quay down into the water. It is part of the model.
- South-east: the quay has a low grey concrete parapet (in the model). East of it lies open building land; a port crane stands farther off.
- West, across a narrow water: the promenade. Asphalt and grey paving, a white stone balustrade with steel rails, farther on a black cast-iron
  railing with wheel shapes, dark posts with two white globes, dark conifers. The ferry terminal is to the north-west.
- North and north-east: a square with stripes of grey and pinkish paving and round planters, slanted modern lamp posts, a shallow pool with a curved road
  bridge on posts, and the shopping mall (Crescent Mall / Deniz Mall): low, upright plates in dark brown and beige.
- Must not be there: no lawn at the foot, no trees on the quay, no crane, no scaffolding, no flat road through the arch. The low building and the leaf roof fill
  the space between the legs.

## What is guessed

- The north side of the low building: in all photographs the mall or scaffolding hides most of it. Doors are not shown anywhere.
- The paving of the quay: grey slabs. In 2024 it was still building ground.
- The upper side of the leaf roof away from its edge, and the plates on it.

## What still differs

- The glass towers inside the legs are a little darker than in the photographs (table above).
- Real panes wobble inside, so reflections break up more than here.
- The two far photographs from the hill show some panes lighter by lamps or blinds; here they differ a little and evenly.
- The hill photograph of 2022 lies 1 to 2 m off at the top: that picture is stretched by about 1.4 percent.
- Brown slats and mosaic panes of the low building stand in the same kind of groups as in the photographs, not each in its place.

## Proof

The last run of `check.py` ends with ALL GOOD (21 checks, 142 s). A copy with the top 0.8 m higher and the plates under the arch left out fails six
checks: outer lines, open edges, 3,240 looks on the back of a face, top, curves.
