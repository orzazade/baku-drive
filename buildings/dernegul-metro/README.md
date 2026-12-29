# Dernegul metro station, four entrances

The entrances of the metro station Dərnəgül round the big crossing on Suleyman Sani Akhundov street. Three are alike, one is not:

- `DernegulMetro1`, `3`, `4`: a stair under a white roof that swings down to the ground, between walls of blue glass on a brown granite foot. One design, placed three times, each with its own lamps and benches; the air shaft stands beside number 4.
- `DernegulMetro2`: a stone house with tall arches, a balustrade and a glass vault on the roof. The entrance is inside it.

The name of the file tells `build.py`, `check.py` which one is meant:

    nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/DernegulMetro1.glb
    nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <folder>/DernegulMetro1.glb hit=<folder>/DernegulMetro1Hit.glb

One walks into the three glass halls: their floor is open where the stairs to the passages go down. Those stairs and their walls belong to `underpass/`; `WELLS` in `hall.py` holds the four corners of each opening, from `underpass/places.json`. Laid anew there, they have to be read anew here. Nothing reaches deeper than 1.1 m, for the passages run below. Entrance 2 is shut: its passage finds no room.

`hall.py` holds the glass halls, `house.py` the stone house, `textures.py` draws the glass and the paving, `view.py` makes the pictures from the photographers' places.

## The right buildings?

- OpenStreetMap has four points `subway_entrance` with the numbers 1 to 4 (5165707434, 5165707433, 5165707432, 5165707431). They lie on the four first guesses, to the decimetre. It also has the house 306736971, named "Dərnəgül metro stansiyası", two storeys, round entrance 2.
- president.az, 29 June 2011, article 2574 (the opening): photographs of number 1 from outside, of number 4 with the air shaft behind it (point 11025974746 on the map), and of the square in front of number 1.
- report.az, 4 January 2018 (the new bus stops): number 3 from the bus stop west of it, with the stone house 2 behind.
- Wikimedia Commons, "Darnegül - panoramio", 16 November 2011: the stone house from the north. Its own place on the map is wrong by some 260 m; road, sun and the houses behind show where it was taken.

## Year

Winter 2017/18, the newest photograph of a hall: screens switched off, a round sign under them. Details of glass, steel and granite from June 2011. New railway station buildings (2026) stand 60 m east of number 1; nothing of them is in the model.

## Place, turn, size

First guess and what the photographs show (`turn` as in `first-outlines.json`: clockwise; the open front, -y, looks to compass 180 + turn):

| | place (lat, lon) | turn, first guess | **turn, right** | front looks |
|---|---|---|---|---|
| 1 | 40.42563853, 49.86300129, as guessed | 62.0 | **91.0** | west |
| 2 | **40.42482400, 49.86266000**, at (1712.2, 6087.7) | -150.0 | **90.5** | west |
| 3 | 40.42496761, 49.86065822, as guessed | 150.0 | **91.0** | west |
| 4 | 40.42569346, 49.86073357, as guessed | 30.0 | **91.0** | west |

- Zero of the halls is the middle of the hall. For number 1 the lawn, the kerb and the edge of the road in the solved photograph then fall within 1 to 3 m of the map. Numbers 3 and 4 are only sure to about 5 m along their length.
- Number 3 is parallel to the road within 3 degrees (measured in the photograph of 2018), number 1 too (against the edge of the lawn). Number 4 is taken as parallel; the photograph with the air shaft allows 67 to 91 degrees, so this one is the least sure.
- Zero of number 2 is the middle of the house, not the point of the entrance. The path on the map leads to the middle of its west front.

| glass hall, solved from the photograph of 2011 (15 points, about 1 pixel, scale from three standing men) | |
|---|---|
| granite foot | 6.74 x 18.56 m, .82 m high |
| roof in front | 5.63 m, its lower edge 5.13 m; .46 m out in front, .19 m at the sides |
| posts | six on each side, every 2.85 m |
| scale | sure to about 4 percent |

The stone house: 23.3 x 37.7 m (map), 9.35 m to the top of the rail, five bays in front, eight along the side. Height from its bays in the photograph of 2018 (10.4 m) and from the one of 2011 (8 to 9 m): sure to about 1 m.

## Guessed

