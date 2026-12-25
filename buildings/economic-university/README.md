# State University of Economics, main house (UNEC, İstiqlaliyyət küçəsi 6)

Folder `economic-university/`, model `EconomicUniversity`: the former Real School in Istiglaliyyat street. Everything is made by code, no photo in it.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/EconomicUniversity.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/EconomicUniversity.glb hit=<dir>/EconomicUniversityHit.glb
    blender -b --factory-startup -P view.py -- <dir>/EconomicUniversity.glb <pictures> A B C D ... sky=<some .hdr>

`build.py` also takes `gpu=OPTIX` and names of parts for trials (mid wings sides court lines head tops roofs). `shape.py` holds the measures, `house.py` the house.
The stone, paving and window pictures are those of `city-hall/textures/`.

| | |
| --- | --- |
| Files | `EconomicUniversity.glb` (41.5 MB), `EconomicUniversityHit.glb` (what cars bump into, 324 triangles) |
| Size | about 621,000 triangles, 6 materials, 8 pictures of at most 2048 pixels |
| Test | `check.py` ends with 0; without the side walls it ends with 1 |

## Which year

The front as in January 2014, the newest photograph that shows all of it, with the door, the balcony and the lights of September 2018, the newest photograph with a date.
Left out: the gold name boards beside the door, the number plate and the police plate. The name of the university in raised letters stays; it is part of the wall.

## What stands here

- Three high floors of yellow-grey limestone on a cellar. Rough blocks below, long rough courses on the main floor, smooth stone with flat pillars above. Ledges between the floors, stone balusters and round dormers over the cornice.
- The middle, 22.5 m wide, stands 5 m before the wings: a carved door with a balcony, five tall round windows over it, a cornice of its own and two eight-sided drums with ribbed zinc domes and needles.
- At the ends of the wings coupled pillars, a carved field with a vase and leaves, and a round gable with a shield.
- On the left side, to the lane, a door with a stone roof; the cellar windows there are taller because the ground is lower.
- Air conditioners, rain pipes, black flood lights on the ledges and the street clock at the corner of the middle, as in the photographs.

## Place

Zero is the threshold of the door. The place, turn and front of the first guess are right: 40.36761792, 49.83228657, turn 136.9. The outline follows OSM way 152110144 within 0.3 m; the photographs agree.

**Please check the height.** The first guess puts this house 3.1 m above the Institute of Manuscripts. In the photograph of the lane between them (2011) both stand on one paving, and that gives **2.1 to 2.2 m**.

Heights above zero in m, from the photographs: ledges 6.1 and 11.0, cornice of the wings 17.1, rail of the wings 18.2, cornice of the middle 19.6, its rail 21.0, needles of the domes 34.2.

## Colours

Light sent back, averaged in linear light. Stone in the photograph of 2011: red to green 1.05, blue to green 0.80. In that of 2014, which is far too yellow: 1.16 to 1.28 and 0.55. In the test pictures: 1.10 and 0.87 under a blue sky.
The gables and the top rail are newer stone and yellower. Below ledges and at the foot the stone is darker. Windows are dark; a few have curtains or blinds.

## What the map needs within 60 m

Metres of the model: x to the right of the front, y to the back; +y is compass 137.

- Replaces OSM way 152110144. Neighbours: 152110154 close behind, 153876698 (city hall) to the right, 153876684 (Institute of Manuscripts) to the left.
- Free room: 1.2 m round the walls for ledges, balcony, steps and clock.
- Before the front: smooth grey pavement from the wall to a kerb at about y -50; the middle of Istiglaliyyat street is at y -57. The pavement runs through (-65, -35), (-28, -44), (5, -47), (27, -44), (42, -35), (69, -19).
- Beds with clipped hedges about 1 m high along the kerb, open before the door (photograph 2014, to 2 m). Low bushes and street trees, 6 to 8 m, before both wings; none before the middle.
- Black lamps with two arms and white globes along the kerb, a zebra crossing before the right wing.
- Left side, the lane to the old wall: grey slabs, four flights of two or three low steps going up to the back, black lantern lamps, benches along the walls, and a white obelisk on a red-brown granite block with a chain round it (photograph 2011).
- Service ways 1136381877 and 1136381878 lead to the yard.

Ground at the walls, above the threshold of the door:

| x, y | Height | How known |
| --- | --- | --- |
| 0, -41 (door) | 0.0 | photographs |
| 14, -36 (begin of the right wing) | 0.45 | measured, old postcard |
| 25, -33 | 0.5 | measured, old postcard |
| 42, -28 (right front corner) | 0.5 | measured to 0.2, old postcard |
| -30, -36 (left wing) | -1.0 | between two measured points |
| -61, -29 (left front corner) | -2.0 | measured, photograph of the lane, 2011 |
| -60, -20 (lane) | -1.5 | measured to 0.3, same photograph |
| -58, -10 (door to the lane) | -0.5 | measured to 0.3, same photograph |
| -40, 38 (back) | 0.5 | guessed |
| 45, 15 (right side) | 0.8 | guessed |

The walls go down to -5.5, so lower ground shows wall and no gap.

## What differs from the photographs

- Guessed, because no photograph shows them: the yards, the back, the flat part of the roofs, the chimneys.
- The carving follows the photographs in layout, not leaf by leaf. The vase fields on both ends are the same drawing.
- Which window has an air conditioner is by chance, except on the middle.
- The left end of the front stands behind trees in all photographs; it is built like the right end.
