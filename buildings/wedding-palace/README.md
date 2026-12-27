# Yellow wedding palace beside Moscow avenue

Folder `wedding-palace/`, name `WeddingPalace`: a wedding palace of yellow stone. Four floors that step out over each other, a row of thirteen narrow windows, over it five round topped windows with white bars and a low gable, large blue roof letters on an iron frame, a paler side with pairs of windows.

- Place: 40.405235, 49.806258, turn -114.6: x runs along the avenue to the north-west, the front looks north-east. It takes the place of map house 170078074.
- Zero is the pavement. The height in `at` (115.7) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 1504 m away). The game's land decides.
- The roof letters say `ŞADLIQ` and `SARAYI` (wedding palace, a kind of house). Between them stood a name in red; it can't be read in the photos and is left out, the frame goes on through the gap. The word `RESTORAN` (restaurant) runs down the left corner. No letter is lit.
- `Glazing` are the halls on the floors, `Glass` the front door. No lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/WeddingPalace.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/WeddingPalace.glb hit=<dir>/WeddingPalaceHit.glb
      blender -b --factory-startup -P view.py -- <dir>/WeddingPalace.glb <pictures> avenue front near above sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- 23.7 x 30.4 m: the outline on the map, for the two upper floors.
- Eave 14.5 m (given), four floors: counted, 3.4 to 3.95 m each.
- Windows of the two upper floors of the front: counted and placed from the photo.

## Guesses

- The second floor and the ground floor are half hidden by trees: groups of three windows, four arched windows and the door. How far they stand back (0.75 and 1.35 m). The pale side is seen for its first six metres and goes on the same way. The back, the side to the neighbour and the roof.
