# Central Library of Science

The library of the Academy of Sciences (Mərkəzi Elmi Kitabxana), opened in May 2014. Two wings stand round a yard that opens to the east. Each has a thin folded roof, blue glass under it, a storey of cream panels with small square windows, and a glass ground floor behind pillars. Behind them runs a taller bar with a box of printed glass at each end and walls of brown stone.
Built as in the photographs of May 2014 and May 2016. No newer picture from outside was found.

| File | What it does |
| --- | --- |
| `build.py` | `out=<folder>/ScienceLibrary.glb`, the hull is written beside it; words make only those parts: `wing north middle box bar terrace` |
| `shape.py` | the solved numbers and the colours |
| `house.py` | the house. The north wing is the south wing in a mirror, with its own windows and blinds |
| `textures.py` | makes `textures/`: glass with blinds, printed glass, dark rooms, and the smooth stone panel. Paving is that of `../city-hall/textures/` |
| `view.py` | pictures from the two photographers' spots (`A` 2014, `B` 2016) and from the street |
| `check.py`, `lines.json` | the numbers for `kit/check.py` |

## Is this the right house?

Yes. OpenStreetMap calls way 299437655 "Mərkəzi Elmi Kitabxana". The picture on Wikipedia with that name and the picture of the opening on president.az show the same house, and behind it on the left stands block No. 1 of Baku State University, whose place we know. The view of the university's own campus tour shows the glass box beside No. 1 as well.

## Place

At **-2532.8, 501.6, 85.9** (guess was 86.6), turn **-96.6**. The front, -y, looks east. Place and turn of the first guess are right.
The zero is the paving at the south-east corner. Height: the roof edge of block No. 1 stands 39.1 m over this paving in both photographs (five spots, 38.9 to 39.4) and 36.55 m over the zero of `BakuStateUniversity2`, which lies at 88.5. If those houses are moved, move the library with them.

## Sizes

Two photographs were solved together, mean error 3 pixels in pictures 1340 and 2560 wide, about .2 m.

| | metres |
| --- | --- |
| South wing | x -45.7 to -12.5, y -32.6 to .45 |
| North wing | x 4.3 to 36.4, the same depth |
| Terrace | 1.25 high, 1.75 before the pillars in the south and north, 1.2 in the east |
| Panels | 4.72 to 11.58, seven courses of .98; ten windows 1.67 wide, 3.16 apart |
| Big glass | 11.58 up to the roof; ledges at 14.2, 15.27, 16.3, 18.87 |
| Roof of a wing | .88 thick; top 20.9 in the west, 19.9 at the kink (y -12.8), 22.2 at the corner; about 1 to 2 m lower along the yard |
| Stone towers | x -34 to -28.1 and its mirror, out to y -34, top 23.8 |
| Glass boxes | from x -47.6 and to x 47, y 12.5 to 32.6, from 4.72 to 25.55 in 18 rows |
| Walls of the bar | y 10.7, top 25.4; y 33.55, top 26.3 |

The map gives 6 storeys; the height fits that.

## Colour

Mean colour in linear light, red green blue.

| | photograph | model rendered from the same spot |
| --- | --- | --- |
| Panels in shade | .19 .25 .31 | .19 .21 .27 |
| Panels in full sun | .87 | .78 .79 .84 |
| Brown stone in sun | .75 .74 .78 | .62 .60 .65 |
| Blue glass, 2016 | .06 .22 .42 | .04 .09 .19 |
| Blue glass, 2014 | .08 .20 .43 | .03 .07 .15 |
| Glass box in shade | .06 .18 .35 | .08 .12 .17 |
| Edge of the roof | .12 .19 .25 | .13 .15 .20 |

Both photographs have strong colours, and their glass mirrors a deep blue sky. The glass in the model is about half as bright on purpose. The glass box is greener than the big glass, as in the picture of 2016.

## What the map needs within 60 m

In metres of the model.

**Replace** OSM way 299437655.
**Leave** 219972002 (x -49 to -18, y -133 to -58) and 220232805 (x 16 to 65, y -138 to -53), both four storeys.

- **Roads:** service road 382660894 in the south, x -74, y -45 to 21, then a bend to x -49, y 31; service road 382660893 in the east along y -45, x -75 to 28; from there a footpath, 382660895. Grey asphalt with a low grey kerb. Promenade 299432674 behind at y 52 to 63.
- **Paving:** pale grey slabs, about .53 .55 .58 in the sun, round the south-east corner (x -70 to -47, y -45 to -28), along the whole east side and in the yard; a way of the same slabs from the road to the side steps at y -5 to -1. Keep free: the yard x -12 to 4, y -45 to -21; x -52 to -47, y -6 to 0 before the side steps.
- **Garden in the south:** lawn between the road and the terrace, x -70 to -50, y -28 to 30, with clipped hedges about 1.1 m high, green with red tips, along the road and along the terrace; a few roses; two terracotta pots near x -62, y -30.
- **Trees seen:** one small round tree in a square wooden box near x -58, y -12 (within 3 m); a row of slim young trees with dark red leaves along the east side, y about -38, 5 m apart, 6 m high; low round bushes under them; tall dark trees behind the glass box, x -60 to -45, y 38 to 60. Woods 299437666 behind the promenade and 299438298 in the south-east.
- The brown air shaft in the garden (x -56.3 to -54.9, y -9.4 to -7.5, 3.45 high) is part of the model.

Ground round the walls, over the zero:

| x, y | height | |
| --- | --- | --- |
| -47, -33 south-east corner | 0 | measured (zero) |
| -32, -34 foot of the tower | -.1 | measured within .2 |
| -50, -2 side steps | -.1 | measured within .3 |
| -47, -15 | 0 | estimated, the hedge hides the foot |
| -47, 29 pillars under the box | 0 | estimated, same reason |
| -4, -24 foot of the yard steps | 0 | guessed |
| 38, -33 north-east corner | 0 | guessed |
| 47, 32 | 0 | guessed |
| 0, 34 west side | 0 | guessed |

The road in the south lies lower towards the west: 0 at its south-east bend, about 1 m less near y -10 (estimated, the two photographs do not agree well there). All walls go 3 m below the zero.

## What is guessed or differs

- **North side:** only a strip of its glass is seen. The wing is the mirror of the south one; its width, recess and longer glass box come from the map.
- **Yard:** the glass wall at its end, the main door with its flat roof and the broad steps are ours. The people at the opening stood before a door that faces a road, so a door on this side is likely.
- **West side:** no photograph. Rows of narrow windows in brown stone, a plain ground floor with one door.
- **Roofs:** the folded roofs are measured at their edges. The skylight is ours, after a light hall with palms seen from inside; so are the machines on the bar.
- In 2014 white pots with small round bushes stood on the terrace. They are left out, and so is the closed umbrella.
- The ramp by the south tower, of which one edge is seen, is left out.

## Numbers

| | triangles | materials | file | hull |
| --- | --- | --- | --- | --- |
| ScienceLibrary | 98,989 | 6 | 7.2 MB | 544 |

Built twice, the same file both times, and `check.py` ends with 0. Given another house (`BakuStateUniversity3.glb`), the check fails as it should: the outline is 16 m off.
