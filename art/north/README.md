# Places north of the centre

Six known places of Baku, copied from photos. [Placements](places.json) · [Sources](SOURCES.md) · Pictures

Each file is one mesh in metres. Its front looks to −Y, z = 0 is the ground in front of the main door, and the middle is the middle of the footprint. The sizes come from `check.py`, which reads the finished GLB.

| File | Width × depth × height (m) | Triangles | Materials |
|---|---|---:|---:|
| [BahramovStadium.glb](BahramovStadium.glb) | 250.3 × 210.3 × 33.3 | 91,168 | 3 |
| [GanjlikMall.glb](GanjlikMall.glb) | 198.4 × 130.4 × 28.2 | 12,916 | 3 |
| [ConventionCentre.glb](ConventionCentre.glb) | 139.0 × 198.3 × 27.5 | 19,443 | 3 |
| [DernegulMetro.glb](DernegulMetro.glb) | 6.8 × 20.5 × 6.3 | 8,508 | 2 |
| [HeydarSportsComplex.glb](HeydarSportsComplex.glb) | 132.8 × 132.8 × 31.3 | 24,678 | 3 |
| [HyattRegency.glb](HyattRegency.glb) | 172.8 × 39.3 × 40.0 | 70,230 | 2 |

No shop, hotel or sponsor names are on them. The mall says only GƏNCLİK, the name of the district.

## Build, check, look

```sh
python3 sites.py
blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py -- HyattRegency
blender -b -t 4 --factory-startup --python-exit-code 1 -P check.py
blender -b -t 4 --factory-startup --python-exit-code 1 -P views.py -- HyattGarden
```

`sites.py` reads the map and writes `places.json`. `kit.py` adds to `../places/stone.py`; each place has its own file. `views.py` also lays a render beside its photo in `target/compare/`, if the photo is in `target/heroes/`.

`check.py` fails on too many triangles or materials, a lowest point off zero, faces without area, more than 0.6 % of rays that meet the back of a face, or a `places.json` that is not current. It only counts the places where a road runs into a model.

## Putting them in the city

- `DernegulMetro` stands four times. Its rows have a `model` key, their own outline and the numbers 9000000301 to 9000000304, because the map has no houses there.
- The mall's check shows 12 road hits. They are the service lane that ends at the garage door on the east side.
- The stadium pitch lies only 5 to 15 cm above z = 0. The ground under the wide models was not measured, so a slope could come through the pitch. Flatten the ground there, or look at it first.
- The subway stairs are painted dark on the ground. There is no hole.
- Not tried in Unreal, and not built into the city yet.

## What is guessed

- **Stadium**: roof heights (15 to 22 m, read from photos), the inside of the cut ends of the C, the back of the flat stand, the spacing of the gates, the exact spots of the light towers.
- **Mall**: heights (stone 20 m, glass wing 22 to 28 m), the south and south-west sides (seen only from far away in the air), the machines on the roof.
- **Convention centre**: heights (the prow is 21 m, worked out from one photo), the tail of the shell, the frame on the roof, the lower walls and the grass banks.
- **Metro**: one real photo and one builder's picture. The length is worked out. That all four entrances look the same is a guess, and so are the directions of 1, 2 and 4. The picture wall is only a pattern.
- **Sports complex**: porches, doors, ground-floor windows, the roof, and which side holds the main door. The height (31 m) and the 60 teeth come from one photo that shows half of them. The three low houses beside it are left as they are.
- **Hotel**: the street side of the wing and the north block, the porch columns, the open stairs between the houses, the roofs. Heights come from counted floors. On the garden side the real ground is one floor lower; that floor is left out. The pool is not built.
