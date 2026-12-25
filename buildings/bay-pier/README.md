# The old pier in Baku Bay, with the white house on its end

The long pier off the Park Bulvar mall as it stood in **winter 2023/24** (photographs of January 2023 and February 2024). Made from code.

**What really stands there.** The round end is not an empty platform. Since 2016 at the latest a white house with three glass floors and a room on the roof stands on it, about 69 m wide and 30 m
above the water. OpenStreetMap's `building=government` on way 793956927 is therefore a building and not a wrong tag; its line is that of the raised floor round the house. OpenStreetMap also has the pier (way 25359784)
and the head it stands on (way 220425433).

- **Old pier**, 392 m long and 21 m wide: concrete deck, tall pale sheets along both sides, groups of short piles with open water between them. Near the shore lamps, a rail, a grey fence, cabins and a lower
  landing stage for boats. Farther out containers, heaps and a mast: a building yard, not a walk. In no photograph are there visitors behind the first 130 m.
- **Head**, 150 m long: a wall of rusty steel sheet piles round sand, with steel tubes, a rusty container and rubble lying about.
- **House**: no photograph shows it in use. It is neither a ruin nor open: finished outside, the ground round it is not.

`shape.py` is the place as numbers, `pier.py` builds it, `textures.py` the pictures, `view.py` the eyes for the test pictures, `check.py` the proof, `lines.json` the outer lines it holds. Shared code is in
`../kit`. Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB | Build |
| --- | --- | --- | --- | --- |
| `BayPier.glb` | 112,849 | 8 | 10.5 | 8 s, 0.45 GB |
| `BayPierHit.glb` | 388 | | 0.03 | closed bodies: deck, landing stage, head, floor, house, room on the roof; under the deck it is closed, no boat fits through |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/baku/BayPier.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/baku/BayPier.glb hit=/tmp/baku/BayPierHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/baku/BayPier.glb /tmp/pictures hill19 hill23 hill24 walk walkwest deck house back above sky=<some .hdr>
```

## Place

- Zero is 40.3652 N, 49.8522 E, the middle of the round end. **Height zero is the water.**
- **The landward end is at +y** (x 0, y 519), the head round zero. +y points to compass 336.1 (north-north-west), +x to compass 66.1. So the model is turned 23.9 degrees against the clock from "y is north".
- In metres of the model: east = 0.9143 x - 0.4051 y, north = 0.4051 x + 0.9143 y.
- It is not in `first-outlines.json`.

## How the sizes were found

| What | Size | From |
| --- | --- | --- |
| Landing stage | 31 to 109 m from the shore, 2.55 m high | line from OpenStreetMap, which draws it as part of the deck; the photograph of 2019 shows it lower |
| Line of pier and head | corners of the map | OpenStreetMap. The photograph of 2019, solved for the camera, puts three far corners within 6 picture points of 3840, about 2 m |
| Steel wall above the water | 5.3 m | 4.3 m in 2019; the Caspian has since fallen. The piles of the old pier show 1.0 to 1.3 m more in 2023. ESTIMATED to 0.5 m |
| Deck of the old pier | 4.8 m, its edge 5.45 m | the same two photographs, to 0.5 m |
| House, wide as seen from the hill | 68.6 m | photograph of 2019, measured |
| White floors | undersides at 10.5, 16.8 and 23.3 m, 1.8 to 2 m thick | photograph of 2019 |
| Roof, room on it | 25.3 m, 30.2 m | photograph of 2019 |
| Hollow in the front, wing to the right | wing about 20 m before the glass in the middle | how much lower it lies in a picture from above, 2019, 2023 and 2024 |

All known photographs of the house are taken from the west and south-west (old town and hill). **Its back, towards the open sea and the port, is guessed**: the same floors on a smooth round line.

If the game keeps the higher water of 2019, sink the model by about 1.1 m.

## What the map needs

- Replaces ways **793956927**, **25359784** and **220425433**, and the path 778101587 on them.
- Water all round, at height zero. The model goes down to 4 m under it. No land, no quay stands against it but the seafront at +y.
- Seafront at the landward end: walk and lawn end at the sea wall between about (-14, 517) and (14, 525). Pale smooth slabs along the water, then grey paving stones, lawn with trees in rows. White stone balustrade with steel
  rails; it stops at the pier.
- Free room: nothing belongs on the pier but what is in the model. The big blue and white ferry that lies at the landing stage (x -20, y 400 to 450) in every photograph of 2019 to 2024 is a ship and not in the model.
- 360 m west-south-west of the head a small float with a white metal flower stands in the water (way 318929881, 40.3635 N, 49.8486 E). It is not in this model.

Ground heights, metres above the water:

| x, y | Height | How known |
| --- | --- | --- |
| 0, 517 (deck at the shore) | 4.8 | photograph 2019 and 2023, to 0.5 m |
| 0, 530 (seafront walk) | 4.8 | photograph 2019: the walk and the deck are level |
| -30, 512 and 30, 530 (seafront walk) | 4.8 | photograph 2019 |
| 0, 300 (deck) | 4.8 | photograph 2023 |
| -17, 440 (landing stage) | 2.5 | photograph 2019, to 0.5 m |
| 0, 100 (sand on the head) | 4.95 | guessed from the edge of the steel wall |
| 30, 60 (sand behind the house) | 4.95 | guessed |
| 0, 0 (floor of the house) | 6.35 | photograph 2019, to 0.5 m |

## What differs from the photographs

- The back of the house is guessed, see above. The bars between the panes are too small to count from 1.9 km; they stand 1.55 m apart.
- The photograph of 2019 shows the steel bright orange, but its colours are pushed. The model follows February 2024: dull red-brown.
- Containers stand as in February 2024; signs on cabins are left out. Heaps are placed freely.
- The lamps have two arms as on the pier near the flag square; on the old pier only the thin posts are clear.
