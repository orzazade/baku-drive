# Crescent Mall (Deniz Mall) with the glass tower on it

The long low shopping mall on Neftchilar Avenue next to the Crescent City tower, with the house of flats on its roof and the glass tower that rises out of it.
Made from code. `shape.py` is the plan and the heights as numbers, `walls.py` the four outer walls, `foot.py` the ground floor, the entrances and the paving, `roof.py`
the roofs and what stands on them, `city.py` the glass tower, `textures.py` the pictures, `view.py` the eyes for the test pictures, `check.py` the proof, `lines.json` the outer
lines it holds. Shared code is in `../kit`; the plates along the bent walls come from the new `kit/way.py`. Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB | Build |
| --- | --- | --- | --- | --- |
| `CrescentMall.glb` | 296,097 | 9 | 23.7 | 16 to 21 s, 0.7 GB |
| `CrescentMallHit.glb` | 1,004 | | | ground floor set back, walls, roof house, tower, two gates, two canopies; the paving is left out |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/crescent-mall/CrescentMall.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/crescent-mall/CrescentMall.glb hit=/tmp/crescent-mall/CrescentMallHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/crescent-mall/CrescentMall.glb /tmp/pictures street close corner back above sky=<some .hdr>
```

`gpu=OPTIX` takes the corner shade from the graphics card and `quick` leaves it out, both for trials. Two builds gave the same file.
Zero is as in `first-outlines.json`: x to the right seen from the avenue, y to the back (the bay), z up, zero on the pavement. Place and turn stay. Everything that
touches the ground goes on 3.2 m below zero.

## In what state it is built

As in March to May 2024, the newest photographs that show the mall from close by: finished, no crane, no scaffolding, no building fence. The race photograph of September 2026 shows the
same roof house and the same tower from far away.

## The tower on the mall is part of this model

The map has a "City Tower" (170 m, 40 levels, way 388388715) inside the outline of the mall. It is another house than the Crescent City tower next door. It grows out of the
mall roof and nobody else builds it, so it is in this file. The game must not put a block of its own there.

## Sizes

| | Map | Measured, and built |
| --- | --- | --- |
| Outline of the mall | nine corners | the map outline, the front as a smooth curve through its points; five corners within 0.21 m |
| Low part, first 109 m from the north-east corner | 5 levels | 19.4 m high |
| High part, the other 135 m | | 30.0 m to the cap |
| Roof house | | 36.6 m |
| Under side of the walls that stand out | | 6.1 m above the pavement, 2 m out (4 m in the east) |
| Glass tower | 170 m | slanting top: 147.8 m at the south corner, 136.5 m at the north-east corner, 156 m at the west nose |
| Its storeys and panes | 40 levels | 3.82 m and 1.45 m |

The photographs put the front wall about 2.7 m farther back than the map does. The outline of the map is kept, because the rest of the game is laid out on it.
In `view.py` the four near photographers therefore stand 2.7 m farther out than the solver put them.

### How the sizes were found

The cameras of ten photographs were solved together with the shapes of this tower, of the Crescent City tower, of the mall front and of the hotel (the miss is mostly 0.3 to 1.6 times the reading error allowed for each picture, 0.5 to 2 pixels of 1920). Rows,
fins, louvres, windows and entrances of the front were then read off three photographs taken from the avenue, the plates of the east wall off one from the east, the sea side off two from the
hill, 2.9 km away. The numbers stand in `walls.py`.

`lines.json` holds the outer lines of the finished model at six heights, so that a later change cannot move them unseen.

## What is where

- Front, low part: beige plates with open joints, dark blue-grey louvres between light rails, four tall windows, a brick-red ribbed panel over the main entrance. Two poster boards, empty.
- Front, high part: four rows of dark perforated plates between grey bands, light upright fins in groups where the photographs show them, a second brick-red panel with an entrance.
- Name letters, the logo and the shop signs are left out; the sign plates are there, white and empty.
- East: upright plates in brown, black and beige, each beige one in its measured place; a glass corner; four narrow windows.
- South, to the bay: small white upright plates in rows, a band of windows on top, two white gates (17 and 16 m high), brown and beige plates in the low part.
- Roof house: two storeys, dark, brick-red slats, balconies with rails, a wide dark roof edge, rounded at the east end.

## Colour

Compared with the beige plates in the same picture (linear, red / green / blue), grey sky, March 2024:

| | Photograph | Render |
| --- | --- | --- |
| Dark perforated plates | .32 / .31 / .30 | .26 / .26 / .27 |
| Brick-red panel | .76 / .48 / .37 | .71 / .40 / .31 |
| Louvres | .31 / .36 / .43 | .22 / .28 / .38 |

In the game, seen from the same spot as the photograph, the plates were half as light as they should be and the fins too light beside them. So the plates
are 1.4 times lighter since 25 Dec 2026, the fins a fifth darker. The numbers above are from before that.

## What stands around, within 60 m

- North: a pavement of grey slabs, about 6 m wide, with a low white kerb and a strip of clipped round bushes in front of the low part; then Neftchilar Avenue, eight lanes of asphalt with white
  lines. Curved grey lamp posts with cameras. Across the avenue the Port Baku mall and the old Sailors' House (beige stone, stepped gables, grey tin roof).
- East: a fence and a low concrete wall, open ground behind it, young trees on stakes, slanted flat lamp posts, a driveway that goes down beside the wall.
- South, towards the bay: a square with stripes of grey and pinkish paving; round and drop-shaped planters with grey kerbs; young trees on stakes; benches and low lights; grey boxes with green
  roofs (lifts and stairs); one narrow lane of asphalt with a zebra crossing; a shallow turquoise pool with fountains and a glass rail; behind it a curved road bridge on posts and the Crescent Hotel.
- West: about 60 m on, the Crescent City tower, with a paved gap and a service road between.
- The paving under the walls and 3 m round them, its kerb and the floor before the two white gates (8 m out) are part of the model. The land must lie level at zero under it.
- Must not be there: cranes, scaffolding, building fence, a block for "City Tower", any house that copies the old outline of the map.

## What is guessed

- The front between 39 and 96 m from the north-east corner: no photograph shows it. Louvres and windows go on in the same rhythm.
- The west wall: only seen from afar. It goes on like the front.
- The ground floor on the west, south and east, and inside the two white gates.
- The roof of the low part: skylight over the hall (it is seen from inside) and machines. The roof of the tower.
- The last 25 m of the front in the west: groups of fins like the measured ones.

## What still differs

- Posters, shop signs, letters and logo are missing on purpose.
- Windows of the real mall show lamps and rails inside; here the rooms are dark, only the entrances show some warm light.
- Real panes wobble inside, so reflections of houses break up more than here.
- The hotel stands about 25 m farther south-east in the photographs, measured from the mall and the towers, than on the map.

## Proof

The last run of `check.py` ends with ALL GOOD (24 checks, 21 s). A copy with every tenth pane turned inside out and the cap of the walls 1.5 m higher fails: outer lines, 3,426 looks on the back of a face, top of the front.
