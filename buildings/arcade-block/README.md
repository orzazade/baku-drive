# High block over a stone arcade, Eldar Tagizade street

Folder `arcade-block/`, name `ArcadeBlock`: fourteen floors of flats over an arcade of round limestone arches in three widths. In front of the arcade a raised terrace with a stone baluster rail, at its left end a garage gate; above it dark red walls with sand coloured pilasters and bands, two stacks of round balconies and open loggias at the corners.

- Place: 40.386516, 49.846546, turn 342.5: the front looks south to the street, x runs up the hill to the east, y to the north. It takes the place of map house 384855590.
- Zero is the pavement. The height in `at` (25.6) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 87 m away). The game's land decides.
- The street climbs along the front, about 2 m from the left end to the right one. Zero is the middle: the floor of the garage lies 1.2 m under it, the terrace 2.3 m above it, the walls go down to 4.6 m under it.
- The planter before the terrace ends 16.4 m in front of the zero; the line of the street runs at 20.2 m.
- `Glazing` is the flats, `Glass` the hall behind the arcade. No lamps. The bank signs, the letters over the arches and the house number are left out.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/ArcadeBlock.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ArcadeBlock.glb hit=<dir>/ArcadeBlockHit.glb
      blender -b --factory-startup -P view.py -- <dir>/ArcadeBlock.glb <pictures> street arches front back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline (29.6 by 26.7 m) from the map, height 54.8 m from the list of the game (18 levels in the map).
- The arches: order and widths (middle ones 5.0 m, then 2.6 m, end ones 3.4 m) from photos 838985870304495 and 3906494492719794, scaled with the length of the front. They show the four from the middle to the right end; the left end is made the same.
- Rail, planter, garage gate with its blue awning, open corner loggia with a red parapet, the round edge over the wide arches: seen in the same two photos.

## Guesses

- Everything above the first floor of flats: the photos stop there, only the dark red wall and dark loggias higher up are seen (167801548579584).
- The sides, the back, the roof, what lies behind the arched windows, the depth of the arcade (3.3 m).
