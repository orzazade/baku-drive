# Ten filling stations

Folder `filling-stations/`, models `FillingStation1` to `FillingStation10`. One code, one line of numbers for each place (`places.py`). They stand where the map had blocks of flats.

| model | way it replaces | lat, lon | turn | main colour | word on it | roof: underside, upper edge (m) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 455981953 | 40.399434, 49.848368 | -96.3 | green `1a9a45` | AZNUR | 5.0, 6.0 |
| 2 | 439567238 | 40.411264, 49.834332 | -10.0 | dark green `0f5a37` | AZNUR | 5.3, 6.55; small roof 4.9, 5.7 |
| 3 | 307497243 | 40.416571, 49.835578 | 8.6 | red `c8161d` | ODLAR | 5.0, 6.2; small roof 4.7, 5.6 |
| 4 | 307500239 | 40.415932, 49.836632 | 98.8 | red | ODLAR | 5.0, 6.2 |
| 5 | 219869539 | 40.395351, 49.816317 | -56.0 | navy `1c3f86` | ULDUZ | 5.0, 6.1 |
| 6 | 439375305 | 40.417618, 49.845520 | -14.4 | orange `e2701a` | XƏZRİ | 5.0, 6.0 |
| 7 | 423715664 | 40.377621, 49.871768 | -8.8 | blue `1f5f9c` | DƏNİZ | 5.1, 6.4 |
| 8 | 201865712 | 40.378948, 49.882714 | 172.3 | green `1a9a45` | AZNUR | 4.5, 5.6 |
| 9 | own list -117440 | 40.417667, 49.863298 | 159.2 | green `1a9a45` | AZNUR | 4.8, 5.8 |
| 10 | 1185592990 | 40.413859, 49.951791 | 30.2 | green `1a9a45` | AZNUR | 5.0, 6.0 |

x to the right of the front, y to the back, z up; zero is the forecourt at the given point. The turn is counted as in `../first-outlines.json`. **The height in `at` there is estimated**: height of the land
from open-meteo.com, shifted by what the other buildings of the list differ from it (they scatter by several metres). The land of the game decides.

    nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/FillingStation3.glb       the name says which one; all=<dir> builds all
    nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/FillingStation3.glb hit=<dir>/FillingStation3Hit.glb
    ./run.sh <dir>                                                                                          builds and checks all ten, 30 s
    blender -b --factory-startup -P view.py -- <dir>/FillingStation3.glb <pictures> street left right close above sky=<some .hdr>
    python3 ground.py [list]                                                                                ground.json; with `list` also the entries in first-outlines.json

## Roofs over lanes

At 1, 2, 4, 7 and 8 OpenStreetMap has a side lane that runs under the roof (tagged `covered=yes`, at 1 the whole house as `layer=1`). There the roof reaches over the lane, as in reality: 4.4 m and more are free under it, and nothing else
stands within 2.1 m of the middle of the lane. The roof is not in the hull, so no car can touch it. Who wants the roof to end before a lane changes the four numbers in `roofs`.

Solid in the hull: islands (15 cm high), pumps, posts, shop, car wash, price board. Between the islands 2.2 m and more are free on both sides of each pump; the check looks at that.

## Names for the night

At 10 the shop window is called `Glass` (one hall behind it), the lamps under the roof and the shining prices `Lamp`. The other nine keep `HeroPane`, `HeroLamp` and `HeroGlow`; `night=True` in `places.py` changes them too.

## Where the sizes come from

- Outlines and turns: OpenStreetMap. Roofs keep inside the outline of the way.
- Heights of 7 and 8, colours of 1, 7, 8: given with the task, read there from street photographs of 2015. Height of 1: "5 to 6 m" from the same.
- Dark green edge with thin white lines, polished round posts, small extra roof for diesel, green car wash (2): press pictures of another Azpetrol station.
- Red edge, white narrow ends with three strokes, white square posts with a red strip, red band over a glass shop, price board (3, 4): press picture of another Lukoil station.
- Pumps, islands and kerbs: usual sizes (island 6.2 by 1.15 m, pump 2 m high).

## Guessed

- **No free photograph of these ten places was found.** How pumps, shop and price board are spread over each yard is a guess that fits the outline and the lanes.
- Colours of 5 (IST Petrol) and 6 (X-Petrol).
- Colour of 10: given with the task. Its shop strip and roof follow the two parts of the outline in OpenStreetMap; the nearest building of known height is 3 km away, so its height is the least sure.
- Everything at 9 but the outline of the roof and its colour.
- Prices, all words and the eight-pointed star are invented. No real mark is shown.

## Colour

Painted sheet has no picture; its colour lies on the corners. White `d9dad6`, posts `9a9d9c`, the main colours as in the table, a little darker at the foot and in corners. Shop windows are dark tinted glass, the goods behind them dim.
`HeroLamp` (lamps under the roof) and `HeroGlow` (digits) shine by themselves.

## Around it

`ground.json` holds the ten yards as asphalt, all of it open to cars. No trees: OpenStreetMap has none on the yards.

## Numbers

17,000 to 59,000 triangles, 5 or 6 materials, 1.3 to 3.8 MB each, hull at most 324 triangles. All nine checks end with 0. `spoil=lane`, `spoil=roof` and `spoil=lamps` make the check fail.
