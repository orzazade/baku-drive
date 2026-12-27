# Houses of the lanes

A family of 36 whole houses, three yard walls and a room over the lane for the Old City. `../old-city/plan.json` says which stands where; the same house stands in several places with another turn, length and stone colour.

    nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=LaneRow05.glb
    nice blender -b --factory-startup --python-exit-code 1 -P check.py -- LaneRow05.glb hit=LaneRow05Hit.glb

`-- list` prints the names, `-- table` writes `family.json` (sizes) for the plan. `family.py` lists every house, `../old-city/homes.py` holds the parts, `street.py` makes pictures of the lanes.

## One set of pictures

The houses carry no pictures. **`LaneKit.glb`** (build it like a house) holds all of them, one small slab for each material. After the import give every house the materials of `LaneKit` with the same name. A house with its own pictures: `build.py -- own out=...` (about 3 MB more each).

- `HeroStone`, `HeroRough` and `HeroCoat` (plaster) take the `tone` of the plan as a factor on their colour. All others stay as they are.
- Night: `HeroLamp` are the lamps. The lit shops are the top row of the picture of `HeroPane`.

## Axes

The middle of the front, at the street, is the origin. x runs along the front to the right as seen from the lane, y goes into the house, z is up. The walls go 2.6 m down, so a house can stand on a slope. Row houses have bare side walls, `LaneFree` ones are finished on four sides.

