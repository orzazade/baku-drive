# Street life of Baku

The small things that make a street look like Baku: traffic lights, planting and pavement edges, street trade, yards, things of the big roads. One mesh for each piece, all at the origin.

    nice blender -b --factory-startup --python-exit-code 1 -P street-life/build.py -- out=<folder>/StreetLife.glb
    nice blender -b --factory-startup --python-exit-code 1 -P street-life/check.py -- <folder>/StreetLife.glb

`pieces.json` (written by the build) has the size, triangles and hit box of each piece. `places.json` says where they go: `rules` for kinds of road, `spots` for places a photo proves.

## Use

- Metres, up = +Z, zero is the pavement the piece stands on. The front looks to -Y. Feet go 3 to 10 cm into the ground, so a slope opens no gap.
- Multiply the corner colour in: it holds the paint and the shade. The pictures of metal, stone, wood and cloth are nearly white.
- `kind: run` repeats along x every `length` metres. `hangs: true` hangs on a post or a wall that stands at y = 0.
- `hit` is the plain box for the car (middle and size, piece at the origin); `null` means the car drives through.

## Traffic lights

| Piece | Where |
|---|---|
| `LightPost` | the usual one, streets with one or two lanes one way |
| `LightArm` | avenues with three lanes or more; the arm is 5.6 m long, its lights hang 5.1 to 6.1 m up |
| `LightPostCount` | rebuilt crossings, in place of `LightPost` |
| `LightWalk` | both ends of a zebra |
| `LightRepeater` | on another post at the stop line, lamps 1.4 to 1.7 m up |

- They stand 1 m past the stop line on the right kerb, 45 to 60 cm from the edge. Cars drive towards +Y; the road is on the -X side of the piece, so lamps and arm reach over it. For the left kerb of a one-way road mirror the piece in x.
- Lamps on a post are 20 cm wide and hang between 2.4 and 3.1 m, the small repeater right under them between 2.0 and 2.3 m, as in the photos of 2012 and 2017. Over the road they are 30 cm wide. Posts are black and square, 16 cm (the arm 20 cm), with one groove down each side; the cases are black too.
- `LightWalk` looks across the road, to the people on the other side.
- Lamps are materials of their own: `LightRed`, `LightAmber`, `LightGreen`, `LightStop`, `LightGo`, `LightStrip`, `LightCount`. In the file every one shines in its colour. The game sets the light of those that are off to zero; the glass keeps its dark colour. `LightStrip` takes the colour of the lamp that is on.
- `LightCount` is a flat plate with the whole picture from 0 to 1, upright. The file shows a 27; the game puts its own numbers there.

## Pavement edge and planting

- `TreeEdge` is the usual rim round a street tree in the paving; `TreeGrate` is for rebuilt streets of the centre. Both have a hole or soil in the middle, the trunk goes through the origin.
- `HedgeBox` repeats every 2 m, `HedgeBoxEnd` closes a row at both ends. Every length has its joints at x = -0.5 and +0.5, none at its ends.
- `KerbRail` hangs between two `KerbRailPost`; one post at every joint and at both ends.
- `PlanterRound` (red-brown stone, two bulging rings, round bush) stands in the middle line of foot streets, as in the photo of 2017. `PlanterBowl` has flowers, `PlanterSquare` stands at doors.
- `ShopSteps` and `ShopRamp` have the wall of the house at their back: y = +0.8 and y = +0.7.

## Street trade

- `TeaTable` carries the tray, the pot, sugar and two pear glasses. Chairs are pieces of their own and look to -Y: a chair at y = +0.75 is right without a turn, the others are turned by 90, 180, 270 degrees.
- `KioskOld` is the press kiosk with the green tent roof near Narimanov park, `KioskNew` the kiosk of today. `DrinksFridge` stands beside either.
- `FruitStand`, `FlowerStand`, `ShopGoods` and `IceFridge` stand with their back to a wall. `MelonHeap` belongs to the summer.
- Bunches of herbs and flowers and the fruit in the crates are heaps with a picture, with single fruits and heads on top that break the outline.

