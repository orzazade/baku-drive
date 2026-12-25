# Nizami Street stone house

Start with the pedestrian corner and the shop row. The patterned paving belongs to this test scene. The roadway is a separate stand-in for checking sightlines. Open the corner, shop, front or side. Each has a matching grey block in the same folder. The camera is 1.42 m above the road. The front inspection hides trees between the camera and the road but keeps their shadows. These are Blender daylight renders of the exported GLB. The surroundings are test scenery. See [sources and estimates](SOURCES.md).

## Kit and placement

[Nizami.blend](Nizami.blend) contains the assembled house and packed textures. [House.glb](House.glb) uses 258 placements of 21 meshes, 262,152 triangles and four shared materials. [Bays.glb](Bays.glb) supplies each mesh once at the origin. Import the parts separately or they will overlap. [House_Far.glb](House_Far.glb) uses 10 triangles and one material. It repeats the front and side on the opposite walls. The far texture contains soft shadows.

In Blender, +X runs right along the front, +Y goes inside, +Z points up. The house origin sits on the front left corner at pavement height. The footprint measures 19.6 × 14 m. The cornice reaches 16.81 m. The chimney caps reach 17.771 m. Allow 1.43 m beyond the wall for rails and planters. In glTF, +Y points up and +Z points out of the front. All parts are static. The shop displays sit behind a thin transparent pane. There are no full rooms, hinges, markers or collision meshes.

| Mesh | Triangles per copy | Slots | Pivot and repeat in metres |
|---|---:|---:|---|
| Books | 1,426 | 4 | Bookshop door, centre at pavement, 2.8 wide |
| Display | 2,934 | 4 | Book window, same |
| Tea | 1,354 | 4 | Tea shop door, same |
| Cafe | 1,598 | 4 | Tea window, same |
| Portal | 1,530 | 3 | Timber double doors, same. The plate reads 81. Use this bay only for the reference house |
| Window | 430 | 2 | Dark frame, wall centre at floor, 2.8 wide |
| Ivory | 526 | 2 | Pale frame, same |
| Blind | 706 | 2 | Partly closed blind, same |
| Lace | 1,486 | 3 | Iron grille, same |
| French | 514 | 2 | Balcony door, same |
| Frieze | 516 | 1 | Carved band, same pivot as first upper window |
| Quoin | 180 | 1 | Stone blocks centred on a pier at floor height |
| Balcony | 7,884 | 2 | Curved lower rail, seam between two bays at floor level |
| Lattice | 5,724 | 2 | Straight upper rail, same |
| Boxwood | 1,776 | 2 | Same as Balcony, add once per planted pair |
| Cooler | 880 | 2 | Centre on wall at bottom of housing |
| Drain | 304 | 2 | On a pier at first upper floor, spans four storeys |
| Crown | 432 | 1 | Centre on wall at top of last floor, 2.8 wide |
| Return | 264 | 1 | Right end of a wall at pavement, 90° outside corner, four storeys |
| Roof | 12 | 1 | Centre of 2.8 m square at 16.72 m |
| Chimney | 48 | 1 | Centre at roof surface |

Place shops every 2.8 m. Stack the upper floors at 4.4, 8.25 and 12.1 m. Add the crown at 15.95 m. Place the balcony door in the first bay of each pair. Rotate the next wall 90° about +Z. For a three-storey building omit one upper floor and shorten the drain and corner trim accordingly.

## Street furniture

[Promenade.glb](Promenade.glb) holds the five separate meshes below. Their origins sit at the centre of the base at pavement level, with the bench facing −Y. Keep the trees near the camera. At a distance use the city’s existing trees. These props have no automatic LOD or collision.

| Part | Triangles | Material slots |
|---|---:|---:|
| Bench | 708 | 4 |
| Bin | 468 | 4 |
| Cypress in planter | 19,868 | 7 |
| Lyre street lamp | 1,440 | 3 |
| Plane tree | 53,921 | 5 |

## Test on the map

Run these commands here with Blender 5.3.1. The first four rebuild the house, distant mesh, street furniture and ten views. The fifth needs the local city tiles. The last reloads the exports and checks geometry and texture coverage. Omit `-- --street` to check the kit alone.

