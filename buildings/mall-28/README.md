# 28 Mall

The shopping centre beside the railway station at 28 May (opened in 2012). Shape and stone are those of **June 2025**, on the newest photographs
of the side of the square; the bays are lit and full as on the photograph of October 2017. The roof is that of the only photograph from above, taken from the bank tower next door in the first years after the opening.

| | |
| --- | --- |
| Files | `MallTwentyEight.glb` (6.9 MB), `MallTwentyEightHit.glb` (what cars bump into, 412 triangles) |
| Triangles, materials, pictures | 53,429, 10, 19 |
| Build | about 8 s with 5 threads |
| Size | 113.5 m from the square to the yard, 99.3 m wide; slate storey 19.7 m, roof hall 30.3 m, domes 29.5 m, masts 34.9 m |
| Zero | the pavement round the house |
| Replaces | OpenStreetMap way 188605211 |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=MallTwentyEight.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P check.py -- MallTwentyEight.glb hit=MallTwentyEightHit.glb
blender -b --factory-startup -P view.py -- MallTwentyEight.glb <folder> square cat roof street south north west above samples=40
```

`shape.py` holds the sizes, `walls.py` the stone walls, the slate storey and the open terrace, `towers.py` the four corner towers, `roof.py` the roof
and its machines, `hull.py` what cars bump into, `textures.py` makes the pictures, `lit.py` the lit ones among them, `ground.py` the ground for the map (`ground.json`). `Side`, `wall`, `block` and their like come from `kit/flat.py`, which
is new. Sources and licences: `SOURCES.md`.

## Round 2, 26 Dec 2026

- **Every bay is lit.** In 2017 all of them were shop windows: one picture behind four panes below, a pair of panes above, white lamps along their heads. That is built, on the square and on both
  streets. Two bays of the square hold big screens that are on, as one did in June 2025 (the other seven were dark that day). 12 windows, 4 pairs, 3 screens, all drawn in `lit.py`.
  Every name is invented.
- **The big "28"**, 2.3 m high, stands on the white lit boards of all six faces with a door, with a line of light down both edges of the field. The number is the name of the house, drawn anew.
- **The terrace**: behind its glass a lit cafe, a rail of glass along the edge. The doors below show a lit hall.
- `Lit` is one material with one picture (`Hero_lit_color`). Its picture is also its own light (glTF emissive, strength .40), so it is bright in the shade of the bays by day. At night the game may
  raise that to 1 or more. It has not been seen in the game yet.
- Material `Metal2` went into `Frame`, so there are still 10.
- The stone stays: in the shade of the front the photograph has 108, 107, 116 (red, green, blue), the render from the same spot 95, 92, 99; texture tone .600, .478, .375 linear. In sun the render has
  174, 165, 164; no free photograph shows the front in sun.

## Where the first model was wrong

Place (`at` 351.1, 1002.8) and turn (-19) are right and stay. The rest differs:

| | first model | now |
| --- | --- | --- |
| Main front | none marked | **+x, towards the station square** (compass 71). -y is the south street |
| Corner towers | none | four, 14 m wide, 1.6 to 1.9 m in front of the walls |
| Passage through the ground floor at x 14 to 16 | open, with columns | closed. The photographs show none; the map has only the tunnel to the parking below |
| Outer lines | x -56.1 to 55.4, y -52.2 to 48.4 | walls x -56.8 to 56.7, y -49.6 to 49.6 |
| Highest point | 26.6 m | 34.9 m (masts), 30.3 m (hall on the roof) |

So `first-outlines.json` does not fit within 5 cm. `check.py` holds the corners of the map outline instead, and the new outer lines in `lines.json`.

## The four sides

- **+x, the square**: eight bays 7.93 m apart, lit shop windows and two big screens in them, a slate storey with paired windows, in the middle the open terrace with
  four pairs of leaning struts under a deep metal roof.
- **-y, the south street**, and **+y, Fuzuli street**: the same bays with windows. On the north side every second bay has louvres down to the pavement, as a
  photograph of 2016 shows close by.
- **-x, the yard of the bank**: no photograph. Plain stone with pilasters, blind slate fields, two gates for deliveries.

## Sizes and how they were found

The cameras of three photographs of the front were solved together with the shape (mean miss 1.6 to 3 pixels of 1920), then the one from above
(3.5 pixels). The scale comes from the map outline; heights are good to about 0.4 m.

| | |
| --- | --- |
| Bays | 7.93 m, openings 4.32 m wide, heads at 11.8 m |
| Stone course over the pilasters | 14.6 m |
| Terrace | open 29 m wide, parapet 14 m, roof edge 20.75 to 22.1 m |
| Towers | cornice 22.6 m, eaves of the lantern 26.7 m, dome 29.5 m |
| Vault | 62 m wide, 64 m long, eaves 21 m, crown 24.3 m, glass in the middle 30 m |

## Decided here

- The dark screens of 2025 are not built: dark bays look dead from a car. Shop windows of 2017 stand in their place.
- The pictures are flat and plain, like posters; no person or brand on them is real.
- The hall on the roof is seen from the front only. Its depth is estimated: up to 3 m behind the west wall.
- The glass over the middle of the vault is built as greyish panes, not as a mirror: that is how it looks from above under a grey sky.
- The canopies over the doors are at 3.1 m, read off the night photograph of the south-east tower, and the same at all six doors.
- The ramps to the parking under the house are left out.

## What lies within 60 m

Metres in the axes of the model. Nothing of this is in the .glb; pavement, streets, the square, its beds and the trees are in `ground.json` (`python3 ground.py` makes it).

- **Free room**: towers reach x 56.7 and y +-49.6, cornices 0.7 m more, canopies 2.7 m more at 2.9 m height. Keep trees and lamps 4 m off the walls.
- **Ground**: flat at 0.0 round the house. The model has no pavement; the walls go 3.2 m below zero.
- **Pavement**: grey stone slabs, about 8 m wide on the square and in the south, 6 m on Fuzuli street.
- **Streets**: Azadliq avenue in front of the towers on the square, middle at x 74. Fuzuli street in the north, middle at y 60. The street in the south
  between y -58 and -66. All asphalt, about 0.14 m below the pavement.
- **The square** (x from 82 on): pale grey stone paving since its renewal; low white walls round beds with shrubs and red and yellow grasses, clipped
  trees about 5 m high in rows, benches. The monument of the playwright stands at (114.5, -4.8), about 13 m high.
- **Low wall of the bank yard** in the west: (-87, 28), (-66, 27), (-67, 14), (-77, -34), (-83, -56).
- **Trees**: small ones along the south street at y -70; none within 6 m of the house.
- **Must not be there**: the grey block of way 188605211, cars parked on the pavement in front of the doors.