## Yards and quarters

- `SatDish`, `GasMeter`: the wall is the plane y = 0. The foot of the dish bracket is 40 cm above the origin, so put the origin 40 cm under the spot you want. The gas pipe comes out of the ground at the wall.
- `GrapeVine` covers 4 x 3 m, cars fit under it (2.3 m). Its leaves are single plates, seen from both sides: the material `StreetLeaf` must be two-sided and opaque.
- `StoneStack` and `SandHeap` belong together, beside a house that is being built.
- `TransformerHouse` stands free, 4 m from other walls.

## On the big roads

- `LaneArch` is the arch of the airport road: 17 m between the posts, four lanes, boards at x = -5.7, -1.9, 1.9, 5.7. `SignArch` has 15 m and three boards. Zero is the road deck. Free height 5.4 m. Both have a second hit box for the other post (`hit2`).
- `StreetScreen` is the material of the small lights on the arch. It shines by day and by night.
- `WaterBarrier` repeats every 2.4 m (half a white one, a red one, half a white one). `WorksFence` also goes every 2.4 m, but its panels stand apart (`kind: row`).
- `BendBoardRight` and `BendBoardLeft` are the red board with one white arrow head (road sign 1.34) for sharp bends, 1.2 x 0.6 m on two posts, its foot edge 0.92 m up. The arrow points to the right or the left of the driver who looks at it. Several stand in a row, 1.3 m from middle to middle, along a curve too: turn each to the cars.
- `PosterLantern` and `AdColumn` are the black and dark green ones of the avenues, `PosterCase` the one of today.

## Which one is the usual one

| Kind of road | Lights | Planting and edge | Trade | Other things |
|---|---|---|---|---|
| Airport road, big road out of the city | none, or `LightArm` | none | `MelonHeap` in summer | `LaneArch`, `SignArch`, `SpeedCamera`, `WaterBarrier` |
| Avenue | `LightArm`, `LightWalk` | `TreeEdge`, `HedgeBox`, `KerbRail` | `KioskOld` | `AdColumn`, `PosterLantern`, `PosterCase`, `SpeedCamera` |
| Street of the centre | `LightPost`, `LightWalk` | `TreeEdge`, `TreeGrate`, `BollardPost`, `ShopSteps` | `MenuBoard`, `CafeUmbrella`, `StreetSeller` | `ParkMeter`, `ParkSign` |
| Foot street, square, boulevard | none | `PlanterRound`, `PlanterBowl`, `PlanterWood`, `BollardBall` | `TeaTable`, `CafeUmbrella`, `IceFridge` | `AdColumn` |
| Street of a living quarter | `LightPost` | `TreeEdge`, `ShopSteps` | `KioskNew`, `FruitStand`, `ShopGoods` | `BinPlace`, `PowerCabinet` |
| Yard between blocks | none | none | none | `DominoTable`, `BinPlace`, `TransformerHouse`, `OldSofa`, `SatDish` |
| Low houses | none | none | `BreadOven` | `GrapeVine`, `GasMeter`, `WaterTank`, `StoneStack`, `SandHeap` |

## How it is made

- `shapes.py` makes closed bodies (boxes, turned bodies, bars, lumps), `draw.py` paints signs and posters, `textures.py` draws every picture, `pack.py` puts shade into the corners and writes the file. The pieces are in `lights.py`, `edges.py`, `trade.py`, `yards.py`, `bigroad.py`, one function each.
- `view.py` renders a row of pieces along a road from the height of a car.
- `check.py` with `spoil=hole`, `foot`, `end`, `many` or `twin` breaks one piece in memory and must then end with 1.
- Limits of the brief: 1,200 triangles for a light, 400 for a small thing, 2,500 for a stand, a kiosk, a small house or an arch. At most three materials each; the lamps of the lights are not counted, the brief asks for them one by one.
