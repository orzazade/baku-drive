# Main station hall with its office tower (1977, new metal front of 2017)

**Which building is this?** `StationHall` in `../first-outlines.json` stands where the main hall of Baku's railway station stands: a long, low hall on columns with a
slim office tower on it, opened in 1977 and dressed again in white metal for the reopening of February 2017. OpenStreetMap relation 3983639 (outline 188605207), tower
249192721. The station of 1884 touches its back corner, see `../railway-station/`. The hall is modelled as it looks since 2017.

`hall.py` holds the house, `build.py` writes it, `check.py` proves it, `view.py` holds the eyes for the test pictures. Folded plates, glass walls and the sign come from
`../kit/folded.py`.

| | |
| --- | --- |
| Hall and tower | 180,164 triangles, 6 materials, pictures up to 2048 px, 13.7 MB |
| Hull for cars (`StationHallHit.glb`) | 912 triangles. The rows of columns at the front and the right end stand open |
| Build on a Linux laptop | 10 to 13 s, 0.5 GB of memory; two builds gave the same file |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/sh/StationHall.glb
nice blender -b -t 4 --factory-startup --python-exit-code 1 -P check.py -- /tmp/sh/StationHall.glb hit=/tmp/sh/StationHallHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/sh/StationHall.glb /tmp/pictures street door corner back above sky=<some .hdr>
```

For a trial add `quick` (no shade in the corners) or names of parts (`front`, `back`, `left`, `roof`, `signs`, `tower`).

## What changed in round 2

Place, turn, zero and heights are as before.

- **Glass.** The windows of the tower were pale blue; now dark and even, as on every photograph (`../kit/darkpanes.py`). Shops on the ground floor are lit, with goods on shelves. Behind the long upper front lies a dim lit hall with white columns.
- **Stone behind the columns.** It was grey, now warm sand (.69 .515 .315 in the file, red to blue 2.2, was 1.9), with half the stains.
- **Names of shops** on the lower band, all invented: XƏZƏR MODA (blue), ÇİNAR KAFE (red), KİTAB EVİ, GÜNEŞ OPTİKA. Places and colours follow the photograph of November 2024.
- **The ground.** The square was laid anew in autumn 2024; `ground.py` writes `ground.json`: pavement of grey, brown and dark slabs, three beds, 22 trees.

What still differs: the inner side of the upper front is painted, so the columns behind it do not move when you drive past. The low white edges of the new beds and the benches are not built. The beds are good to about 3 m.
The bed at the right end is LIKELY only: no photograph shows that side after 2024.

## Place and size

Place and turn are those of the first outline (`at` 599.4, 1130.2, -13.8, `turn` 67.1): x to the right of the 134 m front that looks west to the metro
square, y to the back, z up from the square. The right end looks to the big station square, the back to the platforms.

| | First outline | Here | Why |
| --- | --- | --- | --- |
| Roof edge, left to right | ±67.14 | ±67.14 | fits |
| Front | -28.24 | -25.2 roof, -26.3 steps | the outline on the map and the photograph of 2024 put the roof edge at -25.2 |
| Back | 24.88 | 24.5 | same photograph, 0.4 m |
| Tower, height | 34.8 m | 55.0 m | twelve rows of windows and a blind head, counted and measured on the photographs of 2017 and 2024 |
| Tower, place | too near the front | x 32.3 to 61.5, y -19.8 to -2.7 | solved from the photograph of 2024 with the eye that fits the station of 1884 |

Heights read from photographs: lower white band 3.8 to 6.45 m, upper band 13.2 to 16.0 m, raised hall roof 18.3 m, floor on the platform side 5.9 m.

## The ground is not flat here

The square before the front and the right end lies at 0. **The platform side lies about 5.9 m higher**: from the left end to x = 31 the back opens on the
platform terrace at that height. The model has a stone wall there from the terrace down to -3 m. The game should raise its ground to 5.9 there; without it one sees
that wall, clean and closed, but a car then stands below the doors.

A car fits between the columns at the front and the right end (4.7 m clear), so they stand open in the hull. Four low steps, 0.60 m in all, lead up to them.

## Colours, measured

Linear light, 0 to 1, photograph of 2024 (a telephone, it lifts bright and deepens dark) beside the model with the same eye:

| | Photograph 2024 | Model |
| --- | --- | --- |
| Tower, folded end | .47 .48 .48 | .34 .35 .40 |
| Tower, long side with windows | .16 .17 .18 | .14 .15 .18 |
| White band towards the platforms, in shade | .14 .17 .22 | .13 .14 .17 |
| Blue-grey plates | .25 .29 .34 | .15 .17 .23 |

In the file: white metal .590 .582 .565, blue-grey plates .460 .485 .515, sawn stone .690 .515 .315, grey columns .255 .250 .240 (those on the terrace are paler, .446 .430 .398).
The sun stands elsewhere at the right end, so that side was not compared by numbers. The stone and the columns were set after the photographs of 2017, taken under clouds.

## Around it, up to 60 m

From photographs of 2017, 2024 and 2025.

(As it was in 2017; since autumn 2024 `ground.json` counts.)

- **Before the front**: a pavement of small grey slabs with darker cross lines, about 12 m deep, with narrow beds in low kerbs. In the beds round clipped
  conifers on bare stems, 3 to 5 m high, one every 6 to 8 m, and small shrubs. Iron benches with curled arms stand between them. Then pale concrete paving toward the metro.
- **At the right end**: a kerb, then the asphalt of the station square with white lines and a yellow bus line; purple and red city buses.
- **On the terrace behind**: large pale slabs (near white, slightly warm), glass roofs over the stairs to the passage below with grey metal sides, one tall lamp with six arms,
  a six-sided stone tub with flowers, small clipped shrubs in white pots beside each column, a low metal rail. Then the platforms.
- **Neighbours**: the station of 1884 touches at the right back corner; its end wall stands from x = 32 outward. At the left end other station houses follow.
- **Must not be there**: no lawn, no big trees before the columns, no cars on the terrace.

## Left out or guessed

- Real brands. The name of the station stands on the roof, three times, as on the photographs.
- The left end and the roof are seen only from far away: LIKELY, plain plates and a few windows.
- Behind the long glass front of the upper floor one can see the inner columns in reality. Here panes are closed and painted, as the rules of the game want.
- The tower's roof house and masts are seen only from below and from 700 m: sizes to about 1 m.
