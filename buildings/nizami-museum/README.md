# Nizami Museum of Azerbaijani Literature

Folder `nizami-museum/`, name `NizamiMuseum`. Everything is made by code; no outside texture, no photo.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/NizamiMuseum.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/NizamiMuseum.glb hit=<dir>/NizamiMuseumHit.glb
    blender -b --factory-startup -P view.py -- <dir>/NizamiMuseum.glb <pictures> [street close corner back above gate poets fuzuli natavan]

`build.py` also takes `gpu=OPTIX` (faster, not for the finished file), `quick` (no soft shadows), `heavy=40` (which part costs most).
`museum.py` is the house, `statues.py` the six poets, `atlas.py` the places on the tile picture, `textures.py` paints the pictures again.

## What stands here

- Three floors, 46.7 by 45.8 m, beige plaster, cream and white trim. Not stone: plaster panels between slim pilasters with leafy feet and carved heads.
- Front: 3 bays, the loggia with 6 pointed arches, 3 bays. A second, smaller loggia with 6 times 3 arches stands on the roof and is 10.6 m deep.
- The poets, left to right, as their name plates say: Füzuli, Vaqif, Mirzə Fətəli (Axundov), Natəvan, Mirzə Cəlil (Məmmədquluzadə),
  Cəfər Cabbarlı. Natəvan is a woman with a shawl; the last two wear modern coats. Each is 2.5 to 2.6 m tall on a low block at 5.09 m.
- Under each poet a name plate of tiles and a shop window with a printed picture. The pictures in the windows here are made up.
- Blue tiles: over the arches (red star in a green ring in each corner), under them, on the back wall of the loggia (star pattern),
  a band under the second floor windows all round, white and blue frames round the first floor windows on the west side only.
- East side: the main door, a pale stone frame 4.3 m wide that breaks the ledge. West side: a pointed arch with a green iron gate.

## How the sizes were found

The cameras of five photographs were worked out from points on the house; what is left over is 3 to 6 pixels of 3840, 2 to 4 cm on the wall.
The outline at the foot and the height (20.4 m) are those of the first model. Heights in m: ledge 4.05, heads of the pilasters 11.45 to 12.22,
main cornice 12.7 to 13.75, rail 14.7, corner spires 16.2, second loggia: cornice 17.9, parapet 18.9, spires 20.4.

Other than in the first model, because the photographs show it:

| | first model | now |
| --- | --- | --- |
| cornice before the front (y) | -24.50 | -23.63 |
| second loggia, how deep | 5.6 m | 10.6 m (from one photograph from far, 0.5 m either way) |
| frame of the main door (x) | none | stands 0.30 m out, to 23.64 |

No photograph of the back was found. It repeats the wings of the front with plain windows. The court (x -11.2 to 3.7, y -5.1 to 6.6) is from OpenStreetMap.

Colours, as shares of light sent back (red, green, blue): beige wall .52 .455 .325, trim .80 .765 .69, white of the ground floor .845 .835 .805,
poets .83 .81 .77. The wall is .66 .59 .45 times as bright as the pilaster beside it, measured in shade and in sun; the model gives the same.

## What stands and lies within 60 m

For the map. Zero is the paving at the front. x runs right along the front, y to the back.

- **Front (y -23 to -38):** a flat square for walkers, slabs of grey granite about 0.6 m, dark and light grey (light sent back about .20), with
  thin inlaid lines in dull red and near black that make large frames. Along the wall a raised strip about 1.5 m wide and 0.12 m high of the same granite.
- **y below -38:** the Nizami garden, about 1 to 2 m higher. Wide pale stone steps go up to the monument of the poet Nizami, with low pale
  stone walls, stone vases and benches on both sides, clipped hedges and tall plane trees. The monument stands in the axis, turned to the museum.
- **Left (x -24 to -33):** paving with a white wave pattern, a row of plane trees 8 to 12 m high about 8 m apart, their crowns touch the west side.
  Grey modern lamp posts with cone shades, brown litter bins, some low steps at the front left corner.
- **Right (x 24 to 45):** a wide grey paved street with a low kerb, almost level. It may lie up to 0.5 m lower at the main door than at the
  front (one photograph, not sure); the walls go 3 m into the ground, so both fit. Beyond it a yellowish office house of five floors.
- **Back (y above 25):** a narrow street, then a yellow house of two floors.
- **Not there:** no lawn at the wall, no cars on the square, no trees in front of the loggia, no fence, no steps at the front doors (there are no doors in the front).

## What still differs

- The faces of the poets are likenesses in the rough; from 5 m off one sees it.
- The patterns on the tiles are of the same kind, colour and density, not the same drawing.
- The back is a guess, see above.

## Numbers

969,712 triangles, 8 materials, 42.8 MB, hull 60 triangles. The build takes about 65 s on a Linux laptop (processor, 6 threads) and 1.5 GB of memory; the check 13 s.
