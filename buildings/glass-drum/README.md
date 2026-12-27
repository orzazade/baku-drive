# Shopping house with a round glass drum, Inshaatchilar avenue

Folder `glass-drum/`, name `GlassDrum`: a straight stone foot with shop windows, over it a round drum of glass with a stepped stone rim, a stone block with square windows on each side, the entrance deep in the dark under the drum.

- Place: 40.385677, 49.82368, turn -69.7. x runs along the avenue to the north, y to the back (west). The middle of the drum is x = 0, y = 0. It replaces **three** map houses: 377853525, 377853530 and 377853531.
- Zero is the pavement. The height in `at` (50.7) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 66 m away). The game's land decides.
- The back touches the tower 377853524. The road beside the house (377853523) keeps free; its middle passes 2.4 m from the back corner on the south side, as on the map.
- `Glass` are the shops and the entrance hall, `Glazing` the floors in the drum and in the blocks. No lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/GlassDrum.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GlassDrum.glb hit=<dir>/GlassDrumHit.glb
      blender -b --factory-startup -P view.py -- <dir>/GlassDrum.glb <pictures> crossing street near above sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outlines, drum of 15.4 m radius: OpenStreetMap. Foot about 4 m, top of the rim 13.6 m: read from the photographs by the readers.
- The map gives the two side pieces one floor. The photographs show blocks of three floors there, the south one 9.9 m wide with three windows a floor, the north one narrower with two: built as seen.
- The drum comes 1 m out of the straight foot: where the glass goes down below the stone on both sides of the entrance.
- 84 panes round, three rows of high panes with narrow rows between: counted on the photographs over a part of the drum.

## Guesses

- The south side beyond its first windows, the bar at the back, the roofs with their machines.
- The depth of the entrance (3.6 m) and its doors.
- Left out: the letting board, all names, the fence and the stairs of the parking place before the house.
