# International Mugham Centre (Beynəlxalq Muğam Mərkəzi)

Built 2005 to 2008 on the seaside boulevard, in the shape of a tar, the lute of mugham: two clay-red ovals for its body, a glass hall between them, seven white
pegs before the door. The model shows the house as photographed in January 2026, without the wreaths, posters, flags and the coloured pattern on the letters.

Laid from code. `shape.py` holds the plan, `hall.py` the parts, `textures.py` makes the pictures, `view.py` holds the eyes for the test pictures, `check.py` the
numbers for the proof. Sources: `SOURCES.md`.

| | |
| --- | --- |
| House | 103,248 triangles, 6 materials, 5 pictures up to 2048 px, 6.1 MB |
| Hull for cars (`MughamCentreHit.glb`) | 1,000 triangles, closed, thinnest part 0.57 m; both ovals, the hall, the portal, each peg and the letters |
| Build on a Linux laptop | About 5 s on the processor; two builds gave the same file |

```
nice blender -b --factory-startup -P textures.py
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/mc/MughamCentre.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/mc/MughamCentre.glb hit=/tmp/mc/MughamCentreHit.glb
nice blender -b --factory-startup -P view.py -- /tmp/mc/MughamCentre.glb /tmp/pictures first garden lawn hill street entrance peg wall north sea south above above2 sky=<some .hdr>
```

`gpu=OPTIX` and `quick` are for trials.

## How the sizes were found

The middle and the turn are those of the first model: x runs north, y west, away from the sea, z up, metres. z = 0 is the paving before the door.
**The door looks to +y, to the street (Neftçilər prospekti).** The front of the first model looks to the sea.

The cameras of four photographs (2009 to January 2026) were solved together with the pegs, the panels and the rims (mean error 1 to 2 pixels). The street map gave
the scale. The view from the hill was solved once more with the horizon as a mark; the back of the roof and the glass hall come from it.

| | |
| --- | --- |
| Great oval | foot x -40.5 to 2.8, y -21.1 to 22.7; walls lean in .235 m on a metre; panels 1.25 x 1.25 m, 102 round, 8 rows |
| Its rim | 10.32 m; falls .24 m on a metre north of x -14 and towards the sea |
| Its dome | top 13.58 m at (-24.4, 6.7); the photographs agree within 13 cm on average |
| Small oval | middle (25.6, 7.6), 26.2 x 20.6 m, rim 5.32, dome 8.27 m |
| Glass hall | 5.48 m high; from y -14.5 the roof slopes to 2.9 m at y -26.4 |
| Pegs | tops 11.86 m, on an arc from (-13.8, 35.6) to (1.9, 26.7) |
| Letters | on the lawn from (-23.5, 40.0) to (-27.5, 37.4), 2.8 m high |

### Where it leaves the first model, and why

- Highest point 13.6 m. The first model was 18.3 m high, which no photograph shows.
- The pegs and the letters stand before the door, out to y 40.2. The first model ended at y 22.4.
- The hall ends at y -26.5, not at y -24.6, and is a band 8 m wide in the middle. Between it and the small oval lies an open yard.
- The small oval stands 3 m nearer to the street than on the map. The view from the hill shows it there.
- Outer lines at the foot, .1 to .4 m up: x -40.53 to 38.28, y -21.16 to 40.09 (with letters and pegs).

### The street map

The house replaces OpenStreetMap way 152191003. The map draws a straight line from (-3, 20.7) to (-21.4, 22.1) and closes the wedge between hall and ovals; both are open ground.

## What was decided

- **The sea side is a guess.** No photograph shows it. The windows of both ovals there, the sea end of the hall and the lower part of the sloping roof repeat what the street side has.
- The seven slabs before the pegs carry a free relief after the idea of the real ones, not a copy.
- The name on the lawn stays: it is the name of the house. The letters are plain white.
- Left out: flags and their poles, wreaths, posters, the busts in the garden.
- Colours were compared as numbers in linear light. Sunlit panel in the photograph .55 .26 .16, white peg .87 .95 .98, dark glass .015 .07 .07.

## What still differs from the photographs

- Trees and hedges hide the lowest row of panels on the street side, so its windows are read from gaps between them.
- The glass is one closed skin with painted rooms behind it; the real hall can be looked through to the garden.
- The seams of the domes run level with each other; the real ones bend a little.

## The proof

`check.py` ends with 0 on the finished build. The outer lines it asks for are the ones measured on this model and set down here; they guard against later slips, the first model has others (above).
A copy built on purpose without roofs and letters (`build.py -- big small hall pegs`) fails.

## What the map needs within 60 m

- Ground level: flat, 0 at the door. The foot goes down to -3 m.
- Free room: nothing over 1 m between y 24 and y 41 from x -16 to 6 (pegs and door); lawn only round the letters.
- Forecourt from the door to the street: grey block paving. On both sides lawn with a low clipped hedge and a low black fence with golden rings.
- Along the red wall on the street side: tall clipped hornbeam bushes 2 to 3 m high, 1 to 2 m from the wall, with a gap at the small door (x -23, y 22).
- Street: Neftçilər prospekti at y 41 to 55, with trees on both sides; three flagpoles at the edge of the lawn; lamp posts along the forecourt.
- Yard between the hall and the small oval: paved, closed to the sea by a clay-red garden wall about 3 m high, which also runs on north of the small oval.
- South and south-east: a garden with pines and bushes, footpaths, and from y -31 on the canals of Little Venice. Beyond them the Carpet Museum (x -143 to -81).
- Must not be there: the straight building edge of the map between hall and great oval, cars on the forecourt.
