# The yacht harbour of Bayil

Three pieces beside the State Flag Square: two halls of the same kind (a workshop of the navy from the 1960s; since 2015 one is an art centre, the other a museum of painting) and the house with restaurants between them. The model shows them as in the
newest photograph, **December 2019**; the land side is as in the only photograph of it, **June 2015**. Made from code: `shape.py` holds the numbers, `hall.py` builds a hall, `house.py` the house, `textures.py` the pictures, `view.py` the eyes for the
test pictures, `check.py` the proof, `lines.json` the outer lines it holds. Shared code is in `../kit` (new there: `lites.py`). Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB |
| --- | --- | --- | --- |
| `HarbourHallWest.glb` | 76,022 | 7 | 7.0 |
| `HarbourHallWestHit.glb` | 288 | 1 | 0.03 |
| `HarbourHallEast.glb` | 77,869 | 7 | 7.2 |
| `HarbourHallEastHit.glb` | 324 | 1 | 0.03 |
| `HarbourHouse.glb` | 30,976 | 8 | 4.2 |
| `HarbourHouseHit.glb` | 136 | 1 | 0.01 |

```
nice blender -b --factory-startup -P textures.py
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/baku/HarbourHallWest.glb        (the name of the file says which piece: HarbourHallWest, HarbourHallEast, HarbourHouse)
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/baku/HarbourHallWest.glb hit=/tmp/baku/HarbourHallWestHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/baku/HarbourHallWest.glb /tmp/pictures p19 street close corner above sky=<some .hdr>
```

## The right houses?

- **OpenStreetMap**: way 358729463 carries the name of the Museum of Painting (Rəngkarlıq Muzeyi); the art centre has its own point; way 358729466 holds two restaurants.
- **Photographs**: the museum's sign on the door of the east hall (2024); the art centre's name over the door of the west hall (2019), with the dark side of the house to its right and the hill of Bayil behind; one picture from the coast road (2015) shows
  the east hall, the house and the west hall in one row. Both cameras could be solved with the outlines of the map, to 1 to 4 points of 3,840.

## Place

| | First guess | Now | Why |
| --- | --- | --- | --- |
| HarbourHallWest | -424.3, -3404.3, -24.2, turn -22 | -424.3, -3404.3, **-24.4**, turn **-21.8** | outline of the map; way 358729465 |
| HarbourHallEast | -364.4, -3380.1, -24.6, turn -22 | -364.4, -3380.1, **-24.4**, turn **-21.8** | way 358729463 |
| HarbourHouse | -399.3, -3383.2, -24.4, turn -22 | **-395.5, -3381.7**, -24.4, turn **-21.8**; lat 40.3395457, lon 49.8378433 | way 358729466 is drawn 4 m too far west |

- The front looks to the sea (compass 158), as the first guess has it. Both ends of a hall are nearly alike.
- **One height for all three.** In the picture of 2015 the cornices of the two halls differ by 0.15 m, so they stand level. -24.4 is the middle of the three first guesses; if the land there is higher or lower, move all three together.
- **The house stands further east and is longer than on the map.** Two photographs from opposite sides put its walls 15.4 m from the west hall and 9.3 m from the east hall. Then the two service roads on the map (x -48 and x -15.5 of the east hall) run through the
  middle of the gaps; with the outline of the map they do not. A block of 16 by 9 m in bronze sheets behind the house is missing on the map.

## How the sizes were found

The cameras of 2019 (from the sea front) and 2015 (from the coast road) were solved together: 26 points, seven numbers for each camera and the heights as unknowns, the outline of the map (21.52 by 48.33 m) as the measure. The points fit to 1 to 4 pixels.

| Hall | m | House | m |
| --- | --- | --- | --- |
| Plinth, threshold at the sea | 0.42, 0.33 | Main body | 18.8 by 32.6 |
| Windows | 1.08 to 3.57, 4.57 to 5.55, 7.75 to 11.30 | Eave | 10.5 to 11.0 |
| Frieze, cornice | 13.66 to 14.88, 15.19 | Raised roof | 14.35 at the edge, 15.4 at the top |
| Steps of the gable | 16.8, 18.3, 19.8 | Bronze block | 7.65; white band to 9.85 |
| Bays | six at the ends (3.47 m), eight along the sides (6.0 m) | Glass porch | top 10.2 |

## Colour

Averages in linear light. The photograph of 2019 has low yellow sun, that of 2015 shows both walls in the shade; only the relation between two surfaces in one picture counts.

| | Photograph 2019 | Photograph 2015 | Model |
| --- | --- | --- | --- |
| Pale panels : grey roughcast, brightness | 1.8 | 2.8 | 1.7 |
| Roughcast against panels: red/green, blue/green | 1.06, 0.97 | 1.10, 0.88 | 1.02, 0.96 |
| Blinds behind the glass : pale panels, green | 0.44 | 0.15 to 0.5 | 0.17 |

The newer picture decides. The glass was kept darker than in 2019, where the low sun shone straight on it.

## What the map needs, within 60 m

Metres of the **east hall** (x to the right of its sea front, y to the land). The west hall stands at (-64.6, 0), the house at (-29.5, 10.1).

