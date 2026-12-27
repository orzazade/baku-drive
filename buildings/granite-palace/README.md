# Stone palace office, Azerbaijan avenue and Nigar Rafibayli street

Folder `granite-palace/`, name `GranitePalace`: a palace of light stone. A foot of rough blocks with barred windows, tall flat pilasters, blind arches over three floors, a cornice on brackets and an arched floor over it; a middle part set back with the main door under a plain shield; a terrace of red granite with a hedge, wide steps and four lamp pillars; an iron fence with cast swags along the side street.

- Place: 40.37085, 49.833357, turn -109.0: x runs along the avenue to the north, the front looks east, the left side is the side street, which climbs to the west. It takes the place of map house 5666982 (a relation: outer ring 380450171, yard 380450166).
- Zero is the pavement. The height in `at` (-2.4) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 99 m away). The game's land decides.
- The main cornice is at 19.6 m, as given. But a photo from the avenue (1947620685387322) shows one more high floor over it, with arched windows: the upper edge is at 25.3 m. If the game has only 19.6 m for this house, please take 25.3.
- Terrace, steps, lamps and fence belong to the model and stand outside the outline of the map: the terrace 6 m before the front, the fence 5.5 m beside the left side. The fence wall climbs 0.28 m with every panel and goes down to -3.3 m, for the slope.
- It is a public office; no name and no real coat of arms is on it, the shields are plain.
- `Glazing` are the rooms, `Glass` the main door, `Lamp` the white balls of the lamp pillars.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/GranitePalace.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GranitePalace.glb hit=<dir>/GranitePalaceHit.glb
      blender -b --factory-startup -P view.py -- <dir>/GranitePalace.glb <pictures> avenue front near side above sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- 37.1 x 55.0 m: the outline on the map.
- 5 m foot, cornice, arches, window rows and the upper edge: measured in the photo from the avenue against the given 19.6 m and against a person in the picture (both agree within a metre).
- Four windows in each front block, a middle part set back, wide steps, wall and lamps: counted in the photos. Granite wall 1.65 m, its courses from the photos.

## Guesses

- The middle part of the front (only its edges are seen), the door, how the arches repeat on the side street, the back, the north side and the yard (plain windows in the same rows), the lamps' exact places, the slope of the side street.
