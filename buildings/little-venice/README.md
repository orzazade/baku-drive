# Little Venice (Kiçik Venesiya), Seaside Boulevard

Folder `little-venice/`, model `LittleVenice`: the basin with its islands, quay walls, bridges, two restaurants and boats. Everything is made by code, no photo in it.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/LittleVenice.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/LittleVenice.glb hit=<dir>/LittleVeniceHit.glb
    blender -b --factory-startup -P view.py -- <dir>/LittleVenice.glb <pictures> arcade lion rings canal tunnel top ... sky=<some .hdr>

`build.py` also takes `gpu=OPTIX` and names of parts for trials (basin bridges north middle ceilings kiosk lamps terrace boats pier). `shape.py` holds the measures, `place.py` the place itself.
The stone picture is its own (`textures.py`), paving and windows are those of `city-hall/textures/`. `blender -b -P ground.py` writes `ground.json`.

| | |
| --- | --- |
| Files | `LittleVenice.glb` (54.1 MB), `LittleVeniceHit.glb` (what cars bump into, 1,772 triangles) |
| Size | 903,239 triangles, 8 materials, 8 pictures of at most 2048 pixels |
| Test | `check.py` ends with 0; without the bridges it ends with 1 |

## Round 2: small stones, green beds, the ground round it

- **Stones.** Bridges, stairs and the stone ring had rows of 40 cm with blocks up to 2.3 m. Counted on the photographs: nine rows of 32 cm between kerb and cap. Now nine rows, blocks of 42 to 95 cm, flat faces,
  hair joints, a groove 3 cm high and 2.6 cm deep between the rows, a smooth band round every arch. The stone is blotched, lighter and browner patches a hand to a forearm wide.
- **Colour**, 0 to 255. Sunlit wall: photo of December 2019 197 / 186 / 176, our picture 191 / 183 / 178, colour of the stone in the file, linear, .56 / .48 / .39 times a picture of .90. Steps in the shade of the picture 166 / 160 / 158;
  the photo has them in the sun, 201 / 184 / 165. Shaded wall in the photo 163 / 152 / 142, ours is bluer in our test sky and was not matched.
- **Beds.** All six are full of low wild shrubs, red, pink and white flowers at the kerbs of the two northern-middle ones.
- **`ground.json`**: paths east and south, the tarred court in the north, 14 lawns and one round flower bed, 162 trees. Trees on beds, lawns and terraces of the islands carry `up` (12 cm, 6 cm, 0): they stand on ground of the model.
  White poplars and willows are written as `tree`. The basin is not in any area: no paving may cover the hole.

## The hole and the water: please read

**The water is not in the model.** The map has to do two things.

1. **Cut the ground away inside this line** (outer edge of the kerb, model metres, against the clock) and put nothing there above **-1.1**. A hole 1.5 to 3 m deep is good. Islands, beds and the floor are in the model.

       (-32.5, -79.2) (16.7, -86.6) (42.2, 82.7) (12.6, 86.3) (10.0, 85.0) (7.8, 81.9) (6.5, 80.3)
       (-10.6, 80.1) (-34.1, 49.8) (-42.3, 39.2) (-28.0, 29.1) (-26.9, 31.3) (-26.8, 34.9) (-15.5, 33.2)

2. **Lay one flat sheet of water at -0.15** over the same area. It may run through islands, houses and bridges: they hide it.

With the anchor at -24.3 the water is at **-24.45** in the game, 4.5 m above the sea (-29.0). The real basin is closed and does not touch the sea; photographs show its water a hand below the paving. So do not use the sea's height here.
The floor is painted pale green-blue at -1.0. Colour of the water in photographs of 2019, linear: red/green 0.57, blue/green 0.93, green about 0.25. Calm, small ripples.

## Proof of round 2

`check.py` ends with 0. On the way it failed twice for real: where the grooves of two walls met at a corner one looked through, and in the white gate two faces had always overlapped by 1 cm. Both are closed.

## Which year

Autumn 2019, with January 2020 for the whole view: the newest photographs that were free to use. If the place was changed later, this model does not show it.
Left out: names of restaurants, menus, flags, posters, tickets, brands on the umbrellas.

## What stands here

- The basin, 49 by 170 m, 1 m deep, with a kerb of pale stone 24 cm high.
- Three paved islands, two with lawn, six flower beds with a kerb.
- Seven stone bridges, deck at 3.2 m, stairs with steel rails. The two long ones have two arches and a lion's head. One bridge has a white pointed arcade with teeth.
- A stone ring over the western canal, an iron bridge with a wooden deck in the north-west.
- The north restaurant: two floors of glass, a wide flat roof, seven columns that end in open stone rings.
- The middle restaurant: white, two floors, a white gate to the south.
- A terrace with tables and white umbrellas, a small kiosk, lamps with a white cone, a wooden landing, ten boats.

## Place

Zero is the paving of the islands. The first guess of the place is right: 40.3611261, 49.8357666, turn 0, so x is east and y north. The whole place stands 8.58 degrees askew to the map, as in OSM; that is already in the model. Do not turn it again.

