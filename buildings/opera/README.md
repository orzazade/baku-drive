# Opera and Ballet Theatre (Azərbaycan Dövlət Akademik Opera və Balet Teatrı)

Nizami street 95, built in 1911. Laid brick by brick from code. `house.py` is the building, `parts.py` its mouldings, windows, doors and lamps,
`ornament.py` the carvings, `textures.py` paints every picture, `view.py` holds the eyes for the test pictures, `check.py` its numbers for the proof.
From the kit: `sculpt.py` (carving), `brick.py`, `stucco.py`. Sources: `SOURCES.md`.

| | |
| --- | --- |
| Theatre | 1,086,985 triangles, 10 materials, 19 pictures up to 2048 px, 43.2 MB |
| Hull for cars (`OperaTheatreHit.glb`) | 252 triangles, closed, thinnest part 0.72 m |
| Build on a Linux laptop | about 85 s on the processor; two builds gave the same file |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/opera/OperaTheatre.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/opera/OperaTheatre.glb hit=/tmp/opera/OperaTheatreHit.glb
nice blender -b --factory-startup -P view.py -- /tmp/opera/OperaTheatre.glb /tmp/pictures left right corner towers ramp street door side back above sky=<some .hdr>
```

The first command writes the theatre and the hull side by side. The second stops with 1 if anything is wrong. `gpu=OPTIX`, `quick` and `keep=1` are for trials.

## What the photographs say

The list in the order spoke of a pale stone front with small domes. The photographs show something else, and the model follows them:

- Yellow brick piers between dark grey plaster, black with soot under the ledges, with old ochre paint showing near the roof. A foot of dark green-grey granite.
- Two square towers with caps of copper scales and a spire, not round domes. Iron spikes on the piers of the front.
- A porch on four granite pillars with a balcony on top, five steps of pinkish stone, and a curved ramp for carriages on each side with a stone lamp at its end.
- The front is not even: the left end has a window as high as the house with two columns, the right end a narrow one. The middle lies 1.12 m to the right.
- Posters stand on the porch pillars. Ours are own drawings.

## How the sizes were found

x runs to the right along the street front, y to the back, z up, metres; the middle and the turn are those of the first model.
The cameras of four photographs were solved together with the main points of the front, a fifth was fitted afterwards; `view.py` keeps them as `left`, `right`,
`corner`, `towers`, `ramp`, so a render can lie next to its photograph. Proof of the scale: 87 rows of brick of 7.7 cm make 6.70 m, the solved height is 6.86 m.

| | |
| --- | --- |
| Front | brick at y = -26.30, corners at x = -17.29 and 17.29 |
| Heights | granite to 1.46 m, brick 4.0 to 10.8 m, wall to 15.95 m, piers to 16.0 m, spikes 19.3 m |
| Towers | middles at x = -5.89 and 8.13; shafts to 20.0 m, copper 20.9 to 24.0 m, tip 28.4 m |
| Porch | floor 0.76 m, pillars 0.73 m wide with their front at y = -31.70, balcony floor 6.1 m |

### Where it leaves the first model, and why

- Steps and ramps reach further out: the first model ended at y = -31.28, the steps end at -33.62 and the stone lamps at about -34.3. All five solved cameras show this.
- The towers are 28.4 m high, the first model ended at 22.67 m.
- Wings and leaves of the carvings on the side corners stand out to x = 17.70, above 11 m only. At the foot the side walls keep the old line within 3 cm.

## Ground

The pavement is flat at z = 0 all round. Granite, steps and plaster go on 3 m below it. A car can drive up the two ramps only as far as the porch; the hull has them as slopes.

## Colour

Measured at the same spots of wall in four photographs and four renders from the same cameras, both turned into linear light and set equal on the brick.
Averages (red, green, blue): brick in the sun .59 .45 .26; grey plaster .21 .19 .18; ochre above the arches .28 .22 .16; granite .07 .08 .07; foot mouldings .35 .28 .20;
copper .13 .15 .20 with the sky in it. The photographs differ by up to a third from each other, the model lies between them.

## What stands within 60 m (for the map)

- Paving: slabs of grey-pink stone about 0.9 x 0.6 m in front of the whole house, colour (.38, .33, .30) in linear light. The street is for walkers.
- Steps and ramps belong to the model. The ramp floor is grey granite with a white marble band; no kerb in front.
- Dark green iron street lamps with four or five lanterns, about 5 m high, stand in a row about 8 to 10 m before the front, one a little left of the middle, one before the right end.
- On both sides a gate closes the lane beside the house: blue-grey posts with a white stone cherub on each, a white iron gate between them. Behind the left gate trees, as high as the brick.
- A round poster column with a green cap on the pavement to the right. Dark litter bins near the ramps. Plane trees and cypresses along the street, none closer than 6 m to the front.
- Right-hand neighbour: a pale plastered house of two to three floors with a low pitched roof, about 8 m away.
- A small blue house sign at the left corner of the front at 3.4 m, not in the model.
- Must not be there: lawn or hedges at the front, trees before the porch, parked cars on the steps, flags or banners on the balcony.

## What still differs

- No photograph shows the back, the roof or the far half of the side walls. They are plain cream plaster with buttresses and slits, as the visible first metres of the side show;
  the stage house keeps the box of the first model.
- The carvings follow the photographs in place, size and motif. Faces and leaves are simpler than the real ones.
- Rooms and curtains behind the glass are painted on the panes.
- Peeling paint and patches lie in other spots than on the real walls.
