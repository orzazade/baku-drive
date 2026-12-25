# Double Gates (Qoşa Qala qapıları) and the town wall

Laid stone by stone from code. `gates.py` is the building with the two gates, `wall.py` the wall, its teeth, its towers and the pieces it is cut
into, `textures.py` the pictures of the stone, `view.py` the eyes for the test pictures, `check.py` the numbers for the proof, `wall-line.json` where the
wall runs in the real city. The shared code is in `../kit` (new for this wall: `ashlar.py`, `ramparts.py`). Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | Size | Built in | Hull |
| --- | --- | --- | --- | --- | --- |
| `DoubleGates.glb` | 972,000 | 3 | 42.2 MB | 50 s | 424 triangles, a car drives through both gates |
| `CityWallA.glb` | 138,000 | 2 | 10.6 MB | 7 s | 24 |
| `CityWallB.glb` | 137,000 | 2 | 10.6 MB | 7 s | 24 |
| `CityWallC.glb` | 139,000 | 2 | 10.7 MB | 6 s | 24 |
| `CityWallTower.glb` | 177,000 | 2 | 12.4 MB | 9 s | 108 |

All in one go on a Linux laptop: 70 to 80 s. Two builds gave the same files.

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/gates/DoubleGates.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/gates/DoubleGates.glb hit=/tmp/gates/DoubleGatesHit.glb
nice blender -b --factory-startup --python-exit-code 1 -P view.py -- /tmp/gates/DoubleGates.glb /tmp/pictures street arch along inside above sky=<some .hdr>
```

The first command writes all ten files side by side. Names behind `out=` build only those (`CityWallA CityWallTower`), `gpu=OPTIX` takes the
corner shade from the graphics card for a trial. Run the second for each of the five; it stops with 1 if anything is wrong.

## How to lay the pieces

- `DoubleGates.glb`: x to the right seen from the outside, y to the back (into the town), z up, metres. Zero is the first model's zero.
- `CityWallA/B/C/Tower.glb`: 10 m along x, from -5 to 5. y = 0 is the outer face, the outside is towards -y, z = 0 is the ground.
  Turn a piece about the point (5, 0) or (-5, 0) of its neighbour: the outer faces meet there, up to 8 degrees either way. For a sharper bend put a tower there.
- The three pieces and the tower go in any order. Teeth, holes and courses run on over the joints. Do not mirror or stretch a piece.
- The right end carries a rounded tongue 20 cm long that goes into the next piece and fills the wedge of a bend. At a free end put a tower there or
  let it run into a house.
- The gates end in the same wall, outer face y = -0.70: at x = 18.40 the next piece stands at z = 0.50, at x = -20.60 at z = -3.35. The wall is lower there;
  the ground is at about -1.4, so 2 m of that piece are in the ground.
- Everything goes 3 m below its ground.

## The wall in the real city

`wall-line.json` has four lines with a point every 10 m, so a piece fits between two points. Each says which hand is outside, where the towers stand, and how
sure it is.

| Line | Points | How sure |
| --- | --- | --- |
| east of the gates | 6 | sure, within half a metre: outline on OpenStreetMap |
| west of the gates | 18 | sure, within half a metre: outline on OpenStreetMap, with five towers and a low passage with steps |
| north-west, outside Kiçik Qala street | 22 | likely, within 5 m: the street moved outwards, three photographs with a place |
| west and south, along the garden of the Philharmonic | 42 | likely, within 5 m: the street moved outwards, two gates marked on the map, about twenty photographs with a place; two of the towers are a guess (15 m) |

Broken by: the Double Gates; steps up to the street west of the second line; about 115 m by the metro where no wall stands (street, car park, glass roof). The wall
ends at the hotel in the south. On the sea side there is none.

## How the sizes were found

The cameras of five photographs were solved together with the main sizes (0.7 to 2.2 pixels off, scale checked with a man of 1.73 m). `view.py`
keeps them (`p003`, `p004`, `p007`, `p012`, `p019`), so a render can lie next to its photograph.

| | |
| --- | --- |
| Gates | middles at x = -5.35 and 4.85, 3.24 m wide, 4.28 m high to the point |
| Wall | outer face y = -0.70, 8.85 m to the foot of the teeth, 9.6 m to their tips; the walk behind them at 6.10 m |
| Towers | middles at x = -15.40 and 12.60, 5.36 m across, tips of the teeth at 12.75 m |
| Boxes over the gates | 4.34 m wide, stand out .55 m, seven slots each, with two lions and the head of a bull |
| Ground | falls from right to left: .5 m above zero right of the right tower, 1.4 m and more below it left of the left one |

### Where it leaves the first model, and why

`first-outlines.json` has a building 33 m long with the gates in its middle. The photographs show:

- The gates are not in the middle: from the left tower to its gate there is room for four teeth, from the right gate to its tower for two.
  The left tower stands about 2.4 m farther left than in the first model (-15.40, not -13.0), the right one .4 m (12.60, not 13.0).
- The model is longer (x from -20.8 to 18.9) because a few metres of wall on each side belong to it.
- The highest point is 12.75 m, not 11.2 m, and two thin flagpoles stand on the towers.

`check.py` holds the outer lines of every part to 5 cm of these sizes.

## Colour

Average of sunlit stone, linear light, green = 1:

| | red | blue |
| --- | --- | --- |
| Photographs, sunlit, as they are (three of the town side and the garden) | 1.19, 1.29, 1.32 | .80, .77, .84 |
| Photographs after setting white to white | 1.19 to 1.36, average 1.27 | .52 to .80, average .66 |
| Render, sunlit, sun nearly white | 1.26 | .72 |
| Photograph and render, vault in the shade | 1.30 and 1.33 | .66 and .70 |

The stone is a little less yellow than that of the Maiden Tower (.65). How bright the shade is depends on the sky in the game; it was not matched.

## What stands round it, from the photographs

- Outside the gates: a square of dark asphalt with parked cars and taxis, a zebra crossing, a slope up to the right. A red stop sign and a round 20 sign
  between the gates, a sign with red and green letters right of the right gate, a crowd barrier, black lamp posts with two or three arms and round glasses.
- Pale slab pavement and lawn along the wall, about 3 to 6 m wide; planes, pines and cypresses; benches; floodlights in the grass at the foot.
- Inside: grey stone setts laid in rows, black iron bollards (about 1 m), low black railings with chains at both gates, a lift gate in each, two guard boxes of
  pierced pale metal with dark glass on the pier between the gates, dark planters and flower pots, a blue arrow sign, a round bush on each side.
- Kiçik Qala street behind the wall: small grey setts, cars parked along the houses, no pavement on the side of the wall. The old lower wall is dark brown with white
  salt, the parapet above it paler and newer.
- By the metro gate: setts, red planters, the glass roof, an eight-sided kiosk of pierced stone.
- Garden of the Philharmonic: lawns, round clipped bushes, roses climbing on the trunks, palms and firs, dark stone edges and steps, white marble balustrades and a
  round colonnade, a fountain, green iron benches, black lamps with gold bands. Leaning buttresses at the foot of the wall. A clock on a post near the hotel.
- Must not be there: trees or lawn right in front of the gates, houses against the outer face, plaster or paint on the wall, a wall across the street by the metro.

## What still differs from the photographs

- Lions, bull and writing are likenesses. The writing cannot be read.
- The real arch of the right gate has a broken edge and iron clamps; here it is whole.
- No plants in the joints, no plaques of metal, no cables, no banner between the gates.
- Older photographs show more thick mortar smeared over the joints than is laid here.
- The wall pieces have no leaning buttress, and the very big towers (7 to 10 m across) of the garden side are not made: `CityWallTower` stands for all.
- A closer search than the one in `check.py` (600,000 spots instead of 120,000) still finds up to about four spots per file where two rough stones touch in one plane,
  each a few centimetres wide, in joints and holes. They were left.
- It has not been looked at in Unreal yet.
