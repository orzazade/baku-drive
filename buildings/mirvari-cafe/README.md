# Mirvari cafe

The white concrete flower on the seaside boulevard, eight petals over an open floor, built about 1962. The model shows it as photographed in **January 2016**, the newest photograph found, with the details of a close photograph
of March 2011. Made from code: `shape.py` is the cafe as numbers, `shell.py` builds it, `textures.py` the pictures, `view.py` the eyes for the test pictures, `check.py` the proof, `lines.json` the outer lines it holds. Shared code is
in `../kit`. Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB | Build |
| --- | --- | --- | --- | --- |
| `MirvariCafe.glb` | 131,342 | 10 | 10.6 | 8 s |
| `MirvariCafeHit.glb` | 408 | | 0.04 | closed bodies: floor and walls, steps, petals, feet, wall of pebbles, chimney |

```
nice blender -b --factory-startup -P textures.py
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/baku/MirvariCafe.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/baku/MirvariCafe.glb hit=/tmp/baku/MirvariCafeHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/baku/MirvariCafe.glb /tmp/pictures p11 p16 street steps sea inside corner above rim sky=<some .hdr>
```

`gpu=OPTIX` and `quick` are for trials. The glass borrows the picture `pane` of `../bay-pier`.

## Place

| | First guess | Now | From |
| --- | --- | --- | --- |
| at | -15.7, -258.5, -25.0 | -15.7, -258.5, **-22.3** | OpenStreetMap way 318180621, whose eight tips lie on a circle. Height: see below |
| turn | 124.0 | **122.3** | the solved camera of 2011 together with the map: one foot points to compass 302 |

- -y is the front with the wide steps, towards the avenue; +y is the sea.
- **Zero is the upper floor, under the middle of the shell.** The first guess had the paving at -25.0. The floor lies 2.75 m above the paving on the sea side, so it comes to -22.3. If the paving there is at another height in the game, put
  the model 2.75 m above it. The walls go on 3 m below the paving.
- In metres of the model: east = -0.5344 x + 0.8453 y, north = -0.8453 x - 0.5344 y, from the middle.
- Replaces OpenStreetMap way 318180621.

## How the sizes were found

The shell is a true one, the kind Felix Candela built in Xochimilco: four saddles that cross in the middle and give eight petals and eight sharp valleys. With that rule few numbers are left, and two solved cameras give them: the close
photograph of 2011 (middle error 9 points in a picture 3,024 high) and the evening of 2016 from 125 m. The scale comes from the street map.

| What | Size |
| --- | --- |
| Feet | 7.86 m from the middle, one every 45 degrees |
| Tips of the petals | 11.5 m from the middle, 5.60 m above the floor |
| Middle of the shell | 3.89 m above the floor |
| Floor | eight sides, 8.84 m from the middle, a square corner beside the steps |
| Wide steps | 4.3 m wide, 10 steps of 15 cm |
| Chimney | 0.94 m square, 8.05 m above the floor |

## Lamps

`Light` is the glass of all lamps: the round spots on the floor and on a post by the steps, the long low ones at the edge and those sunk in the flank stones. It carries a weak light of its own (`emissiveFactor`); the game sets its strength at
night. In 2016 the undersides of the petals glow warm (orange) in the evening.

## Colour

Compared as numbers in linear light with the photograph of 2011, the white edge of the floor set to 1, under an even grey sky:

| | Photograph | Model |
| --- | --- | --- |
| White edge of the floor | 1.03 1.01 .96 | 1.04 1.02 .94 |
| Shell in the shade | 2.27 1.87 1.56 | 2.02 1.95 1.75 |
| Underside | .61 .45 .29 | .47 .42 .30 |
| Wall of pebbles | .31 .28 .25 | .30 .26 .20 |
| Split stone | .44 .40 .39 | .39 .38 .34 |
| Red steps in the shade | .24 .20 .19 | .29 .22 .19 |
| Grey steps | .24 .25 .27 | .22 .22 .21 |

