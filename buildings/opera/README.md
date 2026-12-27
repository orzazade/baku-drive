# Opera and Ballet Theatre (Azərbaycan Dövlət Akademik Opera və Balet Teatrı)

Nizami street 95, built in 1911. Laid brick by brick from code. `house.py` is the building, `parts.py` its mouldings, windows, doors and lamps,
`gates.py` the two side gates, `ornament.py` the carvings, `textures.py` paints every picture, `view.py` holds the eyes for the test pictures, `check.py` its numbers for the proof.
From the kit: `sculpt.py` (carving), `brick.py`, `stucco.py`. Sources: `SOURCES.md`.

| | |
| --- | --- |
| Theatre | 1,127,161 triangles, 10 materials, 19 pictures up to 2048 px, 44.6 MB |
| Hull for cars (`OperaTheatreHit.glb`) | 276 triangles, closed, thinnest part 0.72 m |
| Build on a Linux laptop | about 75 s on the processor |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/opera/OperaTheatre.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/opera/OperaTheatre.glb hit=/tmp/opera/OperaTheatreHit.glb
nice blender -b --factory-startup -P view.py -- /tmp/opera/OperaTheatre.glb /tmp/pictures left right corner towers ramp street door side back above sky=<some .hdr>
```

The first command writes the theatre and the hull side by side. The second stops with 1 if anything is wrong. `gpu=OPTIX`, `quick` and `keep=1` are for trials.

## What changed in round 2

Place, turn, zero and all heights are those of round 1. **The model is wider: with the gates it reaches from x = -26.52 to 26.52.** The house itself keeps its lines.

- **Brick.** It was pink and speckled; it is an even yellow ochre now (4.5 % from brick to brick, was 7.5 %, and the odd tones moved to the middle).
- **Plaster.** Warmer and a little lighter; the old ochre shows more on the parapets, towers and the foot.
- **Wood and glass.** Window frames and doors dark brown, before bright orange. Dark, nearly grey panes (`../kit/darkpanes.py`).
- **Gates.** `gates.py`: one on each side, blue-grey posts, cream iron, a wall up to the house. They belong to the model and to the hull; to leave them out take `gates` from `PARTS` and `gates.hull()` from `hull()` in `house.py`.
- **Roof edge.** The parapets behind the front were open from above in a slit of 2 cm; closed.
- **The ground.** `ground.py` writes `ground.json`: the street for walkers, the lanes behind the gates, 16 trees.

Average colour in the picture, 0 to 255, photograph 016 and the same view. The model stays darker because the game makes sunlit stone about 1.3 times lighter.

| | photograph | round 1 | now |
| --- | --- | --- | --- |
| brick in the sun | 193 161 128 | 171 142 121 | 168 141 112 |
| foot panels | 144 121 96 | 120 109 93 (spot beside it) | 123 108 90 |
| tower wall | 202 187 161 | 149 133 108 | 146 131 106 |
| lintel | 141 120 97 | 98 86 75 | 100 89 76 |
| granite | 68 73 71 | 62 67 66 | 62 66 66 |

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
Averages of round 1 (red, green, blue): brick in the sun .59 .45 .26; grey plaster .21 .19 .18; ochre above the arches .28 .22 .16; granite .07 .08 .07; foot mouldings .35 .28 .20;
copper .13 .15 .20 with the sky in it. The photographs differ by up to a third from each other, the model lies between them.

## What stands within 60 m (for the map)

- Paving: slabs of grey-pink stone about 0.9 x 0.6 m in front of the whole house, colour (.38, .33, .30) in linear light. The street is for walkers.
- Steps and ramps belong to the model. The ramp floor is grey granite with a white marble band; no kerb in front.
- Dark green iron street lamps with four or five lanterns, about 5 m high, stand in a row about 8 to 10 m before the front, one a little left of the middle, one before the right end.
- The gates on both sides belong to the model since round 2. Behind the left one trees, as high as the brick.
- A round poster column with a green cap on the pavement to the right. Dark litter bins near the ramps. Plane trees and cypresses along the street, none closer than 6 m to the front.
- Right-hand neighbour: a pale plastered house of two to three floors with a low pitched roof, about 8 m away.
- A small blue house sign at the left corner of the front at 3.4 m, not in the model.
- Must not be there: lawn or hedges at the front, trees before the porch, parked cars on the steps, flags or banners on the balcony.

## What still differs

- Each gate post carries a child with a lyre on a ball; ours has the ball only. The iron curls are fewer and simpler.
- The left gate stands where the camera of photograph 016 sees it (to about 0.3 m); the right one is its mirror image, a guess. Trees are good to about 3 m.
- Tower walls and lintels are a good step darker than in the photograph. Street lamps, the poster column and the cafe tubs across the street are not in the model.
- No photograph shows the back, the roof or the far half of the side walls. They are plain cream plaster with buttresses and slits, as the visible first metres of the side show;
  the stage house keeps the box of the first model.
- The carvings follow the photographs in place, size and motif. Faces and leaves are simpler than the real ones.
- Rooms and curtains behind the glass are painted on the panes.
- Peeling paint and patches lie in other spots than on the real walls.