```sh
blender -b --factory-startup --python-exit-code 1 -P build.py
blender -b --factory-startup --python-exit-code 1 -P far.py
blender -b --factory-startup --python-exit-code 1 -P preview.py -- promenade
blender -b --factory-startup --python-exit-code 1 -P preview.py
blender -b --factory-startup --python-exit-code 1 -P street.py -- 12
blender -b --factory-startup --python-exit-code 1 -P check.py -- --street
```

The street script reads the current citygen wall triangles and road centre lines. It selects three- and four-storey surfaces roughly parallel to and facing Nizami Street, 4–22 m from a road sample. The trial found 30 candidates totalling 946.6 m. The 300-triangle layer in `target/Nizami_Trial.glb` covers those faces. It can include the wrong architectural period, a hidden wall or a shop above the kerb. Many walls have guessed heights. This is a placement test. Check each location against current photographs before using it.

The number after `--` selects the detailed example from the local filming points. Indices can change when the city is rebuilt. Here 12 selected a 37.5 m wall with 13 bays in tile 4,4. Grey and detail show the same point. The base tile has no Unreal material effects in Blender. The selected wall in `target/Detail_Trial.glb` uses 138,160 triangles. Import the GLB as a scene to preserve its map coordinates. The detail layer sits 31.5 cm ahead of the source wall so recessed windows clear the block.

## Unreal handoff

After visual approval, keep the existing road and building collision. Test the detail layer on one verified face, with the same coordinates as the city tiles. Disable the matching far face as detail streams in. For permanent use, replace that part of the grey wall, close the ends and fit the plinth to the actual pavement. Instance repeated parts and group the shutter slats. Use the 2,048 × 2,048 colour atlas and the tangent-space normal map. Keep the opaque upper glazing glossy. Check the shop glass separately in Unreal. Its blend material has opacity 0.245 and roughness 0.125. The full house has a separate 2,048 × 1,024 distance texture. No automatic LOD switch ships in the files.

The local test covers mesh import and still cameras. Unreal placement, changes of distance in motion, collision clearance, shadows and frame time on the M4 Pro still need an in-game check.

## Maiden Tower and Double Gates

Maiden Tower and Double Gates show the exported models from 1.42 m in Blender. See the entrance and passages up close. The grey comparisons use simple volumes in the same test square. The surrounding houses, paving, trees and furniture are for scale. These pictures do not show the Unreal map.

| File | Triangles | Placement |
|---|---:|---|
| [MaidenTower.glb](MaidenTower.glb) | 288,924 | Centre of the round base, at the uphill entrance grade. The skirt extends 3 m below zero. The spur runs along glTF +X. |
| [DoubleGates.glb](DoubleGates.glb) | 157,436 | Midpoint between the two lanes at road height. The outer face looks north. The wall is 33 m wide. |

Each file contains one static mesh at the origin in metres, glTF +Y up, +Z out. Both use the same opaque material with two embedded 2048 × 2048 maps for colour and normals. Enable Nanite on import. There are no separate far meshes or collision shapes. Set the tower height from the uphill entrance. Retain its old footprint collision. At the gate, trim only the specified section of the long wall and keep the rest. Use separate pier colliders. Leave both lanes open at ±4.82 m along local X. Verify the slope, kerbs, vehicle clearance and frame time in the game.

Run these commands from this folder. The placement step reads the map extract and writes landmarks.json locally. Each turn is the clockwise bearing of glTF +Z from north. The replaces list contains whole OSM ways. The partial_way field means to cut only the central span given in cut_width_m.

```sh
python3 placement.py
blender -b -t 4 --factory-startup --python-exit-code 1 -P landmarks.py
blender -b -t 4 --factory-startup --python-exit-code 1 -P check_landmarks.py
blender -b -t 4 --factory-startup --python-exit-code 1 -P landmark_views.py
```

The reload check samples each arch at 41 positions from −2 to +2 m and four heights up to 3.4 m. It requires power-of-two texture dimensions up to 4096 pixels. It also checks the solid piers, vaults, tower diameter, materials, transforms and triangle budgets. This tests the visible surfaces. Unreal collisions are separate.

When the generated city includes both landmarks, append `-- --city` to the Blender check command. It also verifies the two rotations and compares both ends of each passage with the game road points.

## Skyline models

All 15 places in a Blender test plaza. The three Flame Towers have independent ground pivots and share one preview. Each GLB has one named mesh at identity, two or three opaque slots and a single packed 1024 px atlas. Enable Nanite. Sizes below are local X, Y and Z in metres after reimport. They include the foundations below grade. The Flame Towers extend 8 m underground.

