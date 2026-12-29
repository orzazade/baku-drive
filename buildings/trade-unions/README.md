# House of the Trade Unions, İstiqlaliyyət street 13

Folder `trade-unions/`, name `TradeUnions`. The long pale stone house beside the Nizami museum, thirteen bays wide: shop windows under flat arches between piers with deep joints, a low floor of small paired windows with carved brackets, three floors between tall fluted pillars, a wide cornice, an attic with round ornaments, a flat dark roof edge. In the middle two columns carry a stone balcony over the door. Small lamps shine up and down the pillars.

- Place: OpenStreetMap way 133641456, turn 198.72: x runs along the front to the west, y to the back (south). It takes the place of that box.
- Zero is the pavement at the door. The height in `at` (-14.8) is **estimated** from the Nizami museum next door. The game's land decides; the walls go down to -3.2 m.
- `Glazing` is every window, `Lamp` the small lamps over and under the belt.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/TradeUnions.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/TradeUnions.glb hit=<dir>/TradeUnionsHit.glb
      blender -b --factory-startup -P view.py -- <dir>/TradeUnions.glb <pictures> photo drive door corner back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo` stands where the photographer stood.

## Sizes and where they come from

- Outline from the map. Heights and bays from one evening photo of the front, its camera solved from the windows and the ends of the front on the map; the marks fit within about 5 of 2212 pixels. A height can be wrong by half a metre.
- Cornice 22.4 m, roof edge 26.8 m.

## Is it this house?

The photo is called "Building of Constitutional Court in Baku", and the court is the house behind this one. But the place written in the photo is the north-west corner of this house, and the camera solved from this front lies within 5 m of it. So it shows this front.

## Still wrong, or guessed

- **The photo is from an evening in February 2014.** The colour by day is a guess: pale stone, as on the piece of the west side seen behind a taxi in a photo of 2015. What the shops look like today is not known.
- **The west side to İstiqlaliyyət street and the east side are guessed**: the order of the front with seven bays. A photo of the west side is what the house needs most.
- The yard and the back are plain rows of windows, guessed.
- Carved leaves, the brackets between the small windows and the round ornaments of the attic are simple blocks here. No letters: none can be read in the photo.
- The left end of the front is far away and dark in the photo; it is built like the right end.
