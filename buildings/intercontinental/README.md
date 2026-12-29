# InterContinental, Zərifə Əliyeva street 31

Folder `intercontinental/`, name `InterContinental`. A hotel of sand stone in the manner of the oil-boom palaces: two towers with big round gables and curved green roofs, a court between them, a low wing with the door, the black canopy and the name.

- Place: OpenStreetMap way 469204315, turn 334.4: the model's front (-y) looks south-east, to Zərifə Əliyeva street; the short left side stands on Bülbül avenue. It takes the place of that box. The outline covers the ring of the map by 0.95 (with the sign of the turn changed 0.45).
- Zero is the pavement before the door; -17.9 in `at` is **estimated** from the land. The walls go down to -1.7 m, not deeper: the way under the street passes below the corner.
- `HeroPane` is the windows, `Glazing` the two half-round ones, `Lamp` the name, the lights under the canopy and the small lamps on the walls (they shine up and down). At night the lamps make this house: give each a patch of light on the wall above and below it.
- `ground.json` holds the pavement before the door.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/InterContinental.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/InterContinental.glb hit=<dir>/InterContinentalHit.glb
      blender -b --factory-startup -P view.py -- <dir>/InterContinental.glb <pictures> photo street door corner air back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo` stands where the photographer stood.

## Sizes and where they come from

- One photograph (in two cuts) was solved with the width of the map, 55.2 m: middle error 6.5 pixels of 1072, 2 to 5 on the near tower, more on the far one.
- A tower is 19.7 m wide, the court 15.8 m; cornices at 6.8, 11.1 and 32.5 m, top of the gables 39.3 m; an upper floor 4.1 m. The list said 20 m.
- The roof, its windows and chimneys, the balustrade above and the court side follow a second photograph, taken from one tower to the other.

## What is seen and what is guessed

- Seen: both fronts, the court side of the left tower as far as the balconies, the low wing, the name, the curved green roof with its windows and chimneys.
- Guessed: the long outer sides (the windows of the court side repeated), the back, the wing at the back of the court, how far the court goes back, the right end of the canopy.

## Still wrong

- The colour of the stone by day: both photographs were taken at night, under warm lamps.
- The carving is made of small lumps; the real garlands, shields and capitals are finer.
- The emblem beside the name is left out on purpose; the flags have no crescent.
