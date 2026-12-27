# Long tower with rounded ends, Ataturk avenue

Folder `round-court/`, name `RoundCourt`: three wings round a court: two storeys of jointed limestone with doors below and tall round arches above, a heavy ledge that carries the flats out over them, twelve floors with open loggias, round corners of solid bands with set-back windows.

- Place: 40.416785, 49.845417, turn -88.7: the front looks east to Ataturk avenue, x runs to the north, y to the west. It takes the place of map house 300203715.
- Zero is the pavement. The height in `at` (39.4) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 1753 m away). The game's land decides.
- The model stands on the map outline; the drive of the photos lies some 25 m south of it.
- Built finished: in 2015 the arches had no glass and some doors were bricked up. The low red shops in the photos are the neighbour 307497291.
- The court is open to the south, as on the map, and the service road there stays free. The upper floors stand out 1 m over the foot, inside the map outline.
- `Glazing` is the flats and the rooms behind the arches, `Glass` the shops. No names, no lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/RoundCourt.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/RoundCourt.glb hit=<dir>/RoundCourtHit.glb
      blender -b --factory-startup -P view.py -- <dir>/RoundCourt.glb <pictures> avenue arches corner court sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- The outline is the map's: 82 m along the avenue, 72 m deep, the corners drawn as smooth curves.
- Height 49 m (from the list of the game). Foot 9.3 m with its ledge, then twelve floors of 3.2 m: the ledge is estimated from the doors and a man in the photos. The map says 16 levels, that would be 3 m a floor.
- Openings of the foot every 5 m: counted in photo 2943701235897506, checked against the length on the map.

## Guesses

- The upper floors to the avenue: the photos show them from below and from afar, their windows and loggias are laid in one repeated pattern.
- The north side, the west wing, the court, the roof; the round corners there are made like the south-east one, which the photos show.
