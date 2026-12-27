# Green Bazaar (Yaşıl Bazar)

Folder `green-bazaar/`, name `GreenBazaar`: the market hall near 28 May, long and low, with green glass, dark grey stone plates and four white steel trees along the front.

- Place: way 384863336 of OpenStreetMap, the map house it replaces. lat 40.385580, lon 49.853904, turn -45.4 (counted as in `../first-outlines.json`), x to the right of the front, y to the back. The front looks south-east on the parking.
- Zero is the pavement before the front. The height in `at` (-8.4) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it. The game's land decides.
- The 3.9 m of the map are wrong: the upper edge of the roof is 10.6 m above the pavement, the cloth vaults behind reach 13.9 m.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/GreenBazaar.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GreenBazaar.glb hit=<dir>/GreenBazaarHit.glb
      blender -b --factory-startup -P view.py -- <dir>/GreenBazaar.glb <pictures> photo street near door side back above sky=<some .hdr>
      python3 ground.py [list]          ground.json; with `list` also the entry in first-outlines.json

## Sizes

- Outline 84.0 x 103.8 m from the map; its small notch on the front is left out.
- From one photograph of the front (SOURCES.md), with the 84 m as the measure: trees 19.8 m apart, glass boxes 10.1 m wide, stone up to 7.1 m, fork of the trees at 5.7 m, crown 5.9 m wide, entrance frames 5.4 x 4.9 m, sign disc 2.4 m, name 7.2 m long. Likely right to about 0.5 m.
- Nothing solid stands over a road. The roof reaches 1.35 m over the pavement, 10 m up. The bollards are not in the hull.

## Guesses

- The sides, the back and the roof: no free photograph shows them. The sides go on with stone and glass strip; goods doors and side entrances are placed freely.
- Vaults of white cloth over the back hall are known from inside, their number and height are not. Low gables and skylights over the front hall are guesses.
- The leaf in the green disc is our own drawing, not the sign of the market.

`textures.py` paints what one sees through the doors. The letters of the sign come from the new `kit/fonttext.py` (no other building uses it).
