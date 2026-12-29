# State Theatre of Young Spectators, Nizami street 72

Folder `young-spectators/`, name `YoungSpectators`. An arcade of eight thick silver columns before a black wall with a strip of coloured stones and glass doors. Above it black glass, bundles of silver tubes and a stepped silver crown with round drums, big ones at the corners, a round bay in the middle. At the left end a round glass lift tower with a white truss, behind everything the glass stage house with its rounded edge.

- Place: OpenStreetMap way 179120750, turn 203.38: x runs along Nizami street to the west, y to the back (south). It takes the place of that box.
- Zero is the pavement at the columns. The height in `at` (-17.0) is **estimated**: land of open-meteo.com, shifted by what the finished buildings round it differ from it. The game's land decides. Walls and columns go down to -3.2 m.
- `Glazing` is all glass. `Lamp`: 14 small lights in the ceiling of the arcade.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/YoungSpectators.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/YoungSpectators.glb hit=<dir>/YoungSpectatorsHit.glb
      blender -b --factory-startup -P view.py -- <dir>/YoungSpectators.glb <pictures> photo drive door back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo` stands where the photographer stood in 2009.

## Sizes and where they come from

- Shape: two photos of 2009 solved together (the lens is written in the files). The marks fit within about 5 of 1920 pixels, so the parts are right against each other.
- True size: the photos do not give it. The old house to the left and the way 10 m to the right of the theatre leave about 48 m for tower and colonnade: that gives columns 5.4 m apart, a crown at 16.3 m and the stage house at 26 m (the list of the game said 27 m). People in the photos say it could be up to a tenth bigger.
- **Not the outline of the map**: OpenStreetMap draws a middle part 21.5 m wide that stands out 6 m. The photos show a straight colonnade over the whole front. It stands out 6 m before the old house to the left, as the photos show, 9 m from the middle of Nizami street.

## Still wrong, or guessed

- The back, the right side behind the stone strip and the roof are guessed: plain plaster, small windows, red metal.
- The old stone house to the left is another house of the map (177428532) and is not here. In the photo it touches the truss.
- The orange letters are from a photo of 2025 that shows no more than the letters: that they are on the right side is likely, not sure. The black board is from photos of 2009 and 2011; nobody checked that it still stands.
- Posters behind the glass and the neon mask of the cafe are left out.
