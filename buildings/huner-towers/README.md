# Two towers of flats on one block of shops

Two equal towers of 18 floors near the metro station Khatai, in the White City, stand on a block of shops of two floors. Between them, on the roof of the shops, is a garden.
Finished in 2021. The model has no name and no shop signs.

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/huner/HunerTowers.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/huner/HunerTowers.glb hit=/tmp/huner/HunerTowersHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/huner/HunerTowers.glb /tmp/pictures street door shop balcony top back east garden above pa pb pr sky=<some .hdr>
```

`gpu=OPTIX` takes the corner shade from the graphics card and `quick` leaves it out, both for trials. `textures.py` makes the pictures in `textures/`.
Zero is the middle between the two towers, on the pavement. x runs to the right of the front, y to the back, z up. The front (-y) looks south-west, to the main street.
Walls go on 3 m below zero. `flats.py` (one tower), `shops.py`, `frame.py`, `finish.py` and the pictures are also used by `../raffle-tower`: after a change here, build and check both.

**276,610 triangles, 9 materials, 8 pictures, 21.3 MB, hull 144 triangles; a build takes about 20 s on 5 threads.** Two builds give the same file; `check.py` ends with 0 (26 checks).
With everything above 40 m lifted by 30 cm on purpose it ends with 1 (top, both roofs, doubled faces).

## Is it the right building?

Yes, from two sources that do not know each other:

1. OpenStreetMap: way 1213280721 (block of two floors, with the name of the two towers) and on it the two blocks of flats 1240739217 and 1240739218.
2. The builder's own page under the same name shows two equal towers on one block of shops, photographed when they were new. Three cameras were solved on these pictures. The towers stand 54 m apart in them,
   as on the map, and the third tower behind them (`../raffle-tower`) stands where the map has it.

## Place

| | First guess | Measured | Use |
| --- | --- | --- | --- |
| Zero | 4091.6, 1476.8 | 4088.9, 1475.5 | 4088.9, 1475.5, 4.7 (the height is still the guess) |
| Turn | -29.9 | +40.5 | **+40.5** |

The guess had taken the slanting south-east side of the shops for the front. The front with the entrance is the long side on the main street.
Turn is counted as in the other folders: the front looks to the compass angle 180 + turn, here 220.5 degrees.
The towers are drawn about 1.9 m off on the map, the shops within 1 to 3 m. The lines in `check.py` are our own.

## In what state it is built

As in the builder's pictures of 2020 and 2021: finished, garden planted. Posters in the shop windows are left out.
Lived-in things are added by taste: some balconies closed with glass, air conditioners, curtains, blinds down in some shops.

## Sizes

| | Built | Compare |
| --- | --- | --- |
| Top of the roof | 67.4 m | measured |
| Box on the roof | 71.7 m, 71.9 with its kerb | measured |
| Storey | 3.16 m, 16 like that, then 2 high floors | counted and measured |
| Tower | 22.5 m wide, roof 23.9 x 45.4 m | measured |
| Shops | 9.84 m high, 85 m on the main street | measured |
| Grey entrance | 18.2 m wide | measured |

## Colour, as an average in linear light

| | Photo | Model, same camera |
| --- | --- | --- |
| Whole side of the right tower | .191 .197 .208 | .190 .179 .186 |
| Ends of the balconies, other photo | .254 .240 .205 | .195 .200 .218 |
| Shop glass | .068 .071 .068 | .070 .079 .088 |
| Pale stone of the shops | .444 .396 .357 | .264 .258 .276 |
| Dark stone of the shops | .289 .257 .234 | .079 .079 .096 |
| Grey entrance | .273 .265 .242 | .131 .133 .148 |
| Wood | .410 .235 .152 | .196 .126 .099 |
| Windows of the flats | .086 .155 .178 | .026 .035 .061 |

The shops lie in full, warm evening sun in a brightened advertising picture; our stone keeps the order and the steps between the colours, not the brightness. The dark stone was made a little lighter after
this table. The windows are darker on purpose.

## What is guessed or differs

- The south-east side of each tower is seen from one side only; it is built as the mirror image of the north-west side. The steps in the garden court are at the same place on both, which speaks for it.
- The north-east ends of the towers, and the north-east and south-east sides of the shops apart from the dark stone entrance (one photo), are built like the sides that can be seen.
- Every window has its own curtain, blind or lamp. Which window has which is invented.
- The garden follows the photo from above; plants are simple shapes.

## What the map needs, within 60 m (metres of the model: x, y)

- Take away ways 1213280721, 1240739217, 1240739218. Free room for this model: x -50 to 68, y -38 to 31.5.
- Main street in front (seen): pavement 8 to 10 m wide, black bollards, lamp posts, low boxes of hedge with young trees at the kerb, a conifer near x -50, y -42.
- West corner (seen): a cobbled square with zebra crossings and an old olive tree.
- Behind, y 32 and more (seen in one photo): street with parking bays and trees in pits.
- Across the main street (seen): ornate houses with mansard roofs. To the right: `../raffle-tower`, x 92 to 177.
- Ground at the walls, against zero:

| x, y | Height | |
| --- | --- | --- |
| -43, -37 | 0.0 | measured |
| 0, -36 | -0.6 | measured |
| 25, -35 | -0.9 | measured |
| 42, -34 | -1.15 | measured |
| 56, 2 | -0.6 | guessed |
| 67, 30 | 0.0 | guessed |
| 14, 30 | 0.0 | guessed |
| -50, 26 | 0.0 | measured at the street |
