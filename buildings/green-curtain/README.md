# Office tower with the green glass curtain, Mammad Araz street

Folder `green-curtain/`, name `GreenCurtain`: an office tower: a bowed curtain of sea green glass between two grey stone uprights, a wide stone crown with a band of glass that sticks out over it, an eight-sided point of green glass on the roof, a low round glass bay on the left of the entrance.

- Place: 40.407521, 49.84735, turn -17.2: the front looks south to Mammad Araz street, x runs to the east, y to the north. It takes the place of map house 407723342.
- Zero is the pavement. The height in `at` (37.4) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 968 m away). The game's land decides.
- The round bay stands 4.3 m out to the left of the map outline, in the gap in front of the long yellow house 407723341. The map does not draw it, the photo shows it there.
- No name is on it. The photos show the owner's letters on the band over the entrance; they are left out.
- `Glazing` is the offices, `Glass` the hall behind the entrance. No lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/GreenCurtain.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GreenCurtain.glb hit=<dir>/GreenCurtainHit.glb
      blender -b --factory-startup -P view.py -- <dir>/GreenCurtain.glb <pictures> crossing south near above sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- The outline is the map's, 20.9 x 19 m.
- Height 46 m to the edge of the stone crown, 54.6 m to the top of the roof point: **estimated**. The map says 16 levels. The photos show a light and a dark row of glass for every floor; twenty rows of 1.65 m were laid between the entrance band and the crown. The crown is as high as four rows and the point sticks out over it by about four more, measured in photo 971672186972634.
- The glass front is 14 m wide and bows out by 1.9 m: estimated from the same photo.

## Guesses

- The number of rows behind the low houses (about seven floors are seen from the south, the lowest three from the crossing), the west side (made like the east side), the back, the entrance under the band, the roof behind the point, the bay's side to the yellow house.
