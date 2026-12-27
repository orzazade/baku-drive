# The walk along the sea

What stands on the seaside boulevard of Baku (Dənizkənarı Milli Park), and its paving. One mesh for each piece, all at the origin, made by code.

    nice blender -b --factory-startup --python-exit-code 1 -P promenade/build.py -- out=<folder>/Promenade.glb
    nice blender -b --factory-startup --python-exit-code 1 -P promenade/check.py -- <folder>/Promenade.glb

The build takes about 25 seconds. It writes `Promenade.glb`, and beside itself `pieces.json` and `textures/`.

| Piece | What | Width x depth x height | Triangles |
|---|---|---|---|
| `LampQuay` | cast iron lamp with four bowls | 2.65 x 2.65 x 11.10 m | 22,266 |
| `BenchQuay` | long bench of steel bars on four half balls | 3.14 x 0.82 x 0.80 m | 9,656 |
| `BinQuay` | barrel of boards between four concrete ribs | 0.86 x 0.86 x 1.22 m | 3,690 |
| `PlanterQuay` | flower box in the same style | 1.21 x 0.75 x 0.74 m | 8,442 |
| `RailQuay` | sea wall with posts and steel tubes, repeats every 5 m | 5.00 x 0.71 x 1.30 m | 1,180 |

The last two are extras: both stand in nearly every photo.

## Use

- As in `street-life/`: metres, up = +Z, zero is the paving, the front looks to -Y, feet go 4 to 10 cm into the ground. Multiply the corner colour in. `StreetMetal`, `StreetStone`, `StreetWood`, `StreetSteel` and `StreetGoods` are the same materials with the same pictures as in `StreetLife.glb`.
- `LightBowl` is the glass of the lamp. In the file it shines warm white; the game sets its light to zero by day and the glass stays pale. `lights` in `pieces.json` has the middle of each bowl (x, y, z): 1.40 m from the post, 9.69 m up, at 45, 135, 225 and 315 degrees.
- The glass is a closed pale body, not see-through.
- `RailQuay` has its post at x = -1.25 and its steel upright at x = +1.25, so no joint falls on either. Do not stretch it much: the post stretches too. At an open end put it against something, it has no end caps.

## Paving

`textures/QuayPaving_color.jpg`, `_roughness.jpg`, `_normal.jpg`: 2048 px = **3.0 x 3.0 m**, exactly one repeat. The normal picture has green pointing up (+v), as glTF wants it; Unreal needs green turned over.

- Ten by ten square slabs of 30 cm. One row and one column in ten are darker: a band is one slab wide (30 cm), with nine pale slabs (2.7 m) between two bands.
- The bands cross at right angles. They look like slanting diamonds because the grid does not follow the walk.
- **Direction: 18 degrees east of north, and 108 degrees**, give or take 5. Lay the picture by the compass over the whole walk and do not turn it with the shore. Measured at three places: 18, 15 and 20 degrees, while the angle to the sea wall there was 40, 23 and 32 degrees.
- In the picture the dark column is the left tenth, the dark row the bottom tenth.
- Along the sea wall two plain courses run parallel to it: a pale one at the wall, then a dark one, 30 to 40 cm each. The grid starts behind them. They are not in the picture.
- The light of the bands is 0.74 of the field; the photos say 0.73 to 0.81.

## Where things stand

| What | Where | How sure |
|---|---|---|
| Paved walk | 16 m wide near the parachute tower, 19 to 20 m further west | measured in three photos |
| `RailQuay` | along the sea edge, posts every 5 m | measured 4.5 to 5.1 m |
| `LampQuay` | one row, on the land side only, 1.4 m behind the edge of the paving, in the lawn. So 17 to 21 m from the sea wall. One every 43 m | distances measured 39 to 48 m |
| `BenchQuay` | on the paving with its back to the lawn, half balls touching the kerb, looking at the sea. About every 24 m | the place from photos; the distance from one photo |
| `BinQuay` | beside a bench, 2.6 m from its middle. A second row stands at the sea wall, in front of a post, about every 70 m | likely |
| `PlanterQuay` | on the other side of the bench, long side to the sea, at times two in a row | from photos |

Usual order along the lawn: bin, bench, flower box, then a gap.

The avenue under the plane trees behind the walk is different: grey block paving, black cast iron benches with gold and wood. Only the bin is the same there.

## Where the sizes come from

- Photos with a known lens were laid flat by calculation. The scale comes from people (1.70 to 1.78 m), and was checked against the sea wall in two other photos. A slab measured 29, 30 and 32 cm.
- **Lamp, 11.1 m.** The task said seven to nine. In the photo of 2013 the whole lamp is visible from its foot, people walk 5 m in front of it, and it comes out at 11.1 to 11.4 m. A second photo, by the top of the foot and the distance between lamps, gives 11 m too. A render from the same spot puts it at the same height in the picture. Error about 0.6 m.
- Arms 1.40 m from the middle of the post to the middle of a bowl; bowls 0.65 m across.
- Bench: half balls 0.40 m, 0.79 m apart, seat 0.42 m high, from the photo of 2017 (bottle, shoe and lower leg as measure).
- Bin: 1.16 to 1.29 m in four photos, 1.22 m taken.
- Colours by numbers, against the pale slab, under a grey sky (red, green, blue): post of the sea wall 0.68 0.58 0.49, photo 0.69 0.60 0.53; rib of the bin 0.74 0.65 0.52, photo 0.74 0.67 0.60.

## Not as the task said

- The bin is no drum between two discs. It is a barrel with four curved ribs of pale concrete, red-brown boards between them and an iron cap.
- The bench has round steel bars, no wooden slats, and dark red boards at its ends. In sun the bars look white, so they are painted pale grey here.

## What differs from the photos, what is guessed

- The scrolls in the arms of the lamp have the right outline and thickness; their exact drawing is guessed. So are the panels on its foot.
- Some lamps carry loudspeakers, cameras and boxes. Left out.
- The bowls are clear glass in the photos; here one cannot look through them.
- The rings are painted a dull bronze. In evening sun the whole lamp shines golden; whether there is gold paint on it is open.
- The balls of the bench show dark specks and fine ribs of shadow in the photo; the shared stone picture has fewer specks.
- How far the bench swings (11 cm to each side) is estimated.
- Colour of the light at night: guessed warm white, no night photo seen.
- Photos are from 2010 to 2019. Most lie between 40.364 49.839 and 40.369 49.846. For the part south of 40.364 and for the last 500 m to Port Baku no photo with this paving was found: the one near Port Baku shows bare concrete during building work, with the same lamps.

## How it is made

`quay.py` has the pieces, `paving.py` the paving, `build.py` packs them with `pack.py`, `shapes.py` and `textures.py` of `street-life/`. A change there changes this file too. `view.py` renders pieces on the walk; `walk=yes` sets up a stretch by the table above. `check.py` with `spoil=hole`, `under`, `foot`, `end`, `many`, `twin`, `light`, `size` or `seam` breaks one thing in memory and must then end with 1.
