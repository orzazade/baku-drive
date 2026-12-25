# Chocolate Tower

The house of flats "Şokolad Tower" on Zərdabi avenue in Baku, opposite the Musabəyov park: a long wing on the avenue, a second wing at a right angle behind it, and between them a garden on the roof of the garages. The end walls carry broad brown and cream stripes that step aside like a folded ribbon.

    nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/ChocolateTower.glb
    nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <folder>/ChocolateTower.glb hit=<folder>/ChocolateTowerHit.glb

`tower.py` holds the two wings front by front, `foot.py` the shops, the garages, the ramp and the garden, `textures.py` draws the plates and the plaster, `view.py` makes the pictures from the photographers' places.

## The right building?

- OpenStreetMap: way 977133720, "Şokolad Tower", flats, 20 storeys, Həsən bəy Zərdabi prospekti, with a supermarket in its foot.
- The estate agent area.az shows the house from the square across the avenue, with its name on the roof; bina.az and menzil sites show the same garden and fronts under the same name, "near the Musabəyov park".
- The photograph from the square was solved for the place of the camera. The 16-storey house 376932397 behind it then lands .3 degrees from where the map has it.

The description in the task does not fit: the corners are not rounded (they are glass), and the house stands on Zərdabi avenue, not on Mikayıl Hüseynov street.

## Year

The photographs are from sales adverts and carry no date. All show the same finished house with the supermarket open and the garden grown; built as in those.

## Place, for the map

| | first guess | right |
|---|---|---|
| at | (-2828.3, 1213.7) | **(-2806.3, 1227.1)** |
| latitude, longitude | 40.38092986, 49.80919909 | 40.381051, 49.809458 |
| turn | -2.6 | **83.9** |

The point is the middle of the whole plot: x = 0 half way along the front, y = 0 38 m behind it. The front (-y) looks west to the avenue. z = 0 is the pavement before the shops; the first guess said 97.9 for its height.

The outline 977133720 on the map (30 by 50 m) is wrong. The photographs give a front of 70.9 m, wings 21.7 and about 16 to 20 m deep, and a second wing that ends 76.6 m behind the front. How sure: the length hangs on a storey height of 3.4 m, taken as usual for such flats; 3.3 m would make everything 3 % smaller. South corner and direction come from the map.

## Sizes

| | metres | from |
|---|---|---|
| front on the avenue | 70.9 | solved |
| end wall | 21.7 | solved |
| shops, two storeys | 8.3 | solved, .5 either way |
| 16 storeys of flats up to the terrace | 3.4 each, terrace at 62.7 | counted, height taken |
| set-back flats, second wing | top at 72.2, two storeys more | solved |
| fins on the front | 2.4 deep, up to 67.6 | solved |
| stripes | 3.17 wide, step every 12 widths | solved from 25 corners |
| garden | 57 by 52, 8.6 above the pavement | solved from the picture taken above it |

2 + 16 + 2 storeys are the 20 of the map.

## What the map needs, in metres of the model

- Take away: 977133720 (this house), 376932416 (an old outline where the garden and the second wing are), 376932434 (one storey, lies across the northern corner of the front).
- Free room: x -36.5 to 40.5, y -40 to 42. The house 373176647 stands 5 m from the ramp (x 45 and more): it stays. So do 376933183 and the garages 376933182 north of the house.
- The service road 376933012 must end before the front (y -40). The ramp starts at x 35.5 to 39.8, y -38: a car can drive up into the garden there; let the paving reach it.
- Paving: grey blocks from the front out to y -45 with parked cars in rows, as in the photographs from the balconies.
- Trees in the photographs: tall dark cypresses and pines, 8 to 14 m, in the strip y -54 to -45 (the map's 376935228 and 376935225), a dozen along the front with gaps of 5 to 8 m; clipped round bushes in the islands of the avenue. Lawn under them.
- The avenue runs at y -60 (its middle on the map). Beyond it lies the square with red and cream paving and lamps with white globes on stone feet.
- Ground at the walls:

| x, y | height | |
|---|---|---|
| -35, -38 | 0 | solved, .5 either way |
| 0, -38 | 0 | solved, .5 either way |
| 35, -38 | 0 | solved, .5 either way |
| 40, -38 | 0 | guessed |
| 40, 0 | 0 to 3 | guessed |
| 40, 41 | 0 to 4 | guessed: the yard behind looks lower than the garden, nobody shows how much |
| 0, 41 | 0 to 4 | guessed |
| -36, 0 | 0 to 3 | guessed |

Walls go down to -3 and the garage walls are closed up to 8.3, so ground up to some 4 m does no harm; it then covers the garage doors.

## Guesses

- Nobody shows the northern end, the northern side and the eastern end. They repeat what the other sides have; of the eastern end only the small balconies at the corner can be seen.
- The outside of the garages and the lower end of the ramp are hidden behind the neighbour: plain plates and doors.
- The foot of the front stands behind trees in every photograph: pillars and glass between them are seen, their number is not.
- On the roof only the terraces, fins, set-back flats and the lift houses of the second wing are seen; boxes of the air conditioning are made up.

## Differs from the photographs on purpose

- The name on the roof is changed to KAKAO EVI, the letters clipped into the hedge, the green sign post and all shop names are left out; coloured boards without words hang over the shops.
- The nets of the football cage are left out: posts and bars only. Play yard and beds are simpler, the flag is missing.
- Glass is closed and painted. The front on the avenue comes out darker than in the photograph, where the low sun shines along it (measured against the cream wall: grey plates .50 of it there, .39 here).

## Checks

Both `check.py` runs were seen: a front of 71.3 m instead of 70.9 fails, the real one passes. Two builds give the same file.
