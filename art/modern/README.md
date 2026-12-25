# Modern Baku

Eight known modern places of Baku, copied from photos. [Placements](places.json) · [Sources](SOURCES.md) · Pictures

Each file is one mesh in metres. Its front looks to −Y, z = 0 is the ground, the foot goes down to z = −3, and the middle is the middle of the map outline. The numbers come from `check.py`, which reads the finished GLB.

| File | Width × depth × height (m) | Triangles | Materials |
|---|---|---:|---:|
| [BakuCircus.glb](BakuCircus.glb) | 62.2 × 62.2 × 30.5 | 25,220 | 3 |
| [DenizMall.glb](DenizMall.glb) | 181.3 × 183.6 × 67.2 | 51,157 | 4 |
| [PortBakuTower1.glb](PortBakuTower1.glb) | 60.4 × 55.9 × 121.9 | 21,249 | 3 |
| [PortBakuTower2.glb](PortBakuTower2.glb) | 82.7 × 60.0 × 166.2 | 21,951 | 3 |
| [PortBakuMall.glb](PortBakuMall.glb) | 144.8 × 212.9 × 135.2 | 53,065 | 3 |
| [FourSeasons.glb](FourSeasons.glb) | 97.1 × 48.6 × 46.6 | 58,312 | 4 |
| [WhiteCityHotel.glb](WhiteCityHotel.glb) | 62.1 × 64.7 × 137.0 | 18,746 | 4 |
| [AbsheronHotel.glb](AbsheronHotel.glb) | 61.1 × 88.3 × 84.1 | 22,810 | 4 |

There are no shop, hotel or company names on them. The mall on the water says only dəniz, "sea".

Left out: the **Parliament** (one postage stamp was all we found) and the **Bulvar hotel** (one far photo and one close-up of a wall). Both stay plain map houses.

## Build, check, look

```sh
python3 sites.py
blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py -- BakuCircus
blender -b -t 4 --factory-startup --python-exit-code 1 -P check.py
blender -b -t 4 --factory-startup --python-exit-code 1 -P views.py -- SailPark
```

`sites.py` reads the map and writes `places.json`. `base.py` loads the kit of [../north](../north) and through it `../places/stone.py`. Each place has its own file; `portbaku.py` holds both office towers and `portmall.py` the mall with the homes. `views.py` also lays a render beside its photo in `target/compare/`, if the photo is in `target/heroes/modern/`.

`check.py` fails on more than 90,000 triangles or 4 materials, a foot that is not at −3 m, faces without area, more than 0.6 % of rays that meet the back of a face, an outline that is not filled, or a road centre line that runs into the model.

## Putting them in the city

- `replaces` in `places.json` names the map houses to take out. `PortBakuMall` takes out two: the mall and the homes. `WhiteCityHotel` takes out the hotel and the low house that touches it.
- `DenizMall` is 26 m wider than its outline, because the map draws only the star-shaped roof.
- `PortBakuTower1` stands inside map house 152991868 (its own low mall). That house is not modelled and has to stay.
- `PortBakuTower2` has an entrance hall that reaches 25 m past the outline.
- `FourSeasons` touches the edge of a service lane by its round tower. The middle of the lane is free.
- Not tried in Unreal, and not built into the city yet. The height of the ground under them was not measured.

## What is guessed

- **Circus**: rim 11.6 m and dome 25 m, both read from one photo. The back, the small hoods, the picture boards (only colours). The two low houses beside it are left as they are.
- **Mall on the water**: wing tips 35 m, dips 22 m and the tower 67 m, worked out from four photos. The sea side and the stairs.
- **Office tower 1**: 120 m is published. How far it leans, and its back.
- **Office tower 2**: the front edge is 165 m (167 is published). The back height and the depth of the hall.
- **Mall on the avenue and the homes**: the front, the steps and the floor height come from one street photo that fits the map to about two pixels. The tallest tower is 135 m, as published. The other two have 32 floors in a list, so their height is worked out. The back follows an architects' drawing and may differ from what was built. The west side, the yards, the shop windows and the terraces are guesses.
- **Hotel by the Old City**: heights (arcade 11 m, eaves 32 m, roof 36 m, tip 46 m) come from photos. The east side, the lower floors at the back and the second house's sides are guesses.
- **Hotel like a sail**: the curves are measured on one photo, with 130 m as the published height. The back, the lower slab behind it and the entrance hall. The hall follows a designer's picture.
- **Hotel by Government House**: the bay side comes from one far photo, the door side from one street photo. The slits in the stone, the roof seen from above and the low hall on the bay side are guesses.
