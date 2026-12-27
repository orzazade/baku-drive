# Rich old house, 28 May street 7

Folder `may-house/`, name `MayHouse`: a stone house of 1896. Three bays between tall fluted columns stand in the middle, under a curved gable with a shield; a long iron balcony runs before them. Wings with grooved stone and balconies, a blue grey tin roof with round dormers, shops on the street.

- Place: way 206867496 of OpenStreetMap, lat 40.375478, lon 49.845411, turn 154.0 (counted as in `../first-outlines.json`), x to the right of the front (south-west), y to the back (south-east). It replaces **this one map house and nothing else**; the houses on both sides touch it.
- Zero is the pavement. The height in `at` (-12.1) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 78 m away). The game's land decides.
- The long balcony reaches 1.7 m over the pavement, not over the street.
- Materials for the night: `Glass` is a shop (one hall behind it), `Glazing` are rooms, `Lamp` are the four small lights on the piers.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/MayHouse.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/MayHouse.glb hit=<dir>/MayHouseHit.glb
      blender -b --factory-startup -P view.py -- <dir>/MayHouse.glb <pictures> photo front near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline from OpenStreetMap: 27 m on the street, 42 m deep.
- Heights from one photograph, with the camera worked out from the columns and the width of the house: long balcony 5.6 m, second floor 11 m, edge of the roof 17.0 m, gable 21.6 m. They can be wrong by about 1 m.
- Middle 12.3 m wide, bays 4 m.

## Guesses

- That this map house is number 7: the photograph's own place lies across the street from it, and its middle with two windows on each side fills the 27 m. The map has no number.
- The left wing is the right one turned round: the photograph shows only its edge.
- The carving is simpler than the real one: leaves, fruit and shields are plain bodies, the small figures between the windows only show their mass.
- Side walls, rear, the flat roof behind and the chimneys.
