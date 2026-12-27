# Palace with the silver dome, sea road

Folder `sea-palace/`, name `SeaPalace`: a palace of pale stone over the sea road. In the middle a giant arch of glass between groups of three round columns, over it a square brick storey and a large dome with four curved sides; two wings of seven windows with small stone balustrades, a silver roof with round topped windows, corner blocks with small curved roofs; a garden wall of 4 m along the pavement.

- Place: 40.342449, 49.840929, turn -20.4: x runs along the sea to the east, the front looks south-south-east to the sea road. It takes the place of map house 370816533.
- Zero is the pavement. The height in `at` (-11.8) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 429 m away). The game's land decides.
- In 2019 it was still being built. It is shown finished: no scaffolding, the stone clean. The brick of the storey under the dome is kept as brick between stone pillars, as in the photos; it may have been covered with stone later.
- The dome is not round: the photos show four curved sides with sharp edges between them.
- The garden wall belongs to the model and stands 8.6 m before the front, outside the outline of the map; the pavement and the road begin 3 m further out. It goes round both corners for 5 m.
- `Glazing` are the rooms, `Glass` the hall behind the arch and the main door. No lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/SeaPalace.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SeaPalace.glb hit=<dir>/SeaPalaceHit.glb
      blender -b --factory-startup -P view.py -- <dir>/SeaPalace.glb <pictures> road front east arch above sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- 73.8 m long, 20 m deep, the wing behind 22.8 m wide: the outline on the map.
- Eave 19.4 m and the wall of 4 m: given. Floors, dome and roofs: measured in the photos against them, within about half a metre.
- Seven windows in each wing (one of them in the corner block), three roof windows in the dome, three in the brick storey: counted.

## Guesses

- The lantern on the dome (in the photos a bare frame), the porch, the stairs and the gate behind and in the wall, the lowest floor behind the wall, the back and the wing behind, how the side fronts look past their first windows.
