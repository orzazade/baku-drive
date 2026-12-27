# Hall with the curved glass front, Ahmad Rajabli street

Folder `mint-hall/`, name `MintHall`: a hall of four floors of grey blue glass in two bowed halves, over a set-back foot of mint glass with a black belt between them; in the middle a tall eight-sided stair shaft of green glass, on the right a lower flat piece.

- Place: 40.409444, 49.86418, turn 57.9: the front looks south-west to Ahmad Rajabli street, x runs to the south-east, y to the north-east. It takes the place of map house 447093322.
- Zero is the pavement. The height in `at` (25.2) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 494 m away). The game's land decides.
- It was built instead of 306978573 (the stone house on the square): the photos of that one show only its bare concrete frame, none of its walls.
- The stair shaft and its roof stand out 5 m from the line of the front, over the pavement and clear of the street. The map does not draw the shaft.
- Built finished: in the photos of 2014 the mint glass still has its paper on and the pavement is dug up.
- `Glazing` is the floors, `Glass` the hall behind the foot and the stair shaft. No name, no lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/MintHall.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/MintHall.glb hit=<dir>/MintHallHit.glb
      blender -b --factory-startup -P view.py -- <dir>/MintHall.glb <pictures> left front near back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- The outline is the map's; the two halves are drawn as smooth curves, the shaft 6.6 m wide.
- Eave 19.5 m (from the list of the game): foot 1 m, mint glass to 5.7 m, belt, four floors of 3.25 m with a high and a low row each, counted in the photos. Shaft 23.6 m: estimated from the same photos.

## Guesses

- The whole back and its windows, the roof, the doors and the steps under the shaft (in the photos behind fences), the inside of the shaft.