- **Replaces** OpenStreetMap ways 358729465, 358729463 and 358729466.
- **Free room**: 1.3 m round each hall for steps and lamps; at the east side of the east hall 2.6 m between y -11 and 3 for the fire stair. Round the house 1 m; at its east side 3.3 m for the porch.
- **Car park west of the house** (x -54 to -41.5): grey setts, cars standing across, a row of round dark planters 1.2 m wide with clipped yellowish shrubs across the way in at about y -26 (2019).
- **Lane east of the house** (x -20 to -11): grey setts, from the coast road to the sea side (way 370709419, middle at x -15.5).
- **Sea side** (y below -24): a wide square of grey-brown slabs laid in rows, about 0.3 by 0.6 m, level. Lamp posts 9 m high with one or two leaning arms and flat round heads, at about (-60, -40) and (-73, -38) and on along the way; wooden litter bins with steel hoops against the wall.
  West of the west hall, at about x -80, a low restaurant of dark timber and glass and behind it a row of old pines.
- **Land side** (y 25 to 45): lawn (way 370709425), a paved walk of pale slabs about 3 m wide with a grey kerb along the road, young planes with three props each every 5 m along the east side at x 17 to 20, small olive trees and slim cypresses in a bed before the
  bronze block, two low posts of grey rubble with white caps at the way in at about (-8, 37). Lamps with one cone-shaped head, dark grey, 6 m high.
- East of the east hall: a paved strip of 5 m, then lawn (way 358729469) with the planes.
- **Must not be there**: the banners between the windows, the posters, the frames for posters before the doors.

Ground at the walls, above zero (the slabs before the west hall's sea front):

| Place (x, y of the east hall) | Height | How known |
| --- | --- | --- |
| (-75, -25), sea front, west corner of the west hall | -0.05 | measured, 2019 |
| (-54, -25), sea front, east corner of the west hall | 0.05 | measured, 2019 |
| (-11, -25) and (11, -25), sea front of the east hall | 0 | guess: the square looks level |
| (11, 4), long side of the east hall | 0.5 | measured to 0.3, 2015 |
| (11, 24), land corner of the east hall | 0.6 | measured to 0.3, 2015 |
| (-5, 24), door at the land end | 0.8 | measured to 0.3, 2015 |
| (-25, 35), corner of the bronze block | 0.9 to 1.5 | measured to 0.5, 2015 (a bed hides the foot) |
| (-39, 26), west side of the house, land end | 0.6 | guess |
| (-29, -6), sea front of the house | 0.1 | guess |

So the ground climbs about 0.6 to 0.9 m from the sea to the road. All walls go down to -3.

## Left out, changed, guessed

- All names, banners, posters and the sign on the corner of the bronze block.
- Both halls are the same model, with other blinds and stains; only the east one has the fire stair of 2015. No photograph shows the sides of the halls that face the house from close by, nor the west side of the west hall: they are like the side that is seen.
- The door in the land end of the west hall is hidden in the photograph and is like that of the east hall.
- **The sea front of the house and the southern 27 m of its east side are in no photograph found.** Piers, windows and boards simply go on there; tall glass between the piers on the ground floor is a guess, and so is the length of the glass porch (8 m).
- The hoods and ducts on the bronze block follow the picture of 2015 in kind and size, not one by one.

## What still differs from the photographs

- The panels show brown streaks under the sills in 2019; the model has fewer.
- Rooms behind the glass are painted: no café can be made out.
- The ramps beside the doors are missing.

## Proof

Last runs of 25 December 2026, all three pieces end with 0. `HarbourHallWest.glb` built twice, both times sha256 `323baee2e2ca…`; `HarbourHallEast.glb` built twice, both times sha256 `7809ef8798c6…`; `HarbourHouse.glb` built twice, both times sha256 `f72bb385079a…`.

The east hall:

```
ok   77,869 triangles (at most 1,500,000)
ok   7 materials (at most 10)
ok   8 pictures, the largest side 1536 (at most 2048)
ok   7.2 MB (at most 60)
ok   needs no extension
ok   0 triangles with two corners in one spot (Unreal hangs on them)
ok   footprint, all heights: moved 0.0 cm (at most 5)
ok   footprint, walls, 9 to 11.5 m: moved 0.0 cm (at most 5)
ok   footprint, main cornice, 15.1 to 15.2 m: moved 0.0 cm (at most 5)
ok   footprint, gables, above 18.5 m: moved 0.0 cm (at most 5)
ok   0 open edges, 0.0 m, of 9,753 looked at
ok   0 of 141,895 looks at the house end on the back of a stone
ok   0 of 120,000 spots lie on two faces in one plane
ok   goes down to -3.00 m
ok   walls 21.52 by 48.33 m, the street map has 21.52 by 48.33
ok   main cornice to 15.18 m, 15.18 in the photographs (within 0.12)
ok   first step to 16.79 m, 16.79 in the photographs (within 0.12)
ok   second step to 18.30 m, 18.31 in the photographs (within 0.12)
ok   top step to 19.76 m, 19.78 in the photographs (within 0.12)
ok   6 bays in the sea front, 6 in the photograph
ok   8 bays in the long side, 8 in the photograph
ok   fire stair: there
ok   hull: 324 triangles (at most 3,000), 28 KB
ok   hull: 0 open edges
ok   hull: outer lines 2.0 cm from those of the house (at most 80)
ok   hull: the thinnest part is 0.60 m (at least 0.50)
ALL GOOD in 7 s
```

A mistake made on purpose, the east hall with its fire stair handed in as the west hall (ends with 1):

```
FAIL footprint, all heights: moved 188.0 cm (at most 5)
FAIL fire stair: there
FAIL hull: outer lines 186.0 cm from those of the house (at most 80)
FAILED: 3 checks in 7 s
```
