# Ministry of Finance, Samad Vurgun street 83

Folder `finance-ministry/`, name `FinanceMinistry`: the big stone office palace, opened in July 2014 for the Ministry of Finance (Maliyyə Nazirliyi). Pale stone, grooved ground floor, five floors, a steep blue grey roof with round topped windows. In the middle of the front columns in two rows on strong piers, a gable opened by a tall round window, a stair and a timber door more than 6 m high, a roof like a square dome with a round window.

- Place: way 5686332 of OpenStreetMap, lat 40.387406, lon 49.835925, turn -106.1 (counted as in `../first-outlines.json`), x to the right of the front (north), y to the back (west). It replaces **this one map house and nothing else**.
- Zero is the pavement before the front. The height in `at` (25.5) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it. The game's land decides.
- The stair reaches 6.1 m out from the front, over the pavement, not over the street.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/FinanceMinistry.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/FinanceMinistry.glb hit=<dir>/FinanceMinistryHit.glb
      blender -b --factory-startup -P view.py -- <dir>/FinanceMinistry.glb <pictures> front corner left door near back above sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline from OpenStreetMap: front 62.8 m, 69 m deep, a wing behind.
- Edge of the roof 23.5 m (task), top of the steep roof 27.5 m, middle roof 32.3 m, from two street photographs.
- Bays of the front: four, two (set back), one, the middle of 17.6 m, and the same again. Counted on the photographs.
- Door 2.9 m wide and 6.35 m high, tall round windows beside it, piers and stair: from the photographs of the opening, with the people as measure.

## Guesses

- The sides behind their first bays, the rear, the wing: built like the front without its middle, plain at the back.
- The court (28 x 30 m) is real, a photograph shows it, but its size and place are guessed. The glass passage across it as well.
- Boxes on the roof. The name plate beside the door is left out.
