# The Landmark (Nizami küçəsi 90A)

Folder `landmark/`, one model `Landmark`: Landmark III (the tower), Landmark II (the yellow stone house), Landmark I (the low pale house) and the round hall between them. Finished 2008.

**It is not blue curved glass over a pale podium.** Every photo shows a white grid of metal with dark windows, a band of dark glass, and a yellow stone house beside it.
Its neighbour, the old mill with the pink walls and gables, stands on the same block (OpenStreetMap way 200195779). It is a house of its own and is not in this model; the test pictures show a plain body there.

    nice blender -b --factory-startup --python-exit-code 1 -P landmark/build.py -- out=/tmp/Landmark.glb
    nice blender -b --factory-startup --python-exit-code 1 -P landmark/check.py -- /tmp/Landmark.glb hit=/tmp/LandmarkHit.glb

| | |
|---|---|
| Triangles | 349550 hull 164 |
| Materials | 7: `White`, `Stone`, `Pave`, `Glass` (all panes and nothing else), `Frame`, `Dark`, `HeroLeaf` |
| File | 28 MB, about 20 s to build |

## Place

Zero of the model at x 722.86, y 667.17 in the map of the game, turn 158.1 (the front looks to Nizami Street, compass 338). x runs to the west, y to Khagani Street. At this turn every wall of OpenStreetMap is square within 0.5 degrees.
Zero height is the pavement on Nizami Street. The real height above the sea is not known here: take it from the land.
Three plain houses and the round hall leave the map: ways 200195781, 286017123, 200195772, 200195774.

## Measured

Two photos were solved together (camera, crop and heights at once; 42 points, 9 and 4 pixels off in pictures 1500 wide). Everything over 10 m is good to about 2 m, details to 0.3 m.

- Storeys 3.9 m, in the low block and in the tower: six and eight of them behind the grid
- Two glass storeys at the foot, 7.3 m, 2.5 m behind the front; edge of the low block 31 m; dark band 35 to 42 m; top 82.3 m (single photos gave 82 to 88)
- The tower stands 2.6 m back from the low block on Nizami Street and flush on the other sides
- Yellow house: west side at x 28.1, not 32.4 as in OpenStreetMap, north side at y -10.3, not -5.4. Both photos agree. Seven bays of 8.8 m, eight balls, windows two by two. Its lower part behind the mill 22 m
- Round hall: pale half 9.7 m, stone half 8.5 m, window and slots where the photo has them
- Colours (red, green, blue of 255): white metal in the sun 234, 213, 196 on the photo, colour on the corners .690, .565, .475 linear. Yellow stone in the shade 133, 111, 81, on the corners .530, .378, .210. Pale panels in the shade 175, 156, 141, on the corners .665, .505, .390. Glass: base .115 to .126, roughness .06 to .13

## Guessed

- The front door on Nizami Street (cars stand before it on the photo), the ground floor on the east side
- The order of wide and narrow windows: by dice, in the shares the photo shows
- The roof machines; the south end of the yellow house at street level
- Landmark I: no photo shows its door side. Its height comes from the wall beside the mill
- The coloured window of the hall: lines of light of our own, not the real picture

## What lies round it (`ground.json`)

Pale slabs on all pavements, a paved court between the houses. Low stone posts along the kerb of Nizami Street. Plane trees stand across Nizami Street, not on this side. No lawn.

## What still differs

- At dusk the photo shows a lit row of small openings under the roof; here they are panes and shine only at night
- The windows of the yellow house have more light blinds on the photo
