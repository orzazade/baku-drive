# Cream stone office house, Hasan bey Zardabi avenue

Folder `cream-wings/`, name `CreamWings`: an office house of cream stone. Two wings with high arched windows in the ground floor and grooved flat pillars, in the middle three floors of dark glass that stand out over four round columns, over the glass a wavy edge with nine small arched windows, a dark steep roof with arched dormers, a stone fence with iron bars along the pavement.

- Place: 40.403138, 49.806333, turn -61.2: x runs along the avenue to the north-east, the front looks south-east. It takes the place of map house 252283693 (the map says three floors; it has a high ground floor, three floors and one under the roof).
- Zero is the pavement. The height in `at` (115.7) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 1725 m away). The game's land decides.
- The fence stands 10 m before the house, on the avenue side of the small road that the map shows between them. The wide gate at x -19.6 to -12.4 is open, where that small road leaves the yard.
- `Glazing` is the glass front of the three floors, `Glass` the entrance hall. No lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/CreamWings.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/CreamWings.glb hit=<dir>/CreamWingsHit.glb
      blender -b --factory-startup -P view.py -- <dir>/CreamWings.glb <pictures> street front near above sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Length, depth and the wing behind: the outline on the map, 42.1 m along the avenue, 20.8 m deep, the wing 16.5 m wide.
- Eave 17.6 m (given). Ground floor 6.5 m and three floors of 3.45 m: counted and shared out from the photos.
- Two groups of two windows in each wing, three bays of glass, four columns: counted.

## Guesses

- The right wing is like the left one (seen only in part), nine small windows over the glass (six are seen), the back and the sides, the depth of the hall behind the columns, the line of the fence (within about 3 m).
