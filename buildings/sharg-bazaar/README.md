# Sharg Bazaar (Şərq Bazarı)

The covered market on Khatai avenue: sixteen domes of small metal pyramids, built in the 1980s, taken down to the bone and opened again in June 2022 with a stone lower storey, terraces, towers and the
great gate. Built as in the newest photographs: **June and November 2022**. Flags, pennants, the banner, café and shop names are left out; the name of the place on the gate stays.

    nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/ShargBazaar.glb
    nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ShargBazaar.glb hit=<dir>/ShargBazaarHit.glb
    nice blender -b -t 5 --factory-startup -P view.py -- <dir>/ShargBazaar.glb <pictures> above north avenue gate street corner steps porch terrace back west top sky=<some .hdr>
    blender -b --factory-startup -P textures.py        (only when the pictures of stone and metal shall change)

`bazaar.py` holds the sizes and the parts, one function each: domes, storey, towers, ground.

## Is it the right building?

Yes. (1) OpenStreetMap: way 384863335 is a marketplace named "Şərq Bazarı", Khatai avenue 15, with a roof of many shapes; the car park beside it is called "Parkinq Şərq Bazarı".
(2) The photographs of president.az for the opening of the "Sharg Bazari" complex (6 June 2022): solved together with two others they give domes, walls and gate that fit that outline, the avenue in front, the
car park on the south-west side and the hotel behind; the name stands on the gate.

## Place, turn and size

| | first guess | this model |
| --- | --- | --- |
| place in the game | 1121.1, 1901.4, -8.2 | the same |
| turn | -47.6 | the same, right within 2 degrees |
| front, -y | to Khatai avenue | the same: compass 138 |

The turn is counted as in `first-outlines.json`: with 0, x points east; more turns the house with the clock seen from above. Here x runs along the avenue to the north-east, y to the back. z = 0 is the pavement before
the gate. The outline on the map is about right; only the round house in the east stands 3 m further back from the avenue than drawn there (its middle at 39.2, -39.0 instead of 40, -42).

| measured | size | how |
| --- | --- | --- |
| three great domes | 27.7 m across the flats; tops at 23.1, 20.3 and 18.9 m, feet at 12.0, 10.0 and 8.0 m | four photographs solved together with the map |
| dome of the round house | 20.6 m across, foot 6.2, top 14.1 m | the same |
| eleven small domes | 11.2 m square, foot 8.0, top 13.4 m; one in the north-east is lower, 5.4 to 10.7 m | the same |
| terraces | 4.0 m, the wall round them up to 5.0 m | the same, three photographs |
| gate | slabs up to 14.55 and 14.85 m, the board from 7.75 to 11.65 m, the way through 4.1 m wide and 3.7 m high | the same |
| towers | tops at 15.7 (car park corner), 16.2 (west), 18.4 (inner court), 14.4 m (east) | the first three on two photographs, the last on the old one only |

The four cameras fit about sixty points; the middle miss is 5 pixels, that is 0.3 to 0.8 m on the house. Domes that touch in the photographs touch here.

## What is guessed

- **The back**: no photograph after 2022 shows it. Walls with doors and small windows, like the west side. The yard (x -30 to 25, y 33 to 52) is asphalt behind a wall 3 m high; one sees that wall and white parking lines on the
  photograph from above, its height is guessed.
- Two small domes behind the greatest one (at -18.6, 15.3 and -32.3, 9.6) are half hidden on every photograph. The tower in the east stands on the old picture only.
- The foot of the northern great dome, and all that lies between the domes: flat grey roofs, a glass roof over the inner court (seen from above, only a corner of it).
- What is behind the glass: painted rooms, not seen from outside.

## Colour

Averages in linear light, photograph against model, same place in the picture:

| | photograph | model |
| --- | --- | --- |
| metal of the round house, from the avenue | .56, red to blue .79 | .57, .78 |
| metal of the dome beside the gate, from the avenue | .45, .66 | .46, .73 |
| metal in the shade, from above | .17, .42 | .21, .55 |
| stone of the round house, in the sun | .41, 1.42 | .34, 1.41 |
| slab of the gate, in the sun | .50, 1.38 | .43, 1.45 |
| board of the gate | .47, 1.34 | .43, 1.47 |
| pavement before the round house | .36, 1.48 | .38, 1.29 |
| pale plaster under a dome, in the shade | .23, 1.18 | .11, 1.12 |

The sun stands differently in each photograph, so single numbers may be a third apart; the hue is what counts.

## What still differs from the photographs

- The metal pyramids are one picture with a relief, not single bodies; from two metres away one sees that they are flat. On the photographs some of the rows are dented, here each is only a little out of true.
- The writing on the gate has all its lines, drawn from a photograph, but they are thin dark bars, 34 mm wide everywhere; in stone they swell and taper.
- The water that runs in the relief beside the stairs, the plants on the terraces and the sun shades of the cafés are left out.

## What the map needs within 60 m

Out goes the OpenStreetMap way **384863335**. In metres of the model (x along the avenue to the north-east, y to the back):

- **Pavement** of pale stone slabs belongs to the model: from the walls to the kerb at y -51.9 (x -46 to 24), then out to y -54.0 (x 28 to 52.5). Black bollards along the kerb from x 30, black lamps at (-43, -49), (-4, -51), (52, -53).
- **Khatai avenue** begins right at that kerb: dark asphalt, two white lines in the middle at about y -65, two lanes each way; a zebra crossing at x 10 to 17 and another one at x -48.
- **Car park** (way 1211928909) on the south-west side, x -93 to -42, y -49 to 0: asphalt with white lines, small lawns with kerbs at about (-62, -30) and (-50, -48); it touches the walls at x -42 to -51. Keep x < -46 free of anything else.
- **Trees** seen in June 2022: two broad ones, 7 to 8 m high, at the corner (-56, -44) and (-46, -50); a young one at (57, -40) before the red vaulted shop; across the avenue a row of big ones at y -80. None before the gate.
- **Lawn**: one bed 6 by 5 m with a kerb and red flowers at (59, -44).
- **Roads round the back**: Garabagh street (way 133453231) passes at y 62; the service ways 1160128620 and 1160128621 lead into the yard through the gap in its wall at (-20, 45).
- **Neighbours stand close**: the hotel (way 384864483) from x 28 on for y 31 to 52 and from x 57 on for y -7 to 30, the vaulted shop (384864485) from x 55 on for y -45 to -11. All free room between is asphalt.

### Height of the ground round the walls

| place | height | |
| --- | --- | --- |
| before the gate (5, -49) | 0.0 | measured, is the zero |
| corner at the car park (-41, -46) | 0.0 | measured, within 0.3 m |
| before the round house (35, -52) | 0.0 | measured, within 0.3 m |
| tower at the car park (-45, -26) | 0.0 | measured, within 0.5 m |
| west corner (-51, 8) | 0.0 | measured, within 0.5 m |
| yard at the back (0, 45) | 0 | guessed |
| east side (37, 0) | 0 | guessed |
| behind the round house (47, -28) | 0 | guessed |

The walls go down to -3.2 m, so the ground may fall by 3 m anywhere.

## Numbers

118,982 triangles, 8 materials (HeroStud metal, HeroStone, HeroPave, HeroConcrete ribs and plaster, HeroSteel, HeroDark, HeroRoof, HeroGlass), 11 pictures, 9.8 MB; hull 1,620 triangles. The hull ends up to 90 cm inside
the outer line, because the last strip of pavement is free to drive on. Two builds give the same file. A trial with the great domes 60 cm wider fails the check twice (domes moved 60 cm, height of gate and towers 56 cm).