The photograph is warm and has spots of sun on the red steps and the floor, so those were not followed to the end.

## What the map needs, within 60 m

Metres of the model. Forms from OpenStreetMap, looks from the photographs.

- **Terrace** of the cafe, paved, pale slabs (way 360229765): (-16, -7), (-53, 9), (-43, 31), (-14, 18), (-11, 23), (15, 13), (11, 5), then along the house back to (-8, 0). In 2016 a white open frame of posts with green cloth
  and white chairs stands on it, about 12 m to the sea side.
- **Paths**, paving stones: (189, -64) to (47, -16) to (13, -2), 4 m wide; (42, -31) to (9, -18) to (8, -14), past the foot of the wide steps, to (13, -2) to (23, 23); the long walk by the sea from (-48, 51) to (23, 23) to (55, 10).
- **Steps down** from (36, -44) to (42, -31): the park towards the avenue lies higher than the walk by the sea.
- **Lawns**: (36, -26), (39, -16), (15, -6), (11, -16); (41, -10), (47, 4), (23, 13), (17, -1); (-11, 23), (-46, 39), (-49, 33), (-14, 18); the long one behind the house (-53, 9), (-56, 3), (30, -34), (32, -29), (-5, -15), (-4, -12), (-16, -7).
- **Two low houses**, one storey: (-5, -52) to (13, -52), 16 x 6.6 m, and (-9, -43) to (-16, -40), 8 x 8 m (ways 1527793777 and 1527793778).
- **Trees**: bare planes and mulberries of 8 to 10 m to the left and right of the house and close to it (about 6 m from the petals), dark clipped cypresses of 3 to 5 m by the walk, tall pines towards the avenue.
- **Free room**: the petals reach 11.6 m from the middle and pass over the edge of the floor by up to 2.7 m, 2.5 to 5.6 m above it; the chimney stands at (-10.8, 0.4).

Ground against the walls, height above the floor of the model:

| Where | Height | How sure |
| --- | --- | --- |
| Foot of the wide steps (1.1, -11.7) | -1.5 | counted steps, photograph 2011 |
| Avenue side, left of the steps (-6.8, -5.6) | -1.8 | photograph 2011 |
| Left corner, by the chimney (-8.8, 0) | -2.4 | guess |
| Sea side, left (-6.3, 6.3) | -2.75 | photograph 2016 |
| Sea side, middle (0, 8.8) | -2.75 | photograph 2016 |
| Sea side, right (6.3, 6.3) | -2.75 | guess |
| Right corner (8.8, 0) | -2.4 | guess |
| Right of the steps (9.5, -6) | -1.6 | guess |

The ground may lie anywhere between -1.3 and -5 without a gap: the walls go down to -5.8.

## Left out, changed, guessed

- The name on the wall of pebbles is left out, and the signs of drinks on the cloth of the terrace.
- The white frame, the chairs and the trees of the terrace belong to the map.
- The low storey under the floor is seen in 2016 only, from far off and at dusk: a band of windows and a white wall below. Its door and what lies round the corners are guessed.
- Below the stair hood behind the wall of pebbles nothing is built; the door there is shut.
- Tables and chairs on the upper floor stand in use. In March 2011 the chairs were pushed together.

## What still differs from the photographs

- The front edge of the granite steps is rounder in truth.
- The tiles of the shell have small repairs and rust runs that are not in the model.
- The right end of the wide steps is not in any photograph; it repeats the left one.

## Proof

Checked with `check.py`: all checks pass, two builds give the same files.

A copy with petals 60 cm too short fails, as it should:

```
FAIL footprint, all heights: moved 55.4 cm (at most 5)
FAIL footprint, petals, 3 to 5.8 m: moved 55.4 cm (at most 5)
FAIL eight tips 11.01 to 11.01 m from the middle, 11.4 on the street map (within 0.25)
FAIL hull: outer lines 57.7 cm from those of the house (at most 5)
FAILED: 4 checks
```
