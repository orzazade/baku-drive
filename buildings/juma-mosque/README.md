# Juma Mosque, Old City

The Friday mosque of 1899 on Asaf Zeynalli street: a square hall of pale limestone under a dome of sixteen faces, a deep carved portal, a carved gate on the street, and the round minaret of
1437 beside it. Built as it stood in **2016 to 2019**; the back as in **February 2024**.

| | |
| --- | --- |
| Files | `JumaMosque.glb` (15.1 MB), `JumaMosqueHit.glb` (what cars bump into, 1,628 triangles) |
| Triangles, materials, pictures | 183,244, 8, 17 |
| Build | about 13 s and 0.5 GB of memory with 5 threads |
| Size | x -14.0 to 19.9, y -24.1 to 16.1 (hall, terrace, gate and minaret); minaret 21.8 m high |
| Zero | the terrace lies at 1.2. **The street before the gate lies at about -0.8**, the gate stands 0.7 under zero |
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
| Gate | 4.14 wide, 5.3 high, passage 2.60 wide, its tip 3.04 over its floor, at y -22.5; heights from its own foot at -0.7 |

## Round 2 (26 December 2026)

- **The gate stands on the street.** In the game the street lies 0.9 under zero, so the first gate hung on a blank block. Now it stands 0.7 lower: three steps between the stone seats and two wide
  ones under them lead up from the street (they go on under the paving, wherever it lies), eight steps behind the arch lead up to the terrace and the red carved door.
- **The arch is wider and lower**: 2.60 wide and 3.04 high over its floor, measured square on in "132" with the frame of the gate as ruler (it was 2.46 by 3.13).
- **The street wall came down with the gate** near it (coping 2.43 there, 2.90 at the back) and its foot follows the street in one line, no longer in saw teeth. Pale flat slabs, joints level with them.
- **Flat stones**: edges of the hall 6.5 mm wide, joints 12 mm deep, no bulge in the picture of the stone, the shade parts the stones. The deep narrow joints of the lower wall stay, the photographs show them.
- **Carving**: the bands of the gate have the woven knots of the photographs, the scrolls are thicker, their hollows less brown. Window frames and door dark red.

## Colour

Means in sRGB; in brackets red minus blue. The game shows the texture about 1.3 times lighter in the sun.

| | Photographs in the sun | Texture | Picture, light of the game |
| --- | --- | --- | --- |
| Hall | 162 145 105 (57), 169 151 116 (53), 194 183 160 (34) | 185 167 137 (47) | 200 183 155 (45) |
| Street wall | 213 200 163 (50), 199 186 156 (43) | 189 172 142 (47) | 208 190 162 (46) |
| Street wall in the shade | 137 116 93 (44) | | 117 108 97 (20) |
| Minaret | 132 113 75 (57), 149 133 110 (39) | 160 145 122 (39) | 156 142 123 (33), light from the side |

## Decided here

- **The writing over the door** is the Bismillah with the year ١٣١٨ (1318). The words on the gate can not be read in the photographs; the Bismillah stands there too, in Kufic letters.
- **The left side** has a plain field between two strips where the niche to Mecca lies behind the wall, no window: so it is in the photographs.
- **The back portal** has brown wood and glass behind a low terrace wall. The heights of the lanes behind the mosque are estimates.
- The small wooden pavilion that stands on the terrace since 2019 is built. So are the loudspeakers on the minaret. Cables, signs and flower pots are left out.
- No two stones are alike; soot and rain lie under the ledges as in the photographs.

## What the map must change around it (within 60 m)

- **Take out**: way 299418024, and the first model's minaret at the hall.
- **Ground** (metres over the zero of the model): the model is made for the land of the game: y -20: -0.9; -14: -0.6; -11: -0.3; -8: 0; x 6, y 0: 1.0; right of the mosque a little higher (`land` in
  `shape.py`). The model brings its own terrace, steps and terrace walls; no ground may stand higher than 1.2 inside this line: (-3.1, -19.6), (-6.4, -15.9), (-9.3, -12.4), (-12.3, -8.9), (-13.4, -3.2),
  (-13.6, 3.0), (-12.9, 9.2), (-10.6, 14.6), (0, 15.7), (9.6, 12.4), (11.6, 9.2), and before the hall (13.1, -7.5), (7.3, -15.2), (4, -19.6). Behind the gate (x -1.5 to 1.5, y -21.3 to -18.4) not
  higher than -0.2.
- **Paving**: grey cobbles from wall to wall (OpenStreetMap ways 154090801 and 165508016 say sett, the photographs show it), paler slabs in the lane on the right. No kerbs, no lawns, no trees. Kinds and lines of the paving are in `ground.json` (`ground.py` writes it; lines of the houses from OpenStreetMap, ODbL).
- **Lamps**: none on posts in the streets. The small black lanterns on the terrace wall belong to the model.
- **Houses**: ways 1416585403 to 1416585406, 1069051475 and 1411050897 stand right. A house on the right is missing in OpenStreetMap: two storeys of limestone, about 10 high. Its near corner
  is at about x 10.7, y -17 (from two of the cameras); from there it runs to the right and along the lane to the back. The lane between it and the terrace wall is about 4 wide.

## What still differs

- The real street before the gate lies 1.2 under the terrace, in the game about 2: there are two steps more before the gate and three more behind it than on the photographs.
- The words on the gate are not the real ones (unreadable), and their letters are plainer. The scrolls are our own drawing.
- The iron gate is a plain lattice; the real one has scrolls in it. The soot under the cornice is a little weaker than on the photographs.

## Proof

On a Linux laptop, 26 December 2026:

- `check.py` ends with 0 ("ALL GOOD in 12 s"): no open edge, no hole, no two faces in one plane, outlines and hull in place, all measured spots where the photographs show them.
- Two builds gave the same file, byte for byte: `JumaMosque.glb` sha256 `528874a03f10f3fc…`, `JumaMosqueHit.glb` `2cd8a98eba61bb37…`.
- Pictures `drive`, `lane`, `court`, `p_left` laid beside the photographs, colours measured on both (above).
- The planted mistake was tried in round 1 only (`check.py` found it); it was not tried again.
