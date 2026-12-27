# Flame Towers (Alov Qüllələri)

Three glass towers and the low building between them, made from code. `shape.py` is the form and the place, `tower.py` a tower, `podium.py` the building
between them, `textures.py` the pictures, `view.py` the eyes for the test pictures, `check.py` the numbers for the proof, `lines.json` the outer lines
the check holds. The shared code is in `../kit`; glass walls, plates and railings come from `kit/curtain.py`. Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB | Build |
| --- | --- | --- | --- | --- |
| `FlameSouth.glb` | 228,958 | 4 | 17.1 | 8.4 s |
| `FlameNorth.glb` | 232,976 | 4 | 17.3 | 8.7 s |
| `FlameWest.glb` | 253,970 | 4 | 19.0 | 9.1 s |
| `FlamePodium.glb` | 50,873 | 8 | 5.2 | 5.5 s |

Hulls for cars (`<Name>Hit.glb`): 752 triangles for each tower, 392 for the podium, closed. Everything together takes 33 s and 0.5 GB on a Linux laptop.
Two builds gave the same files. Every foot goes on as a wall below the ground: 8 m for South and West, 16 m for North, 18 m for the podium.

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/flame
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/flame/FlameSouth.glb hit=/tmp/flame/FlameSouthHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/flame/FlameSouth.glb /tmp/pictures sea street foot slot above p031 sky=<some .hdr>
```

The first command writes all eight files. `only=FlameNorth` builds one, `gpu=OPTIX` takes the corner shade from the graphics card for a trial.
The final files are made on the processor. The check runs once per file; the file name tells it which numbers count.

## Place

Zero of a tower is as in `first-outlines.json`: x to the tip, y to the left of it, z up, zero at the foot. **North and West stand elsewhere than in
the first models.** Move them, or their tops do not line up with the photographs:

| | x, y, z | turn | first model |
| --- | --- | --- | --- |
| South | -1328.7, -1208.0, 83.7 | 72 | same |
| North | -1351.3, -1037.5, **78.0** | **-85** | z 71.6, turn -82 |
| West | -1421.2, -1119.1, **69.0** | **-175** | z 80.7, turn 178 |

The podium is one body that touches all three towers. `FlamePodium.glb` has the origin and the turn of FlameSouth and is made for the places above.

How this was found: the cameras of five photographs were solved together with the shape of the towers (`view.py` keeps them: `p014`, `p031`, `p028`,
`p019`, `p004`). The average miss is 3.7 pixels in a picture 1920 pixels wide. OpenStreetMap gave the outlines at the ground and the turns (83.4 and
174.8 degrees along the inner faces).

Not certain: with the map's distances held fixed, the photographs would also allow all three tops to be 10 to 15 m lower above the ground. The known
heights (182, 161 and 165 m) were kept. The solved eye of `p004` lies under the test ground; use the others.

## Shape

| | |
| --- | --- |
| Height | South 182.0 m, North 161.0 m, West 164.9 m, small cap and rod on top |
| Plan | a leaf: two bulging sides meet in a tip; the side away from the tip is a third, slightly hollow face of glass |
| Floor to floor | South 4.55 m, North 3.72 m, West 3.78 m |
| Row | one tall pane and one strip of 1.05 m |
| Pane width | South 1.45 m, North 1.60 m, West 1.38 m |
| Dark lines | two, with one floor of glass between: South 144.4 to 148.9 m, North 127.4 to 131.8 m, West 124.0 to 128.4 m |
| Podium | roof 24.8 m above the zero of South, leaning blocks 26 to 28.3 m, red box 43.6 m |

### Where the photographs differ from the usual description

- The glass is closed up to the tip. There is no open steel top.
- There is no open slot between two shells. What looks like one is the hollow inner face, with a dark line along each edge.
- The glass is blue-green everywhere. It looks bronze only in photographs taken at sunset.
- The low building is clad in green-grey plates laid like shingles, climbing to the right, not in pale stone.
- Behind nearly every pane hangs a pale blind with a darker border. About one pane in a hundred is dark.

## Glass

Closed, shiny panels, no transparent material. Each pane lies flat, leans by about a milliradian and is bowed a little, so the sky breaks differently in
each. The blind, its border and the rare dark room are painted on the pane. Lines are real bars, 6.5 and 8.5 cm wide. From the sea they are thinner than a
pixel and blend into the tone of the glass.

By day the LED bars show only as a thin grey line on the level bars. They have a material of their own (`Led`), so the game can light them at night.

## Colour

Share of the sky's brightness, linear, red / green / blue:

| | Photograph | Render |
| --- | --- | --- |
| South, middle, grey sky (`p031`) | .30 / .35 / .33 | .30 / .35 / .35 |
| South, top, grey sky | .41 / .46 / .44 | .31 / .36 / .36 |
| North, west side, grey sky | .18 / .22 / .22 | .15 / .20 / .20 |
| Plates, side in shade | .15 / .16 / .13 | .15 / .16 / .14 |
| Red box, side in shade | .29 / .02 / .04 | .23 / .03 / .04 |

The clouds in the photograph are brighter near the top than in the test sky, so the second row says little. In full sun there is no number: the free test
sky has clouds, the photographs a clear blue one.

## What stands around

From photographs and OpenStreetMap, for the map. East and north in metres from 40.3597 N, 49.8262 E; the middle of South is at (57, -64), of North at
(34, 106), of West at (-35, 25).

- East: Mehdi Hüseyn Street, asphalt, two one-way roads, 50 m east of South and close to North's foot. It falls to the north; how much is not measured,
  the podium allows for 7 m in 100 m. A
  crossing at (95, -32) leads to a footway to the mosque and the funicular.
- South-west: Parlament Avenue, asphalt, two one-way roads with a green strip, 35 to 55 m from South and West. Crossings with lights at (-3, -66) and
  (-34, -32), lights at (-82, 21), bus stop "Milli Məclis" at (3, -99).
- South: the avenue and the street meet in a wide loop with lawns at (29, -113), (76, -124) and (50, -139).
- Service roads: along West's back from (-68, 6) to (-80, 48); between West and North from (-35, 92) to (-22, 227), lift gate at (-38, 97); up to the
  east front at (78, 39) and (64, 83), gate at (99, 49). Car park at (-56, -107).
- East of the street: three beige blocks of flats, 12 floors, salmon balconies and roof houses, at (106, 127), (119, 79) and (92, 174). Fences from
  (128, 4) to (193, 33) and along the street from (91, 59) to the north.
- South-east: the Mosque of the Martyrs at (143, -121), sand-coloured stone, grey ribbed dome, two round minarets with pointed caps; in front of it the
  arched glass roof of the upper funicular station with a pale steel rim.
- Trees: dark, wide pines on the whole slope between the street and the sea, higher than the street lamps. They hide the lowest 10 to 15 m of the podium
  from the south-east. Two or three small round trees stand on the podium roof beside South (not in
  the model).
- Lamps: on the park terraces cream posts with five white globes.
- Must not be there: no houses between the towers, no open square at their feet on the seaward side, no lit LED
  picture by day.

No free photograph shows the paving at the foot. Grey stone slabs are a guess.

## The flag on the screens

`flag-show.hlsl` is the code of a material: the flag as cloth that runs round the tower in slow, big folds, with light and dark sides, crescent and star in the red. Inputs `P` (cm, z up from the foot), `H` (cm), `A` (radians round the tower), `T` (seconds). It
gives light, 0..1, and needs no picture. There is no seam where `A` begins again. The crescent comes three times round the tower and runs with the cloth, once round in three minutes. The show of the real towers was only read about (flames, the colours of the
flag, a figure with a flag, water, a change about every two minutes); no film of it was free to fetch, so the folds are from films of real flags.

## What is guessed

- The west side of the podium, the doors, the canopies and everything the pines hide.
- Where the few dark openings and open windows are, except those in the dark lines of South and West.
- The machines, skylights and most sunshades on the podium roof.

## What still differs

- Reflections in the real panes wobble inside each pane. Here each pane is smooth and only bowed.
- Between South and the red box a strip of sky shows from the park, about 3 m wide; in the photograph they overlap. The leaning blocks stand a little
  too upright.
- The grey box beside the red one has a woven pattern in the photographs and is plain here.
- Low down, the photographs disagree with each other by 2 to 4 m about the width of the towers and the height of the podium. The model takes the middle.
- One photograph shows lower floors with two tall panes above each other. It does not say which tower, so they are left out.