Heights above zero in m, from photographs: kerb 0.24, decks 3.2, band between the floors 4.35, underside of the roofs 8.9, top 10.0. Scaled from people and steps, so they may be 0.3 m off.

## What the map needs within 60 m

- Replaces OSM ways 356483868 (water), 356483869 to 356483873, 356483875 to 356483879, 360220317 (islands, beds), 360220302 and 360220304 (houses), the bridges 360220228, 360220246, 360220251, 360220256, 626031455, 626031456, 626037182, 626036777 and all steps and paths inside the basin.
- Two flights of the long bridges stand **outside** the basin on its east side: keep x 24 to 40, y -50 to -20 and y 32 to 53 flat and empty close to the kerb. The iron bridge lands in the north-west at about (-22, 64); the landing's gangway in the north at about (18, 86).
- Paving of light grey slabs, 4 to 6 m wide, all round the kerb: footways 360220295 (east), 307736038 (south), 307736037 (north).
- Lawns: 360220385 (north-west), 360220218 (west, up to the Carpet Museum), 360220319, 360220321, 360220323, 360220327 and 360220313 (a row on the east), 360220326, 360220315 and 360220311 (further east), 360220309 and 360220343 (south), 360220329 and 360220331 (north).
- A round flower bed with a path about it at (52, 86).
- Benches and dark lamp posts on the eastern path; low clipped bushes behind it.

**Trees make this place, and none is in the model: `ground.json` plants them** (since round 2; this list is what it was made from). They stand on the islands and beds, close to the water. Places are read from photographs, good to about 3 m; the number on each island is about right. All ground for them is at 0.0 (soil and lawn of the model).

| Where | x, y | What |
| --- | --- | --- |
| Bed, south | (9, -70) (11, -64) | two slim poplars, 10 m, over low wide bushes |
| Bed, north of it | (13, -45) (14, -41) (17, -28) (18, -24) (15, -23) | white-barked poplars, 12 to 14 m; ground cover below |
| Bed at the terrace | (16, -13) (18, -11) (20, -8) (18, -6) | poplars and leaning olives, 6 to 12 m; low hedge plants |
| Bed at the middle restaurant | (19, 5) (22, 10) (23, 16) | olives, 5 to 6 m, over bushes |
| Bed, south of the north bridge | (24, 34) | round bushes 2 to 3 m, no tall tree |
| Bed, north of that bridge | (27, 55) (29, 63) | not seen well; guessed as bushes with two small trees |
| Lawn in the south | (-21, -70) (-15, -72) (-8, -73) (-20, -60) (-12, -62) (-5, -66) (-17, -52) (-8, -53) (0, -58) | pines 10 to 12 m and grey olives 5 to 7 m, close together |
| Lawn in the west | (-16, 54) (-21, 49) (-20, 44) | one willow 8 m, two or three small trees |
| Terrace, by the white gate | (-12, -12) (6, -15) | two small trees in square holes of the paving |
| Beside the bridge with the arcade | (6, 28) | a tree 8 m tall in a square hole |
| Outside, east and south-east, 1 to 3 m from the kerb | every 5 to 7 m from (21, -76) to (28, -50), and from (31, -18) to (36, 25) | willows and olives 4 to 7 m |
| Outside, west | on the lawn, from 3 m behind the kerb | pines and older trees, 8 to 12 m |

Ground just outside the kerb. All are guessed as flat; the photographs show no slope along the kerb, only the exact number is not known.

| x, y | Height |
| --- | --- |
| -33, -80 | 0.0 |
| -25, -20 | 0.0 |
| -16, 30 | 0.0 |
| -43, 39 | 0.0 |
| -24, 63 (iron bridge) | 0.0 |
| 12, 87 (landing) | 0.0 |
| 43, 83 | 0.0 |
| 39, 42 (stairs) | 0.0 |
| 27, -35 (stairs) | 0.0 |
| 17, -87 | 0.0 |

If the ground of the map is not flat here, please make it flat at zero to 3 m outside the kerb. Walls go down to -3.2.

## Colours

Averages in linear light, red/green and blue/green:

| | Photographs 2019 | Model |
| --- | --- | --- |
| Pale stone of bridges and kerbs | 1.09 to 1.17, 0.82 to 0.90 | 1.10, 0.83 to 0.88 |
| Warm stone of the houses | 1.23, 0.66 | 1.21, 0.73 |
| Water (only in the test pictures) | 0.57, 0.93 | 0.48, 0.93 |

## What differs from the photographs

- The carving in the seven rings is a free drawing of the real one, the same in all seven, turned a little.
- Back rooms, kitchen doors and the roofs of the houses are guessed from one view from above.
- Boats: one kind, ten of them. The number and the places change every day in reality.
- The game has no poplar and no willow: `tree` stands for both. The barrels of the arches have small mosaic tiles in reality, here they are plain. A strip of low hedge between the north restaurant and the western canal is paving here.
- The canal floor is plain; a photograph of 2013 shows a painted sea animal on it.
