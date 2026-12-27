# Curved concrete house of the design institutes, between Zardabi avenue and Moscow avenue

Folder `shield-institute/`, name `ShieldInstitute`: a long bent office house of ten floors in bare concrete. Its front carries nine rows of cast shields, round below and each with a hook, before bands of dark windows; a tall blank stair block stands before the middle; thick end walls rise over the roof; a thin mast.

- Place: 40.402745, 49.807584, turn -7.0: x runs along the house to the east, the front looks south to its yard. It takes the place of map house 278969022.
- Zero is the pavement. The height in `at` (106.7) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 1800 m away). The game's land decides.
- The front with the shields is the SOUTH side. The photos were taken driving north-west on Moscow avenue and show the house on the left, with the outward bend, the stair block (x -13 to -3) and the east end wall; on the map only the south side bends outward and has a block there.
- The house with the blue glass and the long upright strips at the left edge of picture 811834052792463 is another house further south. Upright slats are therefore not on the front; they are used at the back, which no photo shows.
- `Glazing` are the offices, `Glass` the door in the stair block. No lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/ShieldInstitute.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ShieldInstitute.glb hit=<dir>/ShieldInstituteHit.glb
      blender -b --factory-startup -P view.py -- <dir>/ShieldInstitute.glb <pictures> avenue front near west above sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- 76 m from end to end, 13 m deep: the outline on the map, its corners made into smooth curves.
- Roof edge 36 m (given), ten floors (map) of 3.55 m. End walls about 2.7 m and the stair block about 3.4 m higher: measured against the floors in the photos.
- 13 shields a floor east of the stair block and 7 west of it: about 3.2 m each, from the ratio of width to height in the clearest photo.

## Guesses

- The back with glass bands and upright slats, the height of the round hall at the back (8.2 m), the ground floor (trees hide it), the narrow windows and the door of the stair block, the exact form of the cast pieces.
