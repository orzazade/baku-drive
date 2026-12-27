# Fountains of Baku

41 pieces in one file, one mesh each: 22 for the known fountains (one is the colonnade on Fountains Square) and a set of 19 for all the others.

    nice blender -b --factory-startup --python-exit-code 1 -P fountains/build.py -- out=<folder>/Fountains.glb
    nice blender -b --factory-startup --python-exit-code 1 -P fountains/check.py -- <folder>/Fountains.glb

The build writes `pieces.json` (size, triangles, hit box), `places.json` and `ground.json` (from `places.py`). `water_top` in pieces.json is how high the water goes.
`masonry.py` makes stone and metal, `jets.py` the water, `stones.py` the pictures, `known.py` and `plain.py` the fountains, `view.py` the test pictures.

## Water, for the game's materials

| Material | What | Coordinates |
|---|---|---|
| `Water` | flat surface in the basin and in the bowls; normal picture of small ripples, 2 m wide | metres / 2 |
| `Jet` | water in the air, one layer, seen from both sides | UV0.v: time, 0 at the nozzle, 1 where it lands. UV0.u: metres round or across / 0.8, on curtains from an edge / 0.5 |
| `Foam` | white rings and strips where water lands, 1 to 2 cm above the surface | UV0.u round the ring in metres / 0.8, v from the inside to the outside |

- Second coordinate of `Jet`: x = the whole flight in **seconds**, y = a number 0 to 1 of its own for each jet. Move the picture by `v - time / UV1.x + UV1.y`: then every jet runs at the speed of real water, and no two beat together.
- Corner colour of `Jet` and `Foam` is no paint. It says how thick the water is: 1 at the nozzle, less where it breaks up, 0 at the edges of a sheet. Opacity = `smoothstep(1 - c, 1.35 - c, streaks)`, for `Foam` 1.7 in place of 1.35. The test pictures use that.
- `textures/streaks.png`: grey, 1024 x 1024, repeats both ways, threads run along v. It is not inside the .glb.
- Short white jets with air in them (`foamy` in jets.py) show only the falling skin: their v starts at 0.5.
- The basin has a floor 35 to 50 cm below the surface, so the water may be clear.
- Stone and metal: multiply the corner colour in, it holds the paint, the dirt and the shade.

## Which piece for which outline

The set. Measure the outline: long side L, short side S. Choose among Jet, Ring and Crown by the number of the object on the map, so that it stays the same.

| On the map | Piece | How |
|---|---|---|
| only a point, in a park or on a square | `Round5Jet`, `Round5Ring`, `Round5Crown`; every fourth one `Round3Jet` | as it is |
| only a point, on a pavement or tagged as drinking water | `DrinkingFountain` | front to the pavement |
| only a point, within 1.5 m of a wall | `WallFountain` | back to the wall |
| several points in a row or ring, less than 35 m apart | `DryJets` at each | as it is |
| round, under 2 m | `DrinkingFountain` | |
| round, 2 to 4 m | `Round3Jet`, `Round3Ring`, `Round3Crown` | stretch x and y by L/3 |
| round, 4 to 7 m | `Round5...` | L/5 |
| round, 7 to 12 m | `Round9...` | L/9 |
| round, 12 to 19 m | `Round15...` | L/15 |
| round, 19 to 27 m | `SevenBeautiesFountain` | L/22.5 |
| round or odd, over 27 m | water and kerb of the map, `Round15Crown` in the middle | |
| L over 1.8 S, S 3 to 6 m | `LongEnd`, n times `LongMid`, `LongEnd` | S/4.4 across; n = round((L - 4)/4), the rest by stretching along x |
| L over 1.8 S, S 6 to 12 m | `LongWideEnd`, n times `LongWideMid`, `LongWideEnd` | S/8.4 across |
| L under 1.8 S, with corners | two `LongEnd` (S under 6 m) or two `LongWideEnd` | as above |

Stretch only x and y, never z. The run lies along x, a piece of 4 m reaches from -2 to +2. An end starts at x = 0 and closes at +2; turn it by 180 degrees for the other side.
An outline whose middle lies within 15 m of a place in places.json is done already; so are the points there.

## The known ones

| Piece | Where | Notes |
|---|---|---|
| `MushroomFountain`, `SquareColonnade` | Fountains Square | the same place and turn for both |
| `StepFountain` | Fountains Square | eight stone hippos on the side to the north-east |
| `BallsFountain` | Fountains Square | the girl on the bench is with the statues |
| `SunkBasinWide`, `SunkBasinNarrow` | the twelve basins south of the square, 10.9 x 4.4 and 10.9 x 3.2 m | on the photo level with the lawn; here the kerb stands 16 cm and the water 4 cm above it, so the ground needs no hole |
| `WhiteBowlsFountain` | Flowers park | |
| `PhilharmonicFountain` | Governor's garden, -889 -606 | the pool of 2.6 m at -819 -434 is another one: |
| `PalacePool` | court of the Shirvanshahs' palace | |
| `GateFountain`, `OldCityWell` | by the wall of the Old City, and inside it | the well stands with its back to a house wall |
| `GarlandFountain` | Nizami Street, Art Museum | |
| `DandelionFountain`, `SwansFountain`, `MusicFountain`, `SevenBeautiesFountain` | seaside boulevard | |
| `KhaganiFountain` | Khagani garden, -177 176: a garden in town, not the boulevard | |
| `PagodaFountain` | Central Bank, three in a row | |
| `TierFountain`, `MarblePool` | Academy park, Dede Gorgud park | |
| `GlobeFountain` | tulip park, 36 m | |
| `ParkLake` | Heydar Aliyev park, 148 x 46 m | outline of the map; no photo, the jets are a guess |

`"sure": "likely"` in places.json: the fountain is real, the spot is the nearest one on the map that fits the photo, or its turn is a guess. Look at these first when something stands wrong.

## Colour of the rims, photo and test picture

Average of a patch of the outer wall or edge, red green blue of 255. The light of the test pictures is bluer than the photos, so ours stay a little colder there.

| Piece | Photo | Ours |
|---|---|---|
| `MushroomFountain` | 176 156 148 | 178 174 170 |
| `WhiteBowlsFountain` | 174 152 126 | 165 146 124 |
| `PhilharmonicFountain` | 204 193 165 | 176 175 168 |
| `WallFountain` | 219 201 171 | 182 166 141 |
| `DandelionFountain` | 170 180 180 | 134 149 156 |

## What still differs from the photos

- The shade in the corners runs far over the large front plate of the `WallFountain`, until the game evens it out (ROUND2.md).
- Real water throws single drops and mist; here a sheet ends at its edge. Seen closer than 5 m the balls of the `DandelionFountain` look like lace, not like fog.
- The boys of the `PhilharmonicFountain` have the right pose and size, not the right faces. The bronze of the `KhaganiFountain` is only a rough group: no close photo of it was used.
- The carved pattern on the bowls of the `GateFountain` is only ribs.
- `MusicFountain` is as a photo of 2011 shows it. `SevenBeautiesFountain` has run since 2018 and no photo of it was found: its size is from the map, its jets are like those of 2011 next to it.
- Left out: the `Seven Beauties` bronze of 1987 (photo, but no place found), the carved wall fountain of the Old City (no place on the map), pools of the Heydar Aliyev Center (in its model).
