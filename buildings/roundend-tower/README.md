# Stone tower with round ends, corner of Tolstoy and Gogol streets

Folder `roundend-tower/`, name `RoundendTower`: two high floors of grooved stone with flat pillars, shops and an oval window at the round end; above twelve floors with stone bays, brown windows and balconies.

- Place: way 387087653 of OpenStreetMap, lat 40.373483, lon 49.840419, turn 161.5 (counted as in `../first-outlines.json`), x along Tolstoy street (to the west, where Gogol street begins), y to the back (south). It replaces **this one map house and nothing else**.
- Zero is the pavement. The height in `at` (-13.6) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 326 m away). The game's land decides.
- Tolstoy street is close: its middle is 4 m before the front. Steps reach 0.55 m out, two balconies on the second floor 1.15 m (from 4.1 m up), the stone bays 1.5 m (from 8.3 m up).
- Materials for the night: `Glass` are the shops and the oval window (halls behind them), `Glazing` are rooms, the closed bays too. There are no lamps: none was seen.
- On the photographs it is the stone house on the right behind the barrier of Gogol street. Three more pictures of the list (945249629560195, 210329603916477, 5350262795045266) show another house, unfinished in 2015.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/RoundendTower.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/RoundendTower.glb hit=<dir>/RoundendTowerHit.glb
      blender -b --factory-startup -P view.py -- <dir>/RoundendTower.glb <pictures> street near end above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline 24 m along Tolstoy street, 36 m with the round ends, 27 m deep (map); each end is drawn with six straight pieces, at most 40 cm off the map.
- Ground floor 4.4 m, second floor 4.2 m: from street photographs with people and cars as measure. 14 floors (map), one floor of flats 2.9 m, edge of the roof 43.4 m, wall on it 44.7 m.

## Guesses

- **Everything over the fifth floor**: the photographs end there. The bays go on as below; the top, the floor set back and its roof are free.
- The far half of the front (built the same from both ends), the rear, the east end.
- The oval window on the west end is seen; a second one at the rear corner is free.
