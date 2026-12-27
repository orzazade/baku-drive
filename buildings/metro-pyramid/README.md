# Glass pyramid of the metro station İçərişəhər

The way in at the old town: a triangle of glass that rises from the kerb to a tip 14 m high, a front of eight doors in a notch, a porch on four steel columns. It stands alone here, for the city before the metro runs.

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/pyramid/IcherPyramid.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/pyramid/IcherPyramid.glb hit=/tmp/pyramid/IcherPyramidHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/pyramid/IcherPyramid.glb /tmp/pictures driver near door above behind square porch right wall sky=<some .hdr>
```

`build.py` needs the folders `metro-icherisheher/`, `metro/` and `kit/` beside this one: hall, glass and porch are made by `metro-icherisheher/icher_top.py`, nothing is copied. A change there changes this model too.
`gpu=OPTIX` and `quick` are for trials. `textures.py` makes `textures/`, it wants the built Icherisheher.glb.

**53,812 triangles, 8 materials, 13 pictures, 8.3 MB, hull 140 triangles; a build takes 10 s.** Two builds give the same file. `check.py` ends with 0 (22 checks); with four leaves left open on purpose it ends with 1.

## Place

| | |
|---|---|
| Place in the map of the game | x -916.28, y -447.30 |
| Turn | 63.3 degrees |
| Replaces | building outline 153520484 of OpenStreetMap |
| Zero | middle of that outline, height of the paving at the front door |
| Axes | x to the right of the front, y to the back, z up; the front (-y) looks to compass 243 |

- The height of the paving above the sea is not known. Take it from the land. The ground must be level over the whole length of 67 m; walls go on 3 m below zero.
- The model brings its own floor in the notch before the doors. The paving of `ground.json` ends at the kerb.
- From the axes of `icher_top.py`: x here = y there - 1.35, y here = -(x there + 0.95), same z. Front door of the station (`street` in station.json) and front door here are the same spot.

## When the station comes

The eight leaves are shut and two plain dark plates lie over the pit of the escalators and the mouth of the tunnel (`lid` in `pull.py`). Then take IcherTop, IcherGlass and IcherPorch from the station instead of this model.

## The glass

The panes are not see-through. Each has a piece of a picture of the hall behind it, drawn from the station itself (white girders, ball lamps, the stone gate, turnstiles behind the doors), under a mirror for the sky. So the hall does not move behind the glass when one walks past. Every pane is tilted by up to about half a degree so that the sky breaks from pane to pane.

Mean colours of the sloping glass (red, green, blue of 255): photo from above on a clear day 126, 143, 146 and lower down 58, 113, 136; here from above 140, 153, 173 and 117, 131, 155, under a bluer sky.

## What lies round it (`ground.json`)

Outlines from OpenStreetMap, kinds from the photos: large pale grey slabs before the doors, grey setts on the left, behind and up to the gate of the old town, slabs towards the garden, three lawns. Trees stand where photos show groups of them; number and single places are guessed, and so is the kind, but for one palm.

## Guessed

- Everything the station guesses about the hall (its README)
- Sides and back of the kerb below the paving
- The right side near the garden: only seen from far

## What differs from the photos

- All eight leaves are shut; on the photos some stand open
- On a clear day the photo from above shows the lower glass more green-blue. Here it keeps to the rule of ROUND2.md (nearly grey) and takes its blue from the sky
- The upright walls are greener on the photos (99, 103, 73, with trees mirrored in them; here 108, 121, 141)
- The pattern under the porch is our own drawing and coarser than the real one; the mark on the board is ours
- By night the hall is lit violet on one photo; here only the lamps under the porch glow, the panes stay dark
- Benches, bins and lamp posts on the square are not there
