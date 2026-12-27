# Press house, Bülbül avenue 18 (state news agency, newspaper "Xalq qəzeti")

Folder `press-house/`, name `PressHouse`: the plastered corner house of the 1950s on Bülbül avenue and 28 May street, warm orange with white pillars, columns, loggias and a deep portico before a small garden with palms.

It was built in place of the corner house with a dome (way 373755994): no free or readable photograph of that one was found, see SOURCES.md.

- Place: ways 206221698 and 206221701 of OpenStreetMap: **both** map houses are replaced. The second is the left wing on 28 May street (number 2 there); the photograph shows it as part of the same house. lat 40.374849, lon 49.843813, turn 69.7 (counted as in `../first-outlines.json`), x to the right of the front (south), y to the back (east). The front looks on the garden.
- Zero is the pavement. The height in `at` (-23.9) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it. The game's land decides.
- The 18.2 m of the map are too low: measured 24.2 m to the edge of the roof.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/PressHouse.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/PressHouse.glb hit=<dir>/PressHouseHit.glb
      blender -b --factory-startup -P view.py -- <dir>/PressHouse.glb <pictures> photo portico wing right avenue above columns sky=<some .hdr>
      python3 ground.py [list]          ground.json; with `list` also the entry in first-outlines.json

## Sizes

Spot and lens of the large photograph were solved together with the heights (19 points, all within 10 pixels on a picture 2358 wide), with the map outline as the measure. Then pillars, windows and columns were read off it.

- Belt over the small windows 8.75 to 9.7 m, capitals 17.0 m, cornice 20.35 m, roof edge 24.2 m. Five columns 4.6 m apart, 0.95 m before their wall; twelve windows and eleven thin columns over them.
- Portico: 5.2 m deep, cornice 6.2 m, openings 3.95 m. It stands on foot paths, over 5 m from the middle of 28 May street. Its pillars are in the hull, its roof is not.

## Guesses

- The sides on Bülbül avenue (y -26.7 to 25.3, x 24.4) and the end of the right wing go on with the pillars and windows of the front; the yard sides are plain. No photograph shows them. The far part of the right wing hides behind a tree.
- The left sign is half hidden in the photograph ("…ETİ"); "XALQ QƏZETİ" follows from the address of the newspaper. The right one is readable. Shop names, the round badge and the advertising boards are left out.
- The photograph is from about 2008. Colours and shops may have changed. The low granite wall and the screen before the garden are left out.

The bars, plates and round pieces come from the new `kit/barwork.py`; no older building uses it.
