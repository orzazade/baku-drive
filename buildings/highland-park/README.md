# highland-park: the viewing terrace of Highland Park (Dağüstü park)

    B="flock /tmp/baku-build.lock nice blender -b --factory-startup --python-exit-code 1 -P"
    $B highland-park/build.py -- out=<dir>/HighlandPark.glb                                  # also writes HighlandParkHit.glb beside it
    $B highland-park/check.py -- <dir>/HighlandPark.glb hit=<dir>/HighlandParkHit.glb        # must end with 0
    python3 highland-park/ground.py                                                          # writes ground.json, places.json, floors.json
    flock /tmp/baku-heavy.lock nice blender -b --factory-startup -P highland-park/view.py -- <dir>/HighlandPark.glb <out> grey white stairs sky=/tmp/baku-ref/day.hdr

One model, because the place stands only once and every part hangs on the next. It shows the park as it was rebuilt in 2012 and opened again in May 2013, with the bronze as dark as in 2022.
`shape.py` all measures, `parts.py` railings, lamps, benches, steps, `terrace.py` where they go, `cafe.py` the cafe, `hull.py` the hull, `textures.py` the pictures.

## Is it the right place?

The terrace of the photographs does not lie at 40.35602, 49.83008. That spot is the wooded strip between the road and the walks below the Eternal Flame, 65 m south of the paving. OpenStreetMap has the edge of the terrace (wall 626399388), the stairs (220886585) and the cafe (1082409253) further north, and the photographs with a place in their file (40.3576, 49.8302) were taken there. Flame Towers, television tower and Eternal Flame stand in the photographs where they must stand from there.
For the strip itself `ground.json` has a lawn with olives, pines and cypresses, as seen from the roof of the cafe.

## Place

| | |
|---|---|
| Zero of the model | head of the big stairs, middle of the top step, on the paving |
| In the map of the game | x **-1050.0**, y **-1377.0** (40.3575993, 49.8301371) |
| Turn | **-165.3** degrees against the clock from east to +x; the front (-y) looks to compass 345.3, down the stairs to the city |
| Height | about **66 m** over the sea (SRTM, 30 m cells, good to some metres). The south end of the paving has to meet the walk from the road |
| Outer lines | x -31.4 to 36.9, y -108.2 to 118.7, z -23.1 to 8.1 |

## How high each part lies, from the zero of the model

`floors.json` has the outline of each floor in degrees with its height (`up`; `down_to` for a flight). The ground of the map must stay under these floors, and meet them at the edges.

| Part | Height |
|---|---|
| Terrace, white and grey paving | 0 |
| Platform on the west side, three steps up | +0.45 |
| Floor of the cafe, its roof terrace, top of the pergola | +0.45, +4.85, +8.1 |
| Paths and court at the foot of the terrace wall, east and west | -4.05 |
| First wide landing (three flights of 14 steps down) | -6.30 |
| Second wide landing (two flights of 14) | -10.50 |
| Foot of the big stairs (six flights of 10) | -19.50 |
| Earth in the planted strips beside the first stairs | -4.6, -5.2, -5.9 |
| Foot of the terrace walls | -9.6; all other walls 3 m and more under their own floor |

130 steps of 15 cm, 37 cm deep, 8 m wide between the side walls.

## What the map must leave out

- the building 1082409253 (the cafe is part of the model);
- the wall 626399388 from 40.35668, 49.83067 to its north end;
- the steps 220886585, 626032963, 626033354, 626033791, 626033792;
- the walk 32720414 north of 40.35661: it runs over the terrace. Its low walls and hedges would stand on the paving. South of that point, and all along 1070736930, nothing changes.

The low walls 626399388 further south and the steps 626033790 with the bridge to the court of the waterfall are not in the model.

## What stands there

