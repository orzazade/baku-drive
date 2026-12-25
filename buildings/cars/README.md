# Cars of Baku

23 kinds of vehicle in one file, `Cars.glb`, for the roadsides of the game. Everything is made by the code here: shapes, paint, glass, plates. Drivers pass them at 3 to 10 m.

| Name | What it is | Length × width × height, m | Triangles | Plate | Parked, % |
|---|---|---|---|---|---|
| SovietSaloon | boxy four-door, four square lamps on a tall grille, chrome and black bumpers | 4.16 × 1.86 × 1.44 | 113,052 | 00-SV-107 | 1.3 |
| SmallSaloon | small modern four-door, the common one | 4.39 × 2.02 × 1.49 | 121,984 | 00-HT-702 | 17.7 |
| BigSaloon | rounded German-type saloon of the nineties, four oval lamps | 4.77 × 2.04 × 1.43 | 120,908 | 00-BE-190 | 4.9 |
| Offroader | upright five-door off-roader, spare wheel on the back | 4.65 × 2.21 × 1.86 | 133,966 | 00-FR-377 | 4.4 |
| SovietSaloonOld | older boxy four-door, four round lamps, much chrome | 4.14 × 1.83 × 1.44 | 116,016 | 00-KH-046 | 0.6 |
| ModernSaloon | large modern four-door, chrome window line | 4.85 × 2.13 × 1.49 | 133,250 | 00-GM-461 | 23.3 |
| Crossover | middle-size crossover, grey plastic round the wheels | 4.49 × 2.18 × 1.63 | 137,888 | 00-CE-905 | 9.4 |
| Van | minibus with windows, black bumpers, a dent | 5.03 × 2.23 × 1.89 | 153,330 | 00-VT-229 | 1.9 |
| LondonTaxi | the purple cab | 4.55 × 2.07 × 1.81 | 110,872 | 00-LT-118 | 0 |
| CityBus | twelve metres, three doors on the right | 12.03 × 2.93 × 3.12 | 181,912 | 00-BU-300 | 0 |
| BudgetSaloon | plain saloon, steel wheels with caps | 4.41 × 2.00 × 1.50 | 116,598 | 00-BK-318 | 8.6 |
| ExecutiveSaloon | large saloon of the two thousands | 4.83 × 2.12 × 1.47 | 120,120 | 00-ZE-311 | 9.0 |
| Hatchback | five-door hatchback | 4.21 × 2.09 × 1.48 | 118,632 | 00-FT-586 | 3.9 |
| CityHatch | very small five-door, round lamps | 3.51 × 1.75 × 1.48 | 98,940 | 00-MT-073 | 1.5 |
| SmallCrossover | small crossover, roof bars, thin day lamps | 4.28 × 2.09 × 1.64 | 135,266 | 00-RC-640 | 5.2 |
| BigOffroader | big off-roader, chrome, seven seats | 4.96 × 2.36 × 1.92 | 137,990 | 00-LX-808 | 3.6 |
| SovietEstate | estate, black bumpers and grille, rust, roof rack, two dents | 4.14 × 1.86 × 1.49 | 138,317 | 00-EH-204 | 0.5 |
| SovietOffroader | short two-door off-roader | 3.82 × 1.91 × 1.61 | 112,076 | 00-NV-121 | 0.6 |
| FamilyVan | people carrier with roof bars | 4.63 × 2.10 × 1.68 | 135,450 | 00-OD-857 | 1.4 |
| DeliveryVan | high closed van, grey bumpers, two dents | 5.88 × 2.35 × 2.56 | 163,833 | 00-DV-435 | 0.9 |
| Pickup | four-door pickup, covered bed, hoop | 5.38 × 2.16 × 1.76 | 127,054 | 00-PK-694 | 0.8 |
| SmallLorry | small lorry with a box | 5.26 × 2.14 × 2.80 | 94,282 | 00-LK-952 | 0.5 |
| WhiteTaxi | white taxi, sign on the roof, chequered strip | 4.49 × 2.05 × 1.63 | 116,124 | 00-TX-512 | 0 |