- The stair below the ground: 20 steps to a dark end 3 m down. No photograph looks down it.
- The top of the white roof: sheets with joints.
- The stone house: only two bays of its west front and part of the north side show. That three arches of the front are open is a guess (one is seen, the path leads to the middle), so are the doors, the south and east sides, the end of the glass vault, the round sign on its post.
- Lamps and benches at 3 and 4: the kind is right, the spots are not measured. At number 1 one lamp and two benches are.

## Colours, against the photograph of 2011

Averages in linear light, same spots, picture from the same place. The photograph is lit brighter (the paving is nearly white), so read each against the roof edge.

| | photo | model |
|---|---|---|
| roof edge, side | .424 .511 .501 | .366 .390 .436 |
| granite, in the sun | .203 .157 .146 | .123 .102 .102 |
| blue glass, high | .105 .261 .594 | .054 .108 .258 |
| blue glass, middle | .050 .140 .362 | .047 .102 .266 |
| blue glass, low | .010 .024 .115 | .025 .045 .107 |
| paving | .656 .664 .620 | .403 .410 .420 |

## What differs from the photographs

- The glass is closed; what one sees through it is painted. It is darker than in the photograph, on purpose.
- The white roof lets light through in reality, so its underside glows. Here it is lit only from outside and is darker.
- The screens are off, as in 2018. The sign is a plain M, no brand.
- Fences with posters (2011), people, shrubs and small trees are left out.

## What the map needs (within 60 m)

Metres of each model: x to the right of the front (south), y to the back (east).

- **Cut the ground open under the halls 1, 3, 4:** x -2.9 to 2.9, y -6.9 to 8.8. The stair goes down there; if the ground stays closed, it lies across the hall as a flat floor and hides the stair.
- **Take out:** way 306736971 (the stone house). The halls are no houses on the map.
- **Paving:** grey and cream blocks, 20 x 10 cm, in slanting waves; the same on all footpaths here (1215808424, 1215808428, 1215808429) and on the squares. In the models of the halls: x -6.5 to 7.5, y -21 to 9.9 (narrower on the right behind); round the house: 9 m in front, 3.2 m on the north, 1.3 m on the other sides. Top at z = 0, kerb 6 cm higher.
- **Lawn:** right of hall 1 from the line (7.5, -13) to (5.9, -6.6) up to the road; south of hall 3; strips between the roads (ways 463048702 to 463048705, 1061160860, 1061160861).
- **Trees seen:** pines 6 to 8 m high left behind hall 1, near (-14, 14) and (-9, 18); rows of young pines and firs, 3 to 5 m, along the footpaths; clipped round shrubs beside the road; small cypresses along the kerb of hall 1.
- **Lamps:** the same iron lamps in rows along all roads here, about every 25 m, 7.6 m high: two arms between the roads, one arm at the footpaths.
- **Walls:** a cream stone wall, about 2.5 m, along the north side of the yard (way 307734934) and south of the road.
- **Free room:** 10 m before each open front. The service road passes 6 m south of hall 1 and turns round its back: keep it off the paving.
- **Bus stop:** shelters stood 35 to 50 m west of hall 3 along the lane 1070879246.
- **Hull:** side walls and roof line, the stair as a block behind a landing of 2.4 m, lamps, benches, the paving as ground.

Ground height, z = 0 is the paving at the front:

| where (halls) | x, y | height | |
|---|---|---|---|
| hall 1, front right | 3.4, -9.3 | -.03 | measured |
| hall 1, front left | -3.4, -9.3 | +.04 | measured |
| hall 1, right side, far end | 3.4, 9.3 | 0, hidden by a hedge | guessed |
| hall 1, lawn at the lamp | 9.8, -3.3 | 0 | measured, 10 cm sure |
| hall 1, 20 m before the front | 5, -30 | 0 to .3 | guessed from the height of the camera |
| hall 3, front | 0, -9.3 | 0 | measured, 10 cm sure |
| hall 3, bus stop, 50 m before it | 0, -60 | 0, less than .5 off | guessed from the height of the camera |
| hall 4, all round | | 0 | guessed |

| where (house 2) | x, y | height | |
|---|---|---|---|
| west front, middle | 0, -18.9 | 0 | guessed |
| the four corners | 11.7, 18.9 | 0 | guessed |
| middle of the north, south and east side | | 0 | guessed |