- Terrace 113 m long, 27 m wide in its grey part, 45 m in its white part. White: polished marble slabs 90 x 45 cm. Grey: slabs 60 x 30 cm in fields of 3.6 x 2.7 m, pale bands 30 cm wide between them, all at 45 degrees to the edge.
- Railing 1.05 m high, turned balusters every 25 cm, piers with sunk fields. The east edge has three corners that jut out, as on the map.
- Seven lamps on the terrace, two on each wide landing: marble pier, bronze foot with leaves, eight-sided shaft, ring with four globes and a fifth on top, 7.3 m (the photographs give 6.5 to 7.4 m). `Globe` is a material of its own with its own light, for the night.
- Fifteen benches (four with backs along the west railing), litter bins, two curved stairs on the west side with a platform between them.
- Cafe with a portico of square columns, glass rooms, tables, a roof terrace behind glass and a white pergola.
- No coin telescopes: none of the photographs shows one, so there are none.

Around it, in `ground.json`: the walk from the road, the court at the curved stairs, the walk to the waterfall, the foot of the stairs, five lawns, 276 plants. Hedges in the planted strips have `up`. The pines on the second landing stand in beds of the model.

## The hull

2,988 triangles. Stairs are ramps through the front edges of the steps, so a walker goes up and down without a jump. Railings and side walls are closed blocks half a metre thick, 95 cm and higher. The roof of the cafe has no way up. Pergola, tables and bins are left out.

## Colours, measured

Mean of the same kind of spot, red/green/blue 0 to 255. The photographs of 2013 are bright, those of 2022 darker; the paint lies between them.

| Spot | Photograph | Made |
|---|---|---|
| grey slabs in the sun | 175/177/179 (2013), 148/152/162 (2022) | 165/171/192 |
| pale bands in the sun | 198/197/196 | 197/199/215 |
| white marble floor in the sun | 222/222/220 | 250/247/252 |
| side wall of the stairs in the sun | 243/242/240 | 196/185/175 |
| fronts of the steps | 158/150/136 | 116/113/113 |
| terrace wall in the shade | 188/172/148 (cloudy day) | 122/117/116 |

The blue comes from the sky of the test pictures. Marble in the textures: about .64/.58/.47 (linear), grey slabs .20, bands .34.

## What still differs from the photographs

- Steps: in the photograph they are warmer and lighter, light comes back from the white landing in front of them.
- White floor: brighter than in the photographs in full sun, with less of the mirror that photograph 19950 shows.
- West railing: the photograph has a wider solid pier at the front corner of the platform.
- Lamps: the bowl under the ring is richer in the real ones.
- Glass of the railings and the roof room is closed (the game has no see-through glass), the real one is clear.
- Cafe: the pergola starts a little nearer to the north front; no lamps on the columns.
- Railing of the east corner: the photograph of 2022 shows three benches there, here are two.

## Guessed

- The lower half of the big stairs, from the second landing down: the map gives line and end, the height map the drop. Flights, landings, walls are guessed like the upper half.
- How the second landing is laid out: beds with pines are seen from above, their size is not.
- Curved stairs on the west side: head, foot and railing are seen, the bend is made of two straight flights each.
- East side stairs and the door in the wall under the terrace: the map ends its steps under the edge; people reach a hall there. The door itself was in no photograph.
- South end of the terrace: only seen from 100 m away. The railing leaves 11 m open for the walk.
- Back of the cafe, its south end, number of tables. Which tree stands where; kinds and rows are from photographs.

## Checks

Run on a Linux laptop on 26 December 2026: 581,736 triangles, 9 materials, 31.7 MB, built in about 40 s, a second build is the same file byte for byte. `ALL GOOD`, exit 0: 0 open edges of 19,683, 0 of 55,238 looks into a hole, 0 of 120,000 spots doubled, railing within 0.19 m and cafe within 0.14 m of the map, foot of the stairs 0.81 m from the end on the map. Hull: highest jump on any stairs 3 cm, 0 of 2,176 looks go through a railing.
With `spoil=gap` (a piece of railing taken away in memory) it says `FAIL hull: a walker is stopped at the railings, 148 of 2176 looks go through`, exit 1; with `spoil=step` (one flight 40 cm too high) `FAIL hull: the floor lies where one sees it`, exit 1.