[The central manifest](target/skyline.json) goes beside the Old City manifest. The existing city builder reads it automatically. [The eastern manifest](target/east.json) stays out until the map expands. These two small ODbL files are the only skyline outputs tracked under target. Original inputs, test cities, photography and intermediate renders stay local.

| File | Size including skirt | Triangles | Slots | Area |
|---|---|---:|---:|---|
| [FlameSouth.glb](FlameSouth.glb) | 65.04 × 51.48 × 190.04 | 140,146 | 3 | Centre |
| [FlameNorth.glb](FlameNorth.glb) | 62.29 × 51.49 × 169.04 | 122,766 | 3 | Centre |
| [FlameWest.glb](FlameWest.glb) | 67.98 × 51.49 × 172.85 | 133,194 | 3 | Centre |
| [HiltonBaku.glb](HiltonBaku.glb) | 84.55 × 33.43 × 106.52 | 146,696 | 3 | Centre |
| [GovernmentHouse.glb](GovernmentHouse.glb) | 102.96 × 68.46 × 53.62 | 109,868 | 3 | Centre |
| [ParkBulvar.glb](ParkBulvar.glb) | 148.6 × 60.4 × 35.0 | 79,942 | 3 | Centre |
| [CentralBank.glb](CentralBank.glb) | 66.1 × 48.1 × 65.15 | 62,890 | 3 | Centre |
| [HeydarPalace.glb](HeydarPalace.glb) | 54.24 × 72.1 × 27.76 | 8,088 | 3 | Centre |
| [MallTwentyEight.glb](MallTwentyEight.glb) | 111.46 × 100.54 × 31.65 | 46,161 | 3 | Centre |
| [ADNSU.glb](ADNSU.glb) | 136.78 × 121.78 × 35.47 | 93,744 | 3 | Centre |
| [CarpetMuseum.glb](CarpetMuseum.glb) | 120.52 × 47.58 × 28.16 | 88,562 | 3 | Centre |
| [CrescentHotel.glb](CrescentHotel.glb) | 176.89 × 33.67 × 170.44 | 406,472 | 2 | Centre |
| [HeydarCenter.glb](HeydarCenter.glb) | 193.62 × 135.68 × 75.3 | 356,564 | 3 | East |
| [SocarTower.glb](SocarTower.glb) | 48.16 × 59.97 × 214.08 | 86,304 | 3 | East |
| [ButaPalace.glb](ButaPalace.glb) | 78.29 × 97.2 × 29.05 | 17,182 | 3 | East |
| [AirportTerminalOne.glb](AirportTerminalOne.glb) | 274.4 × 226.07 × 34.03 | 186,942 | 3 | East |
| [CBATower.glb](CBATower.glb) | 65.22 × 73.35 × 169.08 | 103,956 | 2 | East |

From this folder with Blender 5.3.1 and the map team's existing release build of citygen, run the following. To rebuild only some meshes append `-- FlameNorth FlameWest` to the first line. The normal placement step uses the local extract. To regenerate the eastern snapshot as well, first save the [Overpass](https://overpass-api.de/api/interpreter) response for `[out:json][timeout:15];way(id:186259702,372129341,1513911772);out geom;` as `target/east-osm.json` and add `--east` to the placement commands.

```sh
blender -b -t 4 --factory-startup --python-exit-code 1 -P skyline.py
python3 skyline_locations.py --stage
python3 placement.py
mkdir -p target/district
../../tools/citygen/target/release/citygen ../../mapdata/source/osm-central-baku-2026-12-23.json.gz ../../mapdata/source/srtm-30m-n40e049.tif target/district ../../mapdata/source/houses-extra-2026-12-23.json.gz target/landmarks.json target/trial.json
blender -b -t 3 --factory-startup --python-exit-code 1 -P check_skyline.py -- --city target/district/city.json
blender -b -t 4 --factory-startup --python-exit-code 1 -P district_views.py
python3 skyline_locations.py
```

The road test checks visible mesh intersections at 0.37 m and 1.45 m above nearby centre lines and 0.93 m to either side. It caught the service road at the west Flame Tower and passages at ADNSU and 28 Mall. These rays do not measure full lane clearance or Unreal's simplified collision. Compare the street view in Unreal before accepting placements. Exterior shells have no interiors. The glass uses painted reflections. [Sources and assumptions](SOURCES.md) cover the estimates.
