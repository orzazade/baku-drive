# Tofiq Bahramov Republican Stadium

The city's old stadium of 1951: a bowl in the shape of a C, a gate house with ten columns, a long stone wall, two square towers, the steel roof of 2011/12. It is built as it stood in
**2018** outside (the newest good photographs) and **2026** inside (photographs of matches; only the ground within the bends of the track has changed: it is green now). Boards,
banners, tents, fences and cars are left out.

| | |
| --- | --- |
| Files | `BahramovStadium.glb` (59.2 MB), `BahramovStadiumHit.glb` (what cars bump into, 2,968 triangles) |
| Triangles, materials, pictures | 1,140,569, 10, 13 |
| Build | about 60 s and 1.6 GB of memory with 5 threads |
| Size | roof 259 m across and 197 m from front to back; with the street gate y -160 to 106; masts up to 30 m |
| Zero | the square before the gate house. **The pitch lies 10.3 m lower**, the yard behind the main stand 7.2 m lower |
| Place and turn | as in `first-outlines.json` (835.8, 3062.7, turn 162.3) |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=BahramovStadium.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- BahramovStadium.glb hit=BahramovStadiumHit.glb
blender -b --factory-startup -P view.py -- BahramovStadium.glb <folder> door p_house p_side p_stands sky=<some .hdr> samples=40 scale=.5
```

`shape.py` holds the measured lines and heights, `roof.py` steel and cloth, `bowl.py` seats, track, glass boxes, `wall.py` the outer wall with its gallery, `hall.py` the gate house, `stand.py`
the main stand, `towers.py` the towers, `gate.py` the gate on the street, `hull.py` the hull, `textures.py` the pictures. `axes.py` keeps pipes and lofts in place while stones are laid on a wall.

## What was wrong with the first model

- **It was flat.** Bowl, pitch and yard stood on one level. The bowl is dug into the slope: the pitch is 10.3 m below the square, the road along the wall falls from 0 to -7.1 m at the towers.
- **The outline** is the same within 1 m at the wall. New in front: the gate on the street at y = -159, 50 m before the gate house.
- **The front faces north**, as in the first model. OpenStreetMap draws the pitch 1.5 degrees askew and the gate house 1.5 m off the middle; three photographs from inside show pitch, stand, bowl and
  gate house on one axis, so the model has one axis, x = 0.

## Shape

Six photographs were solved together with the map (`SOURCES.md`). Metres, y to the back:

| | |
| --- | --- |
| Gate house | 48.5 wide, y -108.6 to -83.9, cornice 13.65 high, wheel with the star up to 16.8; ten columns 3.24 apart |
| Wall | oval 250 by 190; 10.2 high with a gallery as far as 109 m along the wall from the middle, then about 3.6 above the road |
| Bowl | 28 blocks of 20 m, 30 rows in the north, 13 by the towers; 19,408 seats; main stand 1,760 |
| Roof | outer edge 18.3 high in the north, 5.9 by the towers; inner edge 23 to 13; a slim post every 10 m |
| Towers | middle at x 59.3 and -59.3, y 94.6; cornice 15.1, mast 29.6 |
| Main stand | x -47.7 to 47.7, y 78.8 to 97.3; screen 14.8 by 7.2 |

## Decided here

- **The street gate** with its vases belongs to the model, because nobody else would build it. Its leaves are shut. Whoever wants to drive in can take the right or left end of its wall.
- **Open for cars**: both ways beside the main stand, down to the track (slope 1 to 6); the gates in the wall and the porch of the gate house. Steps and rows of seats are slopes in the hull.
- **Night**: `HeroLamp` holds the floodlights under the edge of the roof and nothing else.
- Screens are dark, clock at ten past ten less a bit, no text but the name over the gate.

## Differs from the photographs

- The roof cloth lets light through in reality; from below it looks brighter and warmer than here. The model has no see-through material.
- Behind the main stand no photograph shows the lower half of the wall; doors, windows and stairs there are a plain guess. So are the rooms behind the gallery and the inner wall of the gallery's far end.
- Places of the four gates in the low wall: one was measured (l = 210), three are set by the steps between the numbers on the signs.
- Seats have one shape; in reality they carry arms in the middle blocks. Heights of the wall are good to about 5 per cent, everything else to about 0.3 m.
- No signs with the numbers of the gates, only blank plates.
- It has not been seen in Unreal.

## What the map needs around it, within 60 m

Metres of the model: x to the right of the front (which is west), y to the back (south).

- **The ground has a hole.** Inside the wall the model brings its own floor; the land must be cut out within the oval (half axes 124 and 94, middle (0, 10.5)) and between the towers up to y = 97.
- **Heights** along the outer wall, by metres from the middle of the front: 0 up to 118, -0.8 at 172, -2.7 at 206, -4.9 at 246, -7.1 at 280 (the towers). Behind the main stand level at -7.2, y 97 to 130.
  `shape.ground()` gives this land as triangles. Everything goes at least 3 m deeper than that.
- **The square** between street gate and gate house: asphalt, x -45 to 45, y -158 to -110, level at 0, parked cars left and right. Two tall lamps with several heads at about (-30, -130) and (30, -130).
- **Ring road**: asphalt 7 m wide, 5 to 12 m outside the wall, all the way round to the yard. Between wall and road a lawn 4.6 m wide with a kerb; the slim posts of the roof stand in it, 3.2 m from the wall.
- **Trees**: pines along the outer side of the ring road in the east and west, cypresses beside the towers; two tall pines behind the gate house at about (-4, -84) and (3, -84) are left out here.
- **South**: a second pitch with a fence at x -60 to 40, y 115 to 200, two white half-round halls by its west side.
- **Must not be there**: the first model's flat floor, trees or lamps within 5 m of the wall, houses of the map inside the oval. A small house at x 65 to 87, y -116 to -100 is right.
- **Replaces** in OpenStreetMap: ways 95164014 (stadium), 216051271 (pitch), 307032313 (track wall).

## Proof

On a Linux laptop, 25 December 2026:

- `check.py` ends with 0: no open edge among 183,000, no hole in 205,000 looks, no spot of 120,000 on two faces in one plane, outlines and hull in place.
- Two builds, one after the other, gave the same file, byte for byte: `BahramovStadium.glb` sha256 `5b137be8bbb6032b…`, `BahramovStadiumHit.glb` `81f217a17c839874…`.
- With a planted mistake (the stones of the gate house 9 cm to the right, one stone face in 400 gone) `check.py` ends with an error: 646 open edges, 34 holes, 5 doubled spots.
