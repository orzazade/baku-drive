# Palace of Haji Zeynalabdin Taghiyev (National Museum of History), Taghiyev Street 4

Folder `taghiyev-palace/`, one model `TaghiyevPalace`: the whole block of 1895 to 1896, rough cut stone below, gabled windows above, four towers with bell-shaped roofs and two tall halls along Taghiyev Street, cut corners with a balcony or a glazed iron bay.

    nice blender -b --factory-startup --python-exit-code 1 -P taghiyev-palace/build.py -- out=/tmp/TaghiyevPalace.glb
    nice blender -b --factory-startup --python-exit-code 1 -P taghiyev-palace/check.py -- /tmp/TaghiyevPalace.glb hit=/tmp/TaghiyevPalaceHit.glb

| | |
|---|---|
| Triangles | 346,712 (hull 172) |
| Materials | 7: `Stone`, `Paint` (window wood, shutters, pipes), `Glass` (all panes and nothing else), `Frame` (iron rails and bays), `Metal` (roofs), `Pave`, `Dark` |
| File | 23.5 MB |

## Place

Zero of the model at x -202.98, y -59.96 in the map of the game, turn 50 (the front looks to Taghiyev Street, compass 230). x runs to the south-east, y to the back. Outline: OpenStreetMap, ways 176305749 (Taghiyev Street 4) and 176305746 (Abdulkarim Alizade Street 12). They are two halves of one house: the photos show the same front run on over both, and the street signs at the west corner say so too.
Zero height is the pavement at the south corner. All four streets are taken as flat; the walls go down to -3 m.

## Measured

One photo of the south corner, solved with the outline (18 pixels off in a picture 1920 wide). Heights are good to about half a metre.

- Front 79.8 m, back 80 m, sides 29.7 and 34.4 m, corners cut over 4.7 to 5.2 m
- Rough stone to 4.65 m, balcony floors 5.75 m, windows 6.45 to 9.1 m, roof edge 12.85 m, carved blocks on the corners to 15.5 m
- Halls 16.6 m, towers 17.8 m, their roofs to 22 m, spikes to 27 m
- Four towers 3.6 m wide, between them two halls with four arches each; order of windows, balconies and bays on the front, the south-east side and the two street corners
- Colours (red, green, blue of 255): stone in the sun 164, 153, 107, in the shade 146, 133, 81 on a photo with a yellow cast. The model gives 199, 187, 170 under its own sky; stone on the corners .500, .405, .265 linear

## Guessed

- The side to Mammadaliyev Street is on no photo: gabled windows in the same rows, four small balconies
- The middle of the front with the door: trees hide it on most photos, so the porch and the three windows over it are loose
- North corner like the west one, east corner like the south one
- Depth of the towers and halls behind the front, all roofs, the yard

## What lies round it (`ground.json`)

Slabs along all four streets, 3 to 4 m wide. No trees are given: on the photos planes stand along Taghiyev Street, but their places are not known. Within 60 m: houses of two to four floors on the far side of every street.

## What still differs

- Carvings have the right parts in the right place, not their own pattern; the portrait at the west corner is a plain head
- The cut stone beside the windows of the upper floor is flatter than on the photo
- All shop doors are shut with roller shutters, as on the photos of 2013 and 2020
