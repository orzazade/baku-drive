# Radisson Hotel Baku, Azadlıq avenue 1

Folder `radisson-baku/`, name `RadissonBaku`. The former Park Inn by Radisson, beside Park Bulvar: a long tower of grey stone plates and blue-green glass, ten columns of deep windows to Neftçilər avenue, rows of close stone posts above them, a prow with the name, a wide roof plate; behind it a low wing over the driveway, beside it a low hall with a canopy.

- Place: OpenStreetMap way 152192676, turn 336.4: the model's front (-y) looks south-south-east, to Neftçilər avenue; its left end looks to the side street and Park Bulvar. It takes the place of four boxes: 152192676, 715443020 (low hall), 1414182639 and 1414182643 (the two roofs). The outline covers their rings by 0.77 (with the sign of the turn changed 0.13); the rest is the wing over the driveway, which the map does not have.
- Zero is the pavement of the side street; the pavement of the avenue lies at -1. The -20.9 in `at` is **estimated** from the land. Walls go down to -8 m.
- `ground.json` holds the pavement under the canopy and under the roof of the entrance.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/RadissonBaku.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/RadissonBaku.glb hit=<dir>/RadissonBakuHit.glb
      blender -b --factory-startup -P view.py -- <dir>/RadissonBaku.glb <pictures> photo street door entry prow side air back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo` stands about where the photographer stood.

## Is it the right house?

Yes. The name on the tower reads "park inn" in 2015, hotel listings show the Radisson as the former Park Inn, it stands next to Park Bulvar as on the map, and the length and depth of the map fit the photos.

## Sizes and where they come from

- Ten street photos of 2015 were solved together with the length of the map (67.9 by 18.3 m): middle error 2 to 3 pixels of 1920.
- Floors of 3.09 m, the plain band ends at 32.45 m, roof plate 35.25 to 36.5 m, low hall 12.3 m, wing 13.2 m.
- The front was flattened from two photos to count it: ten columns, a stone post in the middle of every opening, the ninth from the right with a wide post, three rows of posts six to a column. The columns stand 6.4 m apart. The two photos alone say 6.6 to 7.0 m; the length of the map allows no more than 6.4.
- The prow stands about .95 m out, right above the entrance.

26,540 triangles, eight materials.

## What is real, what is guessed

- **Name**: the photos show "park inn" upright on the end wall and a sign on the prow that can't be read from the side. Here both say RADISSON HOTEL in plain letters. What hangs there today is unknown.
- **Entrance**: the thin steel roof is on three photos, the V of the glass comes from the map. The doors are guessed.
- **Ground floor of the avenue side**: glass between stone piers on a granite foot with hedges is real; the number and width of the bays near the entrance are guessed.
- **Flag poles**: three stand there, their place is about right. They carry no flags.
- **Yard side**: only its western part is on a photo; the rest repeats it. The far wall of the low hall and its back part are plain.
- The yellow stone house to the right is the Hilton block (way 152192792). It stays a box and stands against the low hall.
- The photos are of 2015.
