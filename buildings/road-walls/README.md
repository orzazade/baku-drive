# Road walls

56 pieces for the map program: the tall limestone walls beside the big roads, walls that hold back the hills, stairs, a steel screen, fences and low walls. `pieces.json` holds the size of each one, `places.json` says where they go.

    blender -b --factory-startup --python-exit-code 1 -P road-walls/build.py -- out=<dir>/RoadWalls.glb
    blender -b --factory-startup --python-exit-code 1 -P road-walls/check.py -- <dir>/RoadWalls.glb

`pieces.py` has the shapes, `stones.py` the tools, `textures.py` draws the pictures in `textures/`, `view.py` makes test pictures, `where.py` makes `places.json`.

## Which piece for which road, where the table says nothing

| Road | Usual piece |
|---|---|
| Airport road, ring road, other motorways, with low houses behind | `WallPillar`, post on every joint |
| Main roads at the foot of a hill | `WallDiamond`; `RetainSmooth` where the ground behind is higher than 3 m |
| Main roads with gardens or restaurants behind | `WallFrame` |
| Offices, parks, schools | `WallGrille` |
| Yards and lanes of the old quarters and settlements | `WallBlock`, `WallBlockPost` every fourth or fifth joint, a gate every 15 to 25 m |
| Edge of a road above lower ground | `WallZigzag` or `Parapet` |
| Ways down into an underpass of the avenue | `RetainRough`, a pier every 14 m |
| New roads through a slope | `RetainConcrete` or `RetainSplit` with `RailWhite` on top |
| Oil fields and empty land | `ScreenMetal` |
| Building sites | `FenceTinBlue`, `FenceTinGreen` |
| Sports pitches, plots, substations | `FenceMesh` |
| Lawns and gardens in the centre | `ParapetRough`, `ParapetLow` |
| Lawns of the squares by the Seaside Boulevard | `Balustrade` |

Leave gaps at side streets and at petrol stations. No wall in front of tall new houses: the walls hide low ones.

## How to set them

- x runs along the road, the front looks to -y, z is up, zero is the ground. Walls and stairs reach 3 m below zero, fences 0.6 m, for ground that falls. On a slope set each length level and let the row go in steps.
- A line in `places.json` has the road on its right. Tall and low walls stand with their middle on the line. Walls that hold back a hill have their front face on it and the hill behind.
- `post` names the piece that stands on every joint and closes the row at both ends. It hides the bend too. `post` of `WallBlock` and of the retaining walls is only needed where their line in `pieces.json` says so, and at the ends.
- `variants`: the same length with other stones. Mix them, so that no stain comes back every 4 m.
- `gate` takes the place of a length. `GateStone` is 6 m long and carries the profile of `WallPillar`.
- `stretch`, for the height of the retaining walls. Take every corner at or above the upper `z` and move it by the missing height. Move v of the corners of `material` that you moved by `uv_per_metre` times that height: then no stone gets longer. `along` gives the way of the move for the leaning wall. This reaches 6 m and more. Downwards it goes as far as the strip is high; for lower walls let the piece sink into the ground.
- Stairs climb to +y. `next` is the place of the next flight or landing. Two `StairPost` at the foot and two at the head, x = -1.15 and 1.15. They have no box: drive on a ramp there.
- `Balustrade` runs on without a post: rail, foot and the spacing of the balusters fit at every joint. Put `BalustradePost` at both ends, in every bend and on every second joint (every 8 m); on every joint is right too.
- `RailWhite` stands on a wall: zero is the top of the wall, 5 to 10 cm behind its edge.
- `hit` is the box a car bumps into. `WallPillarPost` has a lamp at its foot, 0.72 m in front of the wall. At night it lights the pillar from below.

## Where they go

`places.json` has 297 places. 17 are `photo`: seen in a photo whose place is known. 11 are `likely`: the line of the wall is in OpenStreetMap, beside a motorway or trunk road, and press reports say tall sand-coloured walls stand along all of these. The rest are `guess`: the line of the wall or of the steps is in OpenStreetMap, what it looks like is not known.

- Heights in the table: seen in the photo, else the usual height of the piece. For steps it is a rough guess from their length; take the real one from the ground.
- Steps are those outdoors. The stairs of the pedestrian underpasses are in the table of `tunnels/` and are left out here. Where that table puts a wing wall at the tunnel by the avenue (40.4027, 49.8818), it goes first and `RetainRough` begins after it.
- No free photo shows the walls of Babək, Ziya Bünyadov and the ring road, or the airport road by day. The one photo of the airport road is from an evening in 2011.
- Seen on the Salyan road just south of the map, for a later larger map: `WallGrille` 40.3062, 49.7944 (sea side); `WallDiamond` 40.3034, 49.8128 (hill side) and 40.3114, 49.8206 (hill side); `WallFrame` 40.3042, 49.8170 (sea side); `RetainSmooth` 40.3078, 49.8197, 8 m high, below the cemetery; `WallZigzag` 40.3114, 49.8206 (sea side); `ScreenMetal` 40.3197, 49.8210 to 40.3308, 49.8280 (hill side); `Parapet` 40.3237, 49.8229 (sea side).

To make the table again, ask the Overpass service for barrier=wall, retaining_wall, fence and for the main roads and steps on our map (`osm_walls.json`, `osm_roads.json`), and for the streets of the hand-written places (`osm_spots.json`), each with `out tags geom`.

## From photos, and not

From photos: `WallPillar`, `WallDiamond`, `WallFrame`, `WallGrille`, `WallZigzag`, `WallBlock`, `GateYard`, `RetainRough`, `RetainSmooth`, `RetainSplit`, `RailWhite`, `ScreenMetal`, `Parapet`, `ParapetLow`, `ParapetRough`, `Balustrade`, the stairs (beside the funicular). Sizes are measured against cars and people in them, good to about 10 %.

Common shapes without a photo from Baku: `GateStone`, `GateGrille`, `RetainConcrete`, `FenceTinBlue`, `FenceTinGreen`, `FenceMesh`.

## What stands around them

Pavement of grey slabs or bare dusty concrete, 1.5 to 3 m, a pale kerb, yellow edge line. Conifers, oleander or bare earth behind and in front of the walls, lamps on tall poles between road and wall. Few plants grow on the walls themselves; ivy was in none of the photos. Yellow and brown gas pipes run along the yard walls at 2 to 3 m.

`Balustrade` was measured in one night photo of the very spot (Baku Bulvar9): post, spacing (25 cm), shape and parts of the height are read from it, 0.97 m for the whole is taken as usual. One post stands in the bend; no second one is seen in the next 5 m, a bin hides the rest, so the distance of the posts is a guess. By day the stone is taken as the yellow limestone of the other pieces. The photo is from 2010.
