# State Flag Square with the flag pole

The square on the point of Bayil with the pole that was put up in 2024 and the flag of November 2025, as it stood in **September 2026** (newest free photograph of pole, foot and wall). Made from code. No
cranes, no fences: in the photographs of 2023 and 2024 the square was a building site, here it is finished.

`shape.py` is the place as numbers, `square.py` the hill with its walls, stairs, ramp, entrance houses and letters, `pole.py` the pole, the marble foot, the flag and the light masts, `textures.py` the pictures,
`cloth.py`, `bake.py`, `sheet.py`, `wave.hlsl`, `film.py` and `check_wave.py` the waving of the flags (WAVE.md), `view.py` the eyes for the test pictures, `check.py` the proof, `lines.json` the outer lines it holds. Shared code is in `../kit`. Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB | Build |
| --- | --- | --- | --- | --- |
| `FlagPole.glb` | 149,078 | 9 | 14.1 | 9 s, 0.5 GB |
| `FlagSmall.glb`, `FlagSmallTurkey.glb`, `FlagSmallWhite.glb` | 4,096 each | 1 | 0.5, 0.2, 0.2 | with it |
| `FlagPoleHit.glb` | 1,512 | | 0.1 | closed bodies: storeys, stairs and ramp as slopes, marble foot, pole, houses, lifts, bridges |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/baku/FlagPole.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/baku/FlagPole.glb hit=/tmp/baku/FlagPoleHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/baku/FlagPole.glb /tmp/pictures stairs stairs2 whole above behind foot arms map house flag photo2013 far sky=<some .hdr>
```

`quick` leaves the corner shade out, for trials. Zero, place and turn are those of `first-outlines.json`.

## The flag

- `Flag` is a mesh, a node and a material of its own. Nothing else uses them. In the file it is a flat sheet, 80 x 40 m, one layer, seen from both sides (`doubleSided`). The game moves it: WAVE.md.
- The axis of the pole is x -3.8, y 22.0. To let the flag turn with the wind, turn the node `Flag` about that upright line. Now it flies towards 200 degrees (counted from x against the clock).
- The upper edge at the pole is 204.4 m high, the lower 164.4 m. TEXCOORD_0 is the picture of the flag, TEXCOORD_1 the place on the cloth, both 0..1 (as in every glTF, v counts down from the upper edge).
- The hull has no flag.
- `build.py` also writes the small flags for other buildings: `FlagSmall.glb` (Azerbaijan), `FlagSmallTurkey.glb`, `FlagSmallWhite.glb`, each 4 x 2 m, 4,096 triangles. Zero is the upper corner at the pole. Where they go: `places.json`.

## Light

`Light` is every floodlight: round the foot of the pole, along the marble, in the four masts, and the red lamp on the tip. It carries a light of its own in the file (`emissiveFactor`). By day the game sets it to
nothing. At night the pole and the flag are lit white from below.

## What was wrong in the first model

| | First model | Now | From |
| --- | --- | --- | --- |
| Which pole | box up to 220.6 m | the pole of 2024: tip at 212.5 m, 195 m above its marble foot | the maker's numbers |
| Place of the pole | x 22, y 16 | x -3.8, y 22: 26 m away, to the east | OpenStreetMap, two photographs of 2024 agree within 5 m |
| Hill | 240 x 309 m box | 286 x 268 m, two storeys with two great stairs, a side stair and a ramp | OpenStreetMap way 152301644 |
| Height of the ground | the model stops 3 m under zero | the street on the side of the bay lies 9.5 m **under** the zero of this model, so the walls go down to -13 | camera of the photograph of 2013 |

So the outline differs from `first-outlines.json` on purpose; the check holds the new one.

### How the sizes were found

1. The camera of `Baku bolvard and flag square.JPG` (2013) was solved together with the Crystal Hall. Its height over the sea and the hall give all heights.
2. Six photographs from four sides (2013, 2017, 2023, 2024) were then solved together with the corners of walls and stairs. The heights agree within 0.6 m: street -9.5, terrace -6, low blocks -1.8,
   ledge 2.6, deck 11.3. Most corners fit within 5 pixels.
3. Pole: 195.074 m, 5.70 m thick at the foot, 2.06 m on top, nine parts (Çimtaş, who made it). The marble foot is 6.1 m high (201.191 m less 195.074 m).

## Shape

- Walls: baskets of broken stone, 1 m high, each row 18 cm behind the one below. Grey copings with steel rails. The real rails have glass between the posts; see-through glass is not allowed here, so it is left out.
- Great stairs: 27.6 m wide, real steps, landings at the height of each storey, a round foot.
- Marble foot: eight sides, four of white marble with gold on them (the hymn, the door of the museum, the map, the coat of arms), four of steps between them.
- Letters DÖVLƏT BAYRAĞI MEYDANI on the wall left of the great stair.
- Pole: rings where the parts meet, three thin fins that wind round the upper half, the turning head with a rail.

## Open points, decided here

- Which marble face looks where: hymn and coat of arms are seen in the photographs. Museum door and map take the two other faces.
- The outline of the country on the map is drawn by eye from an atlas, with 22 towns. Its border is a rough picture, no survey.
- The back of the hill (away from the city) is in no free photograph. It follows OpenStreetMap, with plain walls.
- The four light masts were seen before and after the rebuilding, the third lift at the back only before. All are built.
- Clock face, shop or guard houses: none seen, none built.

## For the map: what stands within 60 m

- **Height of the ground is the main thing.** On the side of the bay and the sea (x from 60 to 160, y below 0, and all of y below -60) the paving must lie at -9.5 here, that is 25.8 m under the zero of the
  city. Towards the back (y above 60) it climbs to about 0 here (-16.3). The walls go down to -13, so any height between fits. If the map has a hill under the square, cut it away to these heights.
- Before the great stair (x 120 to 230, y -160 to -40): a wide plaza of pinkish grey paving with bands, lawns with low hedges and round bushes at its sides, benches, and rows of black lamp posts, each with two
  curved arms.
- Right of the great stair (x 125 to 160, y -40 to 15): in the photographs broad low steps lead from the plaza to a terrace at the foot of the wall. They are not in this model.
- City side (y above 40): the road along the bay, a car park before the wall, rows of cypresses, and a car road that climbs to the ledge near x 135, y 25. From there the ramp of this model leads to the deck.
- Sea side (y below -100): paving 30 to 50 m wide, then the sea wall. The Crystal Hall stands 430 m away.
- Cars: both ramps are open. The bridges of the lifts leave 9 m of air over the ledge.

## Checked

`check.py` ends with 0. Two builds give the same file. On a copy with the pole 3 m too low, a smaller flag and a wall turned inside out it ends with 1.
