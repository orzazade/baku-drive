# Sheikh Ibrahim mosque, Asaf Zeynalli street, old town

Folder `ibrahim-mosque/`, name `IbrahimMosque`: the small mosque of 1415. A low wall of old yellow stones with four flat pilasters, two windows closed by stone lattice under carved ogee arches, a pointed door with a wooden lattice on two steps, a carved panel over it, a cornice and two stone water spouts.

- Place: 40.364658, 49.83452, turn -1.0: x runs along the street to the east, the front looks south. This is number -600244 of the game's own list; the house is not drawn on the map.
- Zero is the pavement. The height in `at` (-12.3) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 82 m away). The game's land decides.
- How the house was found: Wikidata lists the mosques of the old town with a free picture each; the picture of the Sheikh Ibrahim mosque (Q12848542) shows the same door, windows, spouts and neighbours as the street photos. Its place there is 40.364678, 49.834544; the model is set 3 m south-west of it, so that its front stands at the edge of the street and its back meets the house behind.
- The front is 11 m (given). In the straight front photo the wall is 0.43 of its length high: 4.8 m, not 6.8 m. The houses behind it stand higher.
- The writing on the panel and on the small plate is a made-up pattern of strokes, not a text. The number plate is blank.
- `Glass` is the dark hall behind the lattices. No lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/IbrahimMosque.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/IbrahimMosque.glb hit=<dir>/IbrahimMosqueHit.glb
      blender -b --factory-startup -P view.py -- <dir>/IbrahimMosque.glb <pictures> front street door window above sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Everything on the front (pilasters, windows, frames, door, cornice, spouts, steps): measured in the front photo, scale 11 m for its length. The door is then 1.8 m high and each step 0.18 m, which fits.

## Guesses

- The depth (5 m), the sides, the back and the flat roof: other houses stand against them. How deep the lattices lie.
