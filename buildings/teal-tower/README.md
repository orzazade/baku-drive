# Tower of green blue glass, Nizami street behind the old church

Folder `teal-tower/`, name `TealTower`: a curved front of green blue glass over a set back hall of dark granite with round columns, a pier of light stone, a tall strip of glass over a golden round door, a lower lying west part of light stone.

- Place: Place: way 384668009 of OpenStreetMap, lat 40.372057, lon 49.836198, turn -19.1 (counted as in `../first-outlines.json`), x along Nizami street (to the east), y to the back (north). It replaces **this one map house and nothing else**.
- Zero is the pavement. The height in `at` (-11.3) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 241 m away). The game's land decides.
- The middle of Nizami street is about 11 m before the front. The steps of the hall reach 1.25 m out, the sun blades 0.6 m (from 7.4 m up). Nothing hangs over the street.
- Materials for the night: `Glass` is the hall and the entrance (one high room behind), `Glazing` are rooms on the floors. There are no lamps: none was seen. The light bands and the glass wall on the roof edge are `Glazing` too, but have no room behind them.
- `ground.json`: the pavement before the front and two trees.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/TealTower.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/TealTower.glb hit=<dir>/TealTowerHit.glb
      blender -b --factory-startup -P view.py -- <dir>/TealTower.glb <pictures> square street near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline: OpenStreetMap, 43 m along the street, 17 m deep. The map draws the front in steps; the photographs show a curve, so the model has the curve through the same corners.
- Edge of the roof 38.0 m, granite hall to 7.4 m and 2.5 m back: measured on the photographs by the readers. Nine floors of 3.4 m lie between them (thin bands on the photographs).
- One wide window on each floor of the west part, 5.6 x 1 m; blue glass at the corner 4.4 m wide: in proportion from the photographs.

## Guesses

- The rear and the east side below the sun blades: no photograph. Plain stone with windows.
- The roof: three plain blocks.
- The ground floor of the west part: hidden by trees and the church. Plain stone.
- Where one part ends and the next begins along the front, about 1 m: the photographs look from the square, past trees.
- The street before the house: one picture (916828185782085) shows building works there in 2015, so pavement and trees are from the map and free.
- Company signs are left out.
