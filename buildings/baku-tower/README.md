# Baku Tower

The very tall tower at 109 Heydar Aliyev Avenue, as it stood in **June 2026**. Made from code. `shape.py` is the form as numbers, `tower.py` the shaft and the two rims with
steel balls, `crown.py` what stands on the upper rim, `foot.py` canopy and paving, `textures.py` the pictures, `view.py` the eyes for the test pictures, `check.py` the proof,
`lines.json` the outer lines it holds. Shared code is in `../kit`; nothing in it was changed. Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB | Build |
| --- | --- | --- | --- | --- |
| `BakuTower.glb` | 224,336 | 9 | 14.5 | 10 to 13 s, 0.6 GB |
| `BakuTowerHit.glb` | 236 | | 0.02 | closed bodies; one can drive under the canopy at the back, between the posts |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/baku/BakuTower.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/baku/BakuTower.glb hit=/tmp/baku/BakuTowerHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/baku/BakuTower.glb /tmp/pictures street close corner back above crown foot sky=<some .hdr>
```

`quick` leaves the corner shade out, for trials. Two builds gave the same file. Zero is as in `first-outlines.json`: the middle of the outline on the map, x to the right of the
front, y to the back, z up. The avenue lies on the right (x+), the canopy at the back and on the right. Everything that touches the ground goes on 3 m below zero.

## Which year

Built from 2014 on. Three states are in the photographs:

| When | What one sees |
| --- | --- |
| July 2019 | shaft and crown up, green nets and a crane on the crown |
| November 2021, 2022 | crown finished; a white steel lace of leaves and vines stands round the lowest 50 m |
| June 2026 | the lace is gone; plain glass down to a wide flat canopy with white posts; earthworks on the site |

The model shows June 2026, without the earthworks. Lists differ on whether the building is finished.

## The outline of the map is the rim, not the shaft

OpenStreetMap draws 42.2 by 36.7 m. That is the outline of the two rims with the steel balls, 47.8 to 52.8 m and 196 to 201 m up. The shaft is narrower, 36.4 by 31.2 m, so at
the foot the walls stand 2.9 and 2.75 m inside the outline of the map. The canopy reaches further out: x -20 to 33, y -17 to 27.5.

### How the sizes were found

The 2019 photograph has its place written in the file (1.78 km away). It gives the height of every storey line and the whole crown. The camera of the 2021 photograph was solved
from the shaft; average miss 1 pixel of 1200. It gives the ground: 44.4 storeys under the highest storey line. The scale: the tip is known to be 276.3 m. With it

- the rims are as wide as the outline of the map (within 0.7 m),
- a storey is 4.35 m and a pane 1.65 m wide, as in the towers next to it,
- the stacked tower beside it comes out 168 m high; the map says 170 m.

If the outline of the map were the shaft, the tip would be 322 m high. The height tag of the map, 252 m, fits nothing on the building.

## Shape and glass

- Shaft: 22 by 19 panes a storey, one tall pane each, a double silver line at every storey line. Grilles in the top storey, in the places seen in 2019 and 2021.
- Rims: square metal plates, 11 half balls of steel on each side, 2.2 m across.
- Crown: four mirror leaves on the corners, leaning out to 34 m from the middle, with grey sides; a swelling bay in the middle of each side; glass walls between them.
- On top an open steel cone: 16 ribs and one flat band that winds down round it four times. It is one band, not five rings. Inside a concrete house and the lattice mast.
- Glass is closed and shiny, no see-through material.

## Colour

Linear red / green / blue.

| | Photograph | Setting |
| --- | --- | --- |
| Shaft glass | .117 / .247 / .317 under a sky of .155 / .372 / .594 (2019); .110 / .216 / .272 under .197 / .424 / .657 (2026) | a pane sends back .33 / .45 / .44 |
| Leaves | .070 / .097 / .119 (2019) | the same glass, a third darker and browner; they mirror the ground |
| Rim plates | .212 / .282 / .349 in shade (2019) | .55 / .58 / .60 |

## What the map must do, within 60 m

- Take away: the plain house of OpenStreetMap way 669647656.
- Put the avenue right: its near carriageway runs at about x 70, the far one at x 107, from y -190 to beyond 500. Between them a kerb strip with the black lamps with two bells.
- Two link roads pass in front of the tower at y -48 and y -59, and lead to the left. A stair goes down to a pedestrian tunnel at (53, -25) to (53, -38). The map data here and the
  place in `first-outlines.json` may differ by a few metres; the numbers in this list are measured from the middle of the outline.
- Paving: the model brings pale slabs from x -22 to 29.2 and y -20 to 29.8. Around it light concrete and new, pale paths; the ground behind (y 35 to 80) was bare sand in June 2026,
  better a lawn.
- Between the site and the avenue, x 40 to 58: a dense row of pines and cypresses, 6 to 10 m, and a low beige wall with posts.
- To the front left stands the stacked tower of the Ministry of Economy, way 669647799, x 4 to 44, y -135 to -96. It is a building of its own and not part of this file.
- Must not be there: no steel lace round the foot, no crane, no nets, no trees under the canopy.

## What is guessed

- The canopy on the left half of the back: another building hides it in the photograph. The leaning white wall on the avenue side is seen from one side only.
- The ground floor under the shaft, the doors, the front and left side of the foot.
- The left side of the crown is made like the right side.

## What still differs

- In 2019 and 2021 some panes were open, with boards behind. The model has them closed.
- The bays and leaves have finer joints in reality; the house inside the cone has struts and railings that are left out.

## Proof

The last run of `check.py` ends with ALL GOOD (27 checks, 7 s). A copy with every storey line 26 cm too high is refused: the storey
lines miss the heights from the photograph of 2019, and the rims, leaves and canopy are 30 cm off.
