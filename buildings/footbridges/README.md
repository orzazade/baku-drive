# Footbridges

White boxes with a corridor over the wide roads, as pieces the map strings together. One file, one mesh per piece, each at the origin.

    nice blender -b --factory-startup --python-exit-code 1 -P footbridges/build.py -- out=<dir>/Footbridges.glb
    nice blender -b --factory-startup --python-exit-code 1 -P footbridges/check.py -- <dir>/Footbridges.glb
    nice blender -b --factory-startup -P footbridges/string.py -- glb=<dir>/Footbridges.glb out=<dir> kind=Dome views=car,pavement,corridor

## How the pieces lie

x along the bridge, y across, z up, z = 0 is the floor people walk on. `lay` in string.py is the rule in code: middle at 0, decks from x = 4, the head after the last deck, the other half turned by 180 degrees.

- Stairs of `HeadLeft` begin at (2, +2) and run in direction +y (turn the flight by 90 degrees); `HeadRight` at (2, -2), turned by -90; `HeadOn` at (4, 0), not turned.
- `HeadLeft` and `HeadRight` are shorter than 4 m, because the stairs are as wide as the bridge, round x = 2: 3.87 m for `Dome`, 3.81 for `Flat`, 3.4 for `Open`.
- `Flight` ends 3 m on and 1.5 m down, `Rest` 1.5 m on. `Foot` stands level, its floor is 2.3 m long, and two steps of 16 cm lie before it for a pavement that is lower; they vanish in one that is not.
- The stone foot of the pillars begins 5.9 m under the floor, half a metre over a road that lies 6.4 m under it. Everything that stands goes on to z = -14.
- Every cut has the same open corners. Decks may be drawn 20 percent longer or shorter.
- A banner hangs with its back at y = 0. Put it 6 cm before the side of the beam, y = -1.86, at z = .12 for `Dome` and `Flat`; `Open` has no beam high enough.
- `hit` in pieces.json is a list of boxes (middle and size). Pillars, heads and foot stop a car; deck, flight and rest are given for lorries and for what falls on them.

## The three kinds

| | width | floor to underside | clear height with the floor at 6.4 |
|---|---|---|---|
| Dome | 3.6, rotunda 5.7 | .70 | 5.7 |
| Flat | 3.6 | .55 | 5.85 |
| Open | 2.8 | .62 | 5.8 (cross heads 5.35) |

`Flat` has solid tinted panes, so its corridor is dark inside; it is made to be seen from the road and the pavement. `Open` stands on no photo of a real one (SOURCES.md).

## Paint

| name | is | texture beside the photo |
|---|---|---|
| White, Panel | bluish white and cream sheets, in pairs | in the sun 235 241 225 and 236 238 215 on the photo; base colour .67 .69 .71 and .67 .67 .58 (linear) |
| Steel | frames, posts, ribs, and the dark backing in the joints (by corner colour) | |
| Roof | milky sheets, solid | see below |
| Floor | granite of floors, steps and plinths | |
| Pane | tinted panes of `Flat`, half metal so that they mirror the sky as on the photo; lighter below, where one would see through to the far windows | |
| Print | the three banners, drawn by prints.py | |

**Roof lets light through in life.** From the road one looks up at its underside, and on the photos that is brighter than the white beam in the shade (150 173 171 against 109 139 158). A plain material makes it dark.
Give `Roof` a shading model that carries light through (two-sided foliage, colour .36 .355 .31). `string.py ... milky=1` shows it that way; without it one sees what a plain material gives.

Corner colours hold the shade in the corners and the tint of each sheet: multiply them with the picture.

## check.py

Compares the open corners of all 45 cuts with the deck's, looks for open edges, faces in one plane (with the neighbours laid on) and faces that look inwards, and compares pieces.json with the file. `spoil=hole`, `shift`, `many`, `twin` or `turn` breaks a deck on purpose; each ends with 1.

## Weak

- No glass in `Dome`: the game cannot show it, so the pale mirror on the panes is missing.
- The stairs are flatter than the real ones (27 degrees, about 35 to 40 on the photos), as the brief sets them.
- All bridges of a kind have the same sheets in the same order.
