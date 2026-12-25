# East side: eleven models from photos

Buildings of the east of Baku for Baku Drive, made in Blender by Python: the stadium and its village, the gymnastics arena, Koroghlu, and the towers of Heydar Aliyev Avenue and White City. Each model is one GLB in metres. The front looks to −Y, zero is the middle of the map outline, and z = 0 is the highest ground near the front. Every foot goes 3 m below that.

Nothing here has been tried in Unreal.

| File | What it is | Map ways it replaces | Size in m (width, depth, height) | Triangles | Materials |
|---|---|---|---|---|---|
| `OlympicStadium.glb` | Stadium with its stands, field and two big ramps | none (number 9000000801) | 348.9 × 366.8 × 64.3 | 66,894 | 3 |
| `GymnasticsArena.glb` | Gymnastics arena | 337131956 | 122.7 × 165.3 × 25.1 | 36,516 | 3 |
| `TaxTower.glb` | The turning tower of the tax ministry | 669647799 | 80.9 × 45.6 × 169.1 | 28,342 | 2 |
| `KorogluMetro.glb` | Entrance hall of Koroghlu metro station | 356885127 | 48.8 × 51.8 × 17.9 | 1,087 | 3 |
| `PropertyTower.glb` | The twisted glass tower with its wavy hall | 669647897, 1063366801 | 82.7 × 63.1 × 116.5 | 17,540 | 2 |
| `RaffleTower.glb` | Tower of flats with shops, no name on it | 669909287, 1066553783 | 78.5 × 61.9 × 85.8 | 15,727 | 2 |
| `HunerTowers.glb` | Two towers of flats on one block of shops, no name on them | 1213280721, 1240739217, 1240739218 | 98.9 × 108.1 × 85.8 | 30,876 | 2 |
| `AzersuTower.glb` | Glass office tower, no name on it | 357399630 | 48.1 × 29.5 × 124.2 | 13,464 | 2 |
| `VillageCorner.glb` | Village house with cut corners, 4 times | 356876931, 356876926, 356876929, 356876934 | 104.1 × 39.0 × 55.3 | 73,645 | 2 |
| `VillageCourt.glb` | Village house round a deep court, 5 times | 356876949, 356876951, 356876954, 356876956, 356876959 | 77.6 × 58.1 × 55.3 | 81,185 | 2 |
| `VillageTower.glb` | Village tower, 4 times | 356876940, 356876942, 356876944, 356876947 | 41.1 × 28.7 × 68.2 | 52,204 | 2 |

Heights are above z = 0. The numbers come from `check.py`.

## Build, check, look

Run from this folder:

```
nice blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py -- TaxTower
python3 sites.py
nice blender -b -t 4 --factory-startup --python-exit-code 1 -P check.py -- TaxTower
nice blender -b -t 4 --factory-startup --python-exit-code 1 -P views.py -- TaxPark
```

`sites.py` writes `places.json` for every GLB that is there. `python3 sites.py --corners TaxTower` prints the outline and the ground height at each corner. `check.py` without names checks all 21 places. It looks for faces that point inwards, faces without area, outlines that are not covered and roads that hit the model. `views.py` renders into `views/`, and puts the photo beside the render in `target/compare/` when the photo is on disk.

`base.py` loads the shared kit from `../north/kit.py` and `../places/stone.py`. Changing those changes these models too. `village.py` writes a side of a house as a row of letters (window, loggia, balcony), so another house of that style needs only an outline and its rows.

## Putting them in the city

- Use `places.json`: position, turn and the ways to take out. The 13 village places share three models through the `model` field, as in `../north`.
- All of it needs `osm-more-east-2026-12-24.json.gz` in `mapdata/source`.
- The map has no house for the stadium, so its row carries its own `outline`.
- The ground heights come from a radar flight in 2000. It gives 6 m at the stadium and about 28 m at the arena, the village and Koroghlu. All of these were built later, so look at the ground there before trusting it.
- The stadium ramps go outside its outline. So does the low west part of `TaxTower`, about 40 m to the south-west.
- `RaffleTower` and `PropertyTower` stand on or beside a second map way. Take out both ways.
- The low house 1378968133 beside `AzersuTower` is not replaced. It stays the map's.
- The ground under the village houses differs by up to 3 m along one house.
- There is no `things.json`. The pool beside `PropertyTower`, the garden of the village and the lamps on the stadium square were not made.

## What is guessed

- `OlympicStadium`: the height of the deck (9 m), the inner stands, and the length and slope of the ramps. The field is at ground level, but the real one is probably lower.
- `GymnasticsArena`: the sides, the back, the roof, the depth of the terrace and the stairs.
- `TaxTower`: a turn of 40° in all, and the back of the low house.
- `KorogluMetro`: the back, the roof and the height.
- `PropertyTower`: the height. One source gives 114.3 m, the map and the glass maker 126 m. The model uses 114.3 m, with 2 m of roof parts on top.
- `RaffleTower`, `HunerTowers`: the backs, the shop fronts and the place of the wooden strip. Both use one tower type of 20 floors.
- `AzersuTower`: one good photo. The back mirrors the front, and trees hide the foot.
- Village: which outline has which face, the ends, the sides in the courts and the two small domes on the tower. The map says 16 floors for every house. The photos show about 12 for the long ones and 17 for the tower, and the models follow the photos.

## Not built

- The bus lanes of the Koroghlu hub with their blue wave roofs. The photos are from 2019, and the lanes run another way on today's map.
- A third stadium ramp in the south-west. Service roads of the map run where it would stand.
