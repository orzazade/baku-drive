# West Town, Dernegul

A housing estate by the Dernegul metro: 17 houses (21 blocks), the Landau School, a kindergarten, the entrance arch with its barriers and the yards.

From the air · From the main road · Gate · Yard from a balcony · Doors · School · [Sources and guesses](SOURCES.md)

## Lists

- [places.json](places.json): 21 places, same form as `art/places/places.json`, plus `model`, the GLB's name. The 17 houses are 4 slabs, 3 pairs (`...A` and `...B`, two houses that touch), 2 singles and 5 towers. `A` of a pair replaces the OSM way of both; `B`, the kindergarten, the gate and the sports tent have numbers of our own (9000000201 to 9000000206) and an `outline`. The outline of the gate is its house only, so the road under the arch stays free.
- [things.json](things.json): `barriers`, `trees`, `lamps`, `benches`, `models` (planters, gazebos, playground, parking lines), `walls`, `areas`. `seen` says where each was read. `turn` works as in places.json; `drive_deg` counts from east against the clock. `estate: false` marks two barriers in the lanes just outside the wall.

The ground falls about 5 m from the school to the first tower. So the yards are single pieces to put on the ground one by one, and `areas` are shapes to paint, not one flat plate. The parking lines are 6 mm thick, the playground mat 15 mm. Everything else in `models` is solid.

## Models

Metres, centred on the walls, ground at 0, front to -Y. Sizes include balconies, steps and cornices.

| File | Width x depth x height | Triangles | Floors |
|---|---|---:|---|
| [LandauSchool.glb](LandauSchool.glb) | 75.89 x 53.37 x 15.30 | 8,676 | 3 |
| [WestTownBays.glb](WestTownBays.glb) | 15.10 x 5.05 x 0.01 | 80 |  |
| [WestTownBench.glb](WestTownBench.glb) | 1.80 x 0.51 x 0.88 | 104 |  |
| [WestTownBlockA.glb](WestTownBlockA.glb) | 30.80 x 24.31 x 52.67 | 23,640 | ground + 13 (+1), left half of a pair |
| [WestTownBlockB.glb](WestTownBlockB.glb) | 30.80 x 24.31 x 52.67 | 23,640 | ground + 13 (+1), right half of a pair |
| [WestTownGate.glb](WestTownGate.glb) | 15.26 x 42.45 x 6.70 | 286 | 1 |
| [WestTownGazebo.glb](WestTownGazebo.glb) | 6.80 x 6.80 x 3.75 | 950 |  |
| [WestTownKindergarten.glb](WestTownKindergarten.glb) | 38.50 x 15.75 x 7.65 | 488 | 2 |
| [WestTownLamp.glb](WestTownLamp.glb) | 2.06 x 0.26 x 5.07 | 126 |  |
| [WestTownPlanter.glb](WestTownPlanter.glb) | 6.00 x 1.20 x 1.69 | 812 |  |
| [WestTownPlayground.glb](WestTownPlayground.glb) | 15.00 x 10.00 x 3.52 | 400 |  |
| [WestTownRampRoof.glb](WestTownRampRoof.glb) | 17.20 x 14.80 x 3.00 | 52 |  |
| [WestTownRoundPlanter.glb](WestTownRoundPlanter.glb) | 4.00 x 4.00 x 1.01 | 688 |  |
| [WestTownSingle.glb](WestTownSingle.glb) | 35.64 x 23.08 x 51.77 | 27,976 | ground + 13 (+1) |
| [WestTownSlab.glb](WestTownSlab.glb) | 58.10 x 24.31 x 52.67 | 46,862 | ground + 13 (+1 in the two high parts) |
| [WestTownSlide.glb](WestTownSlide.glb) | 4.83 x 1.60 x 3.52 | 206 |  |
| [WestTownSportsHall.glb](WestTownSportsHall.glb) | 39.08 x 20.00 x 8.40 | 262 |  |
| [WestTownTower.glb](WestTownTower.glb) | 35.64 x 27.02 x 58.27 | 32,374 | ground + 15 (+1) |

One to three materials a file, taken from `art/places/stone.py` (stone, paint, glass); vertex colours tint them.

## Rebuild

```sh
python3 sites.py        # places.json, and how far OpenStreetMap is from it
python3 things.py       # things.json; says so when a thing stands in a house or on a road
blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py
blender -b -t 4 --factory-startup --python-exit-code 1 -P check.py
blender -b -t 4 --factory-startup --python-exit-code 1 -P views.py -- Air Road
```

Names after `--` build or draw only those. `small.py` has the pieces of the yards. Trees in the views are stand-ins, the city has its own.

## State

Built and checked in Blender. Not yet loaded in the city builder or in Unreal.