| Name | What it is | Wide x deep, m | High, m | Triangles | MB | Times in the plan |
| --- | --- | --- | --- | --- | --- | --- |
| `LaneRow01` | white plaster, red door on three steps | 5.6 x 7 | 6.4 | 20,617 | 0.9 | 16 |
| `LaneRow02` | narrow stone front, iron balcony with a carpet | 6.6 x 8.8 | 7.5 | 23,418 | 1.1 | 7 |
| `LaneRow03` | one storey, grey arched door, green window | 7.7 x 7 | 4.8 | 17,892 | 0.8 | 1 |
| `LaneRow04` | cream plaster, carriage gate, round balcony full of pots | 7.7 x 10.5 | 7.4 | 36,864 | 1.8 | 11 |
| `LaneRow05` | stone, red bay over a red arch | 9 x 8.8 | 7.5 | 25,209 | 1.2 | 8 |
| `LaneRow06` | three storeys, plaster, many air conditioners | 9 x 11.4 | 10.2 | 43,693 | 1.9 | 0 |
| `LaneRow07` | row of three small shops with carpets | 10.5 x 7 | 4.5 | 19,907 | 0.9 | 9 |
| `LaneRow08` | washed stone, round arches in two rows, iron rail on the roof | 10.5 x 10.2 | 7.7 | 41,134 | 1.9 | 18 |
| `LaneRow09` | old rough stone, walled-up door, crossed grilles, meters | 12.2 x 8.8 | 7.1 | 42,995 | 1.9 | 23 |
| `LaneRow10` | rich front of three storeys, stone balconies | 12.2 x 11.4 | 11.8 | 49,431 | 2.3 | 0 |
| `LaneRow11` | plaster, two glazed bays, green gate door | 14.3 x 8 | 7.3 | 44,232 | 1.9 | 19 |
| `LaneRow12` | rich front, stone balcony over an arched door | 14.3 x 11.2 | 8.3 | 40,295 | 1.8 | 2 |
| `LaneRow13` | high foot, swelling grilles, dark bay | 16.7 x 9 | 7.7 | 37,943 | 1.7 | 24 |
| `LaneRow14` | long windows with iron rails above, grilles below | 16.7 x 11.6 | 8.4 | 44,814 | 2.1 | 7 |
| `LaneRow15` | small rough stones between smooth corners | 19.5 x 9.8 | 7.7 | 78,437 | 3.5 | 12 |
| `LaneRow16` | six tall shop windows, iron balcony | 19.5 x 11.4 | 8.4 | 43,987 | 2.0 | 17 |
| `LaneFree01` | grey plaster that peels, side door on steps | 5.6 x 6.6 | 6.5 | 21,838 | 1.0 | 65 |
| `LaneFree02` | low white house under leaves, green door with studs | 6.6 x 6.6 | 4.1 | 35,738 | 2.0 | 15 |
| `LaneFree03` | rough stone corner house, crossed grilles | 7.7 x 8.8 | 7.1 | 37,757 | 1.7 | 46 |
| `LaneFree04` | nearly blank smooth wall, awning, three small arches at the side | 9 x 7 | 7.0 | 28,611 | 1.3 | 6 |
| `LaneFree05` | three storeys, open wooden balcony over a tall arch | 9 x 10.4 | 10.8 | 53,467 | 2.6 | 2 |
| `LaneFree06` | plaster, round balcony, two shops | 10.5 x 8.8 | 7.4 | 44,577 | 2.1 | 42 |
| `LaneFree07` | low shop with four arches | 12.2 x 7 | 4.6 | 28,712 | 1.3 | 32 |
| `LaneFree08` | wooden gallery along two sides | 12.2 x 10.4 | 7.5 | 62,306 | 2.9 | 16 |
| `LaneFree09` | large rough stone house with a gate | 14.3 x 9.4 | 7.6 | 66,788 | 2.9 | 37 |
| `LaneFree10` | windows closed with stone lattice | 16.7 x 8 | 7.5 | 82,223 | 4.8 | 19 |
| `LaneFree11` | three storeys, two glazed bays, five tall arches | 16.7 x 11 | 11.1 | 70,530 | 3.5 | 6 |
| `LaneFree12` | long white front with level joints | 19.5 x 9 | 8.1 | 59,982 | 2.8 | 11 |
| `LaneFree13` | three storeys with wooden galleries | 19.5 x 11.4 | 10.6 | 83,708 | 4.0 | 4 |
| `LaneFree14` | grey plaster, green gate, washing | 10.5 x 11.4 | 10.5 | 62,814 | 2.9 | 12 |
| `LaneFree15` | stone, gables over the windows | 14.3 x 11.6 | 7.9 | 51,376 | 2.5 | 16 |
| `LaneFree16` | long plain house, brown bay, two doors | 16.7 x 8 | 7.4 | 44,172 | 2.0 | 65 |
| `LaneFree17` | sage plaster, painted gallery, blue door | 9 x 7 | 6.9 | 38,845 | 1.7 | 57 |
| `LaneFree18` | small rough stone house, studded door | 6.6 x 6.6 | 6.7 | 33,772 | 1.5 | 36 |
| `LaneFree19` | small cream house, red door on steps | 7.7 x 6.8 | 6.8 | 27,941 | 1.3 | 60 |
| `LaneFree20` | stone, two red gates, long red gallery | 14.3 x 7.2 | 7.5 | 49,732 | 2.3 | 45 |
| `LaneWall03` | yard wall | 3.2 x 0.5 | 0.7 | 4,124 | 0.2 | 18 |
| `LaneWall05` | yard wall with a green door | 5.2 x 0.5 | 0.7 | 9,480 | 0.4 | 8 |
| `LaneWall08` | yard wall with a gate and leaves | 8 x 0.5 | 0.7 | 18,477 | 1.1 | 12 |
| `LaneArch` | room over the lane; 3.5 m wide, 3.1 m high for whoever passes | 4.2 x 4.6 | 0.7 | 8,212 | 0.4 | 4 |

## Sizes

From photographs: doors 2.2 to 2.5 m, a course of stone 0.29 to 0.37 m (rough walls 0.19 to 0.29 m), storeys 2.8 to 4.2 m counted in courses. Widths and depths are steps of about 17 %, so that with 8 % of stretch they meet every plot on the free map.

## What is a guess

- Sides and backs, nearly always: photographs show fronts.
- Everything on the roofs, from two views over the roofs.
- No house is a copy of one real house; each follows the photographs in SOURCES.md. Where such a photograph has a place, the plan sets that house there.
