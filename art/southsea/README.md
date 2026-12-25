# The south shore of Baku

Seven known places between the flag and the swimming palace, and the TV tower on the hill, copied from photos. [Placements](places.json) · [Ground and lamps](things.json) · [Sources](SOURCES.md) · Pictures

Each file is one mesh in metres. Its front looks to −Y, z = 0 is the ground before the front, the foot goes down to z = −3, and the middle is the middle of the map outline. The numbers come from `check.py`, which reads the finished GLB.

| File | Width × depth × height (m) | Triangles | Materials |
|---|---|---:|---:|
| [FlagPole.glb](FlagPole.glb) | 240.4 × 309.0 × 220.6 | 37,294 | 4 |
| [CrystalHall.glb](CrystalHall.glb) | 168.6 × 207.4 × 25.5 | 25,950 | 2 |
| [TvTower.glb](TvTower.glb) | 61.8 × 47.9 × 310.0 | 18,188 | 4 |
| [AquaticsCentre.glb](AquaticsCentre.glb) | 189.4 × 126.4 × 36.0 | 13,932 | 3 |
| [StoneMuseum.glb](StoneMuseum.glb) | 47.3 × 43.5 × 24.6 | 4,462 | 4 |
| [HarbourHall.glb](HarbourHall.glb) (stands twice) | 22.9 × 49.7 × 18.2 | 11,416 | 3 |
| [HarbourHouse.glb](HarbourHouse.glb) | 20.7 × 34.2 × 13.4 | 5,656 | 3 |
| [SquareLamp.glb](SquareLamp.glb) | 6.3 × 0.5 × 11.1 | 236 | 2 |

The only words are the name of the square on its wall. Left out: the **Baku Media Center**, no photo of its outside was found. It stays a plain map house.

## Build, check, look

```sh
./run.zsh FlagPole              # build, places.json, check, pictures; VIEWS="FlagHill" picks the pictures
python3 things.py               # things.json
```

`sites.py` reads the map and writes `places.json`. `base.py` loads the kit of [../north](../north) and through it `../places/stone.py`. `harbour.py` holds the museum and the halls. `views.py` also lays a render beside its photo in `target/compare/`, if the photo is in `target/heroes/southsea/`.

`check.py` fails on more than 90,000 triangles or 4 materials, a foot that is not at −3 m, faces without area, more than 0.6 % of rays that meet the back of a face, an outline that is not filled, or a road centre line of the map (`sites.roads()`) that runs into the model.

## Putting them in the city

- **The flag square is a hill of stone, not a flat square.** Its top is 19.4 m over the ground at the great stairs. The map calls it one house (way 152301644), and the height data has a natural hill in the middle, up to 22 m higher than the ground at the stairs: it has to be dug away inside the outline. The hill side in the west is some 10 m higher than the front, so only the upper wall shows there, as in the photos.
- **Way 249204942**, a service road, really climbs into the flag square from the north-west. The model has the upper part of that ramp, cut into the upper wall. The road has to end at the outline, or it runs into the lower wall. `check.py` leaves it out on purpose.
- `FlagPole` also takes out the two glass lifts, ways 249237684 and 249237683.
- `TvTower` takes out its low house and the eight `building:part` ways. It stands on a slope: its front (115°) was chosen because the ground there is as high as in the middle. On the north side the ground is about 18 m lower, so the wall below the model has to be closed there.
- `CrystalHall`: way 249204039, a low house, touches the south end and goes some metres under the crystals. That is so in reality too; it can stay.
- `HarbourHallWest` and `HarbourHallEast` share one file (`model` in `places.json`).
- `StoneMuseum` has the old turbine on its stone wall 7.6 m before the front, outside the outline. Only footpaths are there.
- `things.json`: paved ground round the places (`plaza`) and 65 lamps of the kind `SquareLamp`.
- Not tried in Unreal, and not built into the city yet.

## What is guessed

- **Flag square**: the heights of the walls (6.2, 11.0 and 19.4 m) come from photos and may be off by 2 m. The flag flies to the north-east. The lifts are half guess: a photo of 2012 and one of 2024 show different ones, the model has both parts. The names on the gold map and the words of the anthem are only bars.
- **Crystal Hall**: 34 crystals, counted from their width. How far the valleys go in, the doors and the hatches on the roof. The blue lights are left out.
- **TV tower**: all heights are read from photos against 310 m, good to about 3 m. The round house at the foot comes from one photo; its doors and the low house beside it are guesses.
- **Aquatics Centre**: the roof line is read from one photo, the height (30 m at the edge, 36 m on top) from people before the stairs. That the stairs stand on both long sides at the same place. The thin south end seen from above.
- **Stone Museum**: front and east side from one photo; the back and the west side.
- **Harbour halls**: the front to the water and one long side from two photos; the back gable is a copy of the front. Heights were scaled from the width on the map.
- **Lamps**: the kind is from photos, every place is a guess.
