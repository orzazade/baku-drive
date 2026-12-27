# Nizami Museum of Azerbaijani Literature

Folder `nizami-museum/`, name `NizamiMuseum`. Everything is made by code; no outside texture, no photo.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/NizamiMuseum.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/NizamiMuseum.glb hit=<dir>/NizamiMuseumHit.glb
    blender -b --factory-startup -P view.py -- <dir>/NizamiMuseum.glb <pictures> [street close corner back above gate poets fuzuli natavan]

`build.py` also takes `gpu=OPTIX` (faster, not for the finished file), `quick` (no soft shadows), `heavy=40` (which part costs most).
`museum.py` is the house, `square.py` the steps and walls before it, `ground.py` writes `ground.json`, `statues.py` the six poets, `atlas.py` the places on the tile picture, `textures.py` paints the pictures again.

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

Colours, as shares of light sent back (red, green, blue): plaster wall .482 .396 .246, trim .755 .710 .610, white of the ground floor .775 .750 .680, poets .80 .785 .74 (round 2).

## Round 2, 26 Dec 2026

- **The tiles are turquoise and deep blue**, no longer violet: grounds #285a88 and #11304e (were #2a2f86 and #191d4c), more and thicker vines in turquoise #62bcbd and white, ochre in the flowers.
- **Pale yellow walls, warmer trim.** The plaster was too white and grey, the white of the pilasters too cold.
- **The square** (`square.py`, `ground.json`): a strip of granite .085 m high along the wall, three low steps to the garden (x -13.6 to 5.4, y -32.6 to -36.4, they lie at the axis of the garden,
  not of the house), low pale walls beside them with seven benches, four pedestals with stone vases. Flat on the ground: grey granite with three large frames of red and black lines, waves on
  the west side, the lawns, hedges and middle way of the garden, 55 trees (rows of planes in the garden and on the west side).
- The house did not move: `check.py` holds its walls from 2 to 3.5 m at the numbers of round 1. Steps, walls and vases are in the hull.

| Screen numbers, red green blue | Photograph | Texture or colour | Before | Now |
| --- | --- | --- | --- | --- |
| Tiles over the arches, shade (photograph 2024) | 99, 114, 128 | ground 40, 90, 136 | 72, 82, 123 | 76, 95, 122 |
| Pilaster beside them, shade | 199, 214, 225 | .755 .710 .610 | | 188, 195, 214 |
| Plaster wall, sun | 189, 169, 134 | .482 .396 .246 | 201, 194, 178 | 188, 176, 151 |
| Pilaster, sun | 239, 222, 195 | .755 .710 .610 | 245, 245, 247 | 230, 226, 223 |

The test sky is deep blue, the photographs were taken under a paler one: that is why everything here has some 20 more blue than the photographs. The game's light is warmer.

## What stands and lies within 60 m

For the map. Zero is the paving at the front. x runs right along the front, y to the back.

- **Front (y -23 to -36, now in `ground.json`):** a flat square for walkers, slabs of grey granite about 0.6 m, dark and light grey (light sent back about .20), with
  thin inlaid lines in dull red and near black that make large frames. Along the wall a raised strip about 1.5 m wide and 0.12 m high of the same granite (built).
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
- The two long pools of the garden and the monument of Nizami are not made; the garden stands level with the square here, the real one climbs 1 to 2 m further back.
- The tiles are still a little darker and bluer than on the photograph.

## Numbers

978,119 triangles, 8 materials, 43.1 MB, hull 108 triangles. The build takes about 70 s on a Linux laptop (processor, 6 threads) and 1.5 GB of memory; the check 13 s and ends with ALL GOOD.
