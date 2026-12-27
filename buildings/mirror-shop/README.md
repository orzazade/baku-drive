# Shop house with a blue glass wall, Abbas Mirza Sharifzadeh street

Folder `mirror-shop/`, name `MirrorShop`: a shop house at the big crossing. A dark glass ground floor stands back on a low terrace with stairs, over it a white tiled box with a blue mirror glass wall over two floors, fluted copper coloured round columns at the corners and a copper coloured edge.

- Place: 40.394616, 49.801792, turn -97.3: x runs along the street to the north, the front looks east. It takes the place of map house 378647271.
- Zero is the pavement. The height in `at` (120.7) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 1991 m away). The game's land decides.
- The red letters on the roof in the photos are a real shop's name; they are left out. The three small roof lights that stood over them are there and are not lit.
- `Glazing` is the blue glass wall and the windows of the two upper floors, `Glass` the shop. No lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/MirrorShop.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/MirrorShop.glb hit=<dir>/MirrorShopHit.glb
      blender -b --factory-startup -P view.py -- <dir>/MirrorShop.glb <pictures> crossing front near above sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- 17.9 x 11.6 m: the outline on the map.
- 14.0 m to the upper edge (given). The terrace, the ground floor and the glass wall shared out from the photo.
- 11 panes along and 4 up, a window in two floors on each side of them, a double blue stripe: counted.

## Guesses

- The left side has six panes along (seen at a sharp angle), the right side and the back are plain with windows, the exact place of the stairs on the left side, what stands on the roof.
