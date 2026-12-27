# Grey concrete house with shell balconies, Azerbaijan avenue

Folder `shell-house/`, name `ShellHouse`: a long front on round columns; at the south-west corner four round balconies stacked over each other round a thin core, over them a rounded wall with an eight-sided window; behind them a grey south wall with windows along its top.

- Place: Place: way 222090623 of OpenStreetMap, lat 40.370505, lon 49.834429, turn 70.9 (counted as in `../first-outlines.json`), x along Azerbaijan avenue (to the south), y to the back (east). It replaces **this one map house and nothing else**.
- Zero is the pavement. The height in `at` (-12.5) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 186 m away). The game's land decides.
- **Not relation 5761207**, which was the first guess: that one stands in a square for walkers, 100 m further east, and no road for cars passes it. The photographs look north along Azerbaijan avenue. They show, in this order, the garage on the right (way 222090624, the garage of Nizami park), this house at its corner, then the low glass shops of the department store (`univermaq/`); on the left the side street and the two stone houses 222090622 and 222090625. This fits the map at way 222090623 only. No sign with the street name is seen, so it is **very likely, not proved**.
- The middle of the avenue is about 14 m before the front. The balconies stand inside the map outline, from 4.4 m up; below them round columns. The hull leaves the walk behind the columns open.
- Materials for the night: `Glass` are the shops behind the columns, `Glazing` are rooms. There are no lamps: none was seen on the house.
- The signs of a bank on the roof and on the wall are left out.
- `ground.json`: the pavement and six trees at the kerb.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/ShellHouse.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ShellHouse.glb hit=<dir>/ShellHouseHit.glb
      blender -b --factory-startup -P view.py -- <dir>/ShellHouse.glb <pictures> avenue corner long above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline: OpenStreetMap, 55.7 x 18.4 m, the south end 8.9 m wide.
- About six storeys: read from the photographs by the readers (the map has no height for this house). Ground floor 4.8 m, floors of 3.6 m, edge 20.5 m, round wall 21.8 m: in proportion from 470954323982911 and 336363114578377.
- Balconies (outer radius 4.3 m, stone band 1.3 m high), core (radius 2.6 m), window strip 4 m and blank wall on the south side: from the same two pictures.

## Guesses

- The long front: trees hide it. Columns, the band over them and a blank strip on top are seen (139056961600951); the seven bays of windows are a guess.
- The north side, the rear, the roof.
- The height itself, about 1.5 m.
