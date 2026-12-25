# Juma Mosque, Old City

The Friday mosque of 1899 on Asaf Zeynalli street: a square hall of pale limestone under a dome of sixteen faces, a deep carved portal, a carved gate on the street, and the round minaret of
1437 beside it. Built as it stood in **2016 to 2019**; the back as in **February 2024**.

| | |
| --- | --- |
| Files | `JumaMosque.glb` (14.7 MB), `JumaMosqueHit.glb` (what cars bump into, 1,604 triangles) |
| Triangles, materials, pictures | 174,988, 8, 17 |
| Build | about 13 s and 0.5 GB of memory with 5 threads |
| Size | x -14.0 to 19.9, y -23.5 to 16.1 (hall, terrace, gate and minaret); minaret 21.8 m high |
| Zero | the street before the gate. The terrace lies 1.2 m higher |
| Place and turn | as in `first-outlines.json` (-582.1, -511.1, turn -76) |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=JumaMosque.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- JumaMosque.glb hit=JumaMosqueHit.glb
blender -b --factory-startup -P view.py -- JumaMosque.glb <folder> street p_door p_front p_right sky=<some .hdr> samples=40 scale=.5
```

`shape.py` holds the measured lines and heights, `body.py` the hall and the dome, `porch.py` the two portals, `court.py` gate, terrace and steps, `minaret.py` the minaret, `hull.py` the hull,
`carving.py` the carved patterns, `textures.py` the pictures.

## What was wrong with the first model

- **The minaret stood inside the hall.** It stands free on the right, its middle at x 16.85, y 2.0, joined to the hall by a low block.
- The first model had no portal in front of the hall, no terrace and no gate. So the outer line is new: the hall itself fits OpenStreetMap way 299418024, the portals stand 3.35 m before it
  and behind it, the gate stands on the street at y -22.5.
- Place, turn and front (the portal looks to the street) are right.

## Shape

Five photographs were solved together (`SOURCES.md`). Metres; x to the right of the front, y to the back:

| | |
| --- | --- |
| Hall | 21.7 wide, y -10.6 to 9.8, corners cut by 1.15; cornice 8.72, parapet 8.92 |
| Portals | two square piers, x 2.72 to 4.19, 3.35 deep, top 8.28; arch 1.64 wide in the clear |
| Dome | middle at x 0, y -0.4; radius 2.65, 9.75 to 12.9 high |
| Minaret | radius 2.92 at the street, 1.62 under the balcony; band of writing at 15.2 to 15.6; cap up to 21.3, its tip 21.8 |
| Gate | 4.0 wide, 5.3 high, passage 2.46 wide and 3.66 high at y -22.5 |

## Colour

Compared as mean of patches in linear light, red/green and blue/green. Photographs in the sun give the walls 1.23 to 1.34 / 0.45 to 0.67 and the minaret 1.27 to 1.32 / 0.48 to 0.66; the one under a grey sky 1.20 / 0.76. The model under the test sky gives walls 1.25 / 0.69, minaret 1.24 / 0.71, and in the shade 1.15 / 0.80: between the two, a little on the cool side, because the first limestone houses came out too yellow.

## Decided here

- **The writing over the door** is the Bismillah with the year ١٣١٨ (1318). The words on the gate can not be read in the photographs; the Bismillah stands there too, in Kufic letters.
- **The left side** has a plain field between two strips where the niche to Mecca lies behind the wall, no window: so it is in the photographs.
- **The back portal** has brown wood and glass behind a low terrace wall. The heights of the lanes behind the mosque are estimates.
- The small wooden pavilion that stands on the terrace since 2019 is built. So are the loudspeakers on the minaret. Cables, signs and flower pots are left out.
- No two stones are alike; soot and rain lie under the ledges as in the photographs.

## What the map must change around it (within 60 m)

- **Take out**: way 299418024, and the first model's minaret at the hall.
- **Ground** (metres over the street before the gate): x -6, y -19: 0; -12, -13: 0.05; -20, -8: 0.1; 4.5, -20.4: 0.45; 8, -16: 0.85; 11, -12: 1.2; 14, -8: 1.5; 17, -3: 1.75; 20, 3: 1.95. Down the street
  at 0, -40: -0.2; 25, -20: 1.0. The street climbs to the right past the gate. The model brings its own terrace, steps and terrace walls; no ground may stand higher than 1.2 inside
  this line: (-3.1, -19.6), (-6.4, -15.9), (-9.3, -12.4), (-12.3, -8.9), (-13.4, -3.2), (-13.6, 3.0), (-12.9, 9.2), (-10.6, 14.6), (0, 15.7), (9.6, 12.4), (11.6, 9.2), and before the hall (13.1, -7.5), (7.3, -15.2), (4, -19.6).
- **Paving**: stone slabs from wall to wall in the streets (OpenStreetMap ways 154090801, 165508016, footway 165508070); grey cobbles with paler slabs before the gate. No kerbs, no lawns, no trees.
- **Lamps**: none on posts in the streets. The small black lanterns on the terrace wall belong to the model.
- **Houses**: ways 1416585403 to 1416585406, 1069051475 and 1411050897 stand right. A house on the right is missing in OpenStreetMap: two storeys of limestone, about 10 high. Its near corner
  is at about x 10.7, y -17 (from two of the cameras); from there it runs to the right and along the lane to the back. The lane between it and the terrace wall is about 4 wide.

## Proof

On a Linux laptop, 25 December 2026:

- `check.py` ends with 0: no open edge, no hole, no two faces in one plane, outlines and hull in place, all measured spots where the photographs show them.
- Two builds gave the same file, byte for byte: `JumaMosque.glb` sha256 `b0b66f958f7bb1ab…`, `JumaMosqueHit.glb` `3249a9b3d010b40b…`.
- With a planted mistake (the front 9 cm to the right, one stone face in 400 gone) `check.py` ends with an error: 252 open edges, 80 holes, 2 faces in the way under the gate.