Together 2,937,860 triangles, 87.9 MB. The width goes from mirror to mirror; the body alone is about 0.3 m narrower.

## Use in the game

- One mesh per car, with the name above. The origin is on the ground in the middle. The nose looks to −Y in Blender, +Z in glTF.
- Two material slots: the paint (`TintPaint`; `CabPurple` on the cab, `TransitRed` on the bus) and `Fittings` for all the rest. Both read the same two 4096 maps inside the file: colour, and occlusion, roughness and metal together. Nothing is transparent.
- `TintPaint` is multiplied by one of the colours in `cars.json`; turn sRGB into linear first. Dust, rust and rain marks are in the map and stay under every colour. A `fixedSrgb` car always has that colour: cab, bus and white taxi. These three have 0 % and are placed by hand.
- `halfPavement` says that a kind may stand with two wheels on the pavement. Only for narrow streets and yards.
- The three doors of the bus are on its right side, −X in Blender.

## Build, check, look

```sh
blender -b --factory-startup --python-exit-code 1 -P build.py -- out=Cars.glb      # 75 s, four Blenders at a time
blender -b --factory-startup --python-exit-code 1 -P check.py -- Cars.glb          # 25 s, ends with CARS OK and 0
blender -b --factory-startup -P views.py -- Cars.glb Van "(248,247,241)" /tmp/pictures -40,4,30,1.5 -40,10,45,1.5
```

`build.py -- only=Van free=1 out=/tmp/van.glb` makes one car and prints its size without comparing it with `cars.json`. Two builds give the same file.

`check.py` looks at names, sizes, shares, budgets (200,000 triangles a car, 250,000 the bus, 100 MB), maps, materials, normals, double faces, wheels on the ground and the side of the bus doors. It also looks at each car from six slanted sides: at most 0.3 % of what is seen may be the back of a face, which finds holes. It has failed on real mistakes: holes in the floors of six cars, and bus doors counted on the wrong side.

## How a car is made

- `skin.py`: a car body is two smooth surfaces, the lower body and the cabin. Doors, bonnet, lamps and panes are cut out of them, so the reflections run on across the gaps. Every edge is rolled over and folded in.
- `car.py`: what all have: arches, floor, lamps, plates, mirrors, wipers, handles, dents. `wheels.py`: tyres with tread and 15 kinds of rim. `shapes.py`: small parts. `atlas.py`: the painted maps. `glb.py`: writes the file.
- `models.py`, `compact.py`, `german.py`, `soviet.py`, `heavy.py`: the numbers of each car.

## Decisions of taste

- No car copies a make. Proportions follow a type, lamps and grilles are our own, and there are no badges.
- The windows are painted. A small ray tracer in `atlas.py` looks into a simple cabin with seats, wheel and the far windows, and that picture lies on the pane. The glass is smooth, so the game's sky lies on it. The view inside does not shift when you drive past.
- Papers behind the windscreen: a parking slip, on some a second one.
- Plates follow a photograph of the real plate since 2011: the flag, "AZ" in a frame below it, then the number. The real plate has no blue strip, so ours has none. Region 00 does not exist, so no plate can belong to anybody. Each kind has one number, front and back.
- Wear: dust on sills and lower doors, brown dust on the rims, faded paint and rust on the Soviet ones, dents on the minibus, delivery van and estate. A dent is on one side only.
- White taxis are common in Baku, so there is one beside the cab.

## Shares

They start from 164 vehicles counted in the local survey, section C. The old groups are split over the new kinds by estimate: saloons stay the largest part, white, black and silver the usual colours. Nobody counted the new kinds one by one. The shares add up to 100.

## What still differs from photographs

- Large flat sides are a little too even. Real sheet has small waves, and more sharp pressed lines on new cars.
- Lamps are simpler inside.
- Many real cars in Baku have almost black side windows; ours are all clear enough to see the seats.
- All cars of a kind share one plate, one set of dents and one pattern of dirt.
- Front wheels all point straight ahead.
- The pictures were made in Blender. The look in the game, with its light and its small versions for far away, is not checked here.
