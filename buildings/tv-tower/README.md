# TV Tower

The television tower of Baku, 310 m, built from 1979 to 1996, as it stood in **January 2025**. Made from code. `shape.py` is the form as numbers, `tower.py` shaft, round body, decks and
mast, `foot.py` the boxes at the foot and the houses, `textures.py` the pictures, `view.py` the eyes for the test pictures, `check.py` the proof, `lines.json` the outer lines it holds.
Shared code is in `../kit`. New there: `glb.write` knows `glow` (a material with its own light) and `own` (a material with a mesh of its own). Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB | Build |
| --- | --- | --- | --- | --- |
| `TvTower.glb` | 95,096 | 10 | 8.9 | 7 s, 0.45 GB |
| `TvTowerHit.glb` | 388 | | 0.03 | closed bodies: round house, long house, shaft, round body, mast |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/baku/TvTower.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/baku/TvTower.glb hit=/tmp/baku/TvTowerHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/baku/TvTower.glb /tmp/pictures street close corner back above body under mast far aztv flame sky=<some .hdr>
```

`quick` leaves the corner shade out, for trials. Zero, place and turn are those of `first-outlines.json`. The axis of the tower stands at x 14.7, y 5.2, as in the first model.

## Light

- `Lamp`: red warning lamps on the rings and the tip of the mast. `Light`: floodlights on the roof of the round house, in the hoods and on the gallery. Both carry a light of their own in the
  file (`emissiveFactor`), weak enough not to show by day. The game sets their strength at night.
- At night the whole tower is lit in one colour from below, blue in the photograph. The game can do that with a spot light at each of the 16 floodlights on the roof.

## What was wrong in the first model

| | First model | Now | From |
| --- | --- | --- | --- |
| Foot of the round body | about 141 m, as in OpenStreetMap | 155.2 m | outline in four photographs, height 310 m |
| Widest ring | 29 m | 30.4 m; OpenStreetMap says 38 to 40, which fits no photograph | the same |
| Shaft at 46 m and 93 m | 13.4 m, 11.6 m thick | 12.6 m, 10.4 m | the same |
| Foot of the shaft | plain | four boxes with a lattice of small cells and pointed hoods, up to 62 m | photographs from three sides |
| Houses | first model: two bodies on the same outlines | same outlines, 7.4 and 4.1 m high | OpenStreetMap, two photographs |

The place on the map is right within 5 m.

### How the sizes were found

1. The camera of `Flame Tower - panoramio.jpg` was solved from the three Flame Towers (places and heights from `../flame-towers`). It lands 15 m from the place written on its Commons page. It gives 148 m from
   the foot of the round body to the tip, with an uncertainty of about 5 %.
2. Without any map: in all photographs the parts have the same share of the whole. Tip to body : body to top of the boxes : height of the boxes = 1 : 0.61 : 0.36. The boxes stand on the round house at 7.4 m, the tip is
   310 m. So tip to body is 154 m. This is used. It also puts the restaurant at the known 175 m.
3. The turn of the boxes (compass 5, 95, 185, 275 degrees) comes from the two photographs `AzTV` and `Trip to Azerbaijan`, which agree within 3 degrees.

## Shape

- Shaft: 14.4 m thick at the ground, 9 m under the body. Windows by turns round and upright at 65, 82, 102.5, 123 and 145.5 m, in line with the boxes.
- Boxes: 4.7 m wide, 50 m of lattice (56 rows of 5 cells), dark behind, a deep pointed hood open to the front.
- Round body: four bands of ribs that grow from 15 to 30 m, strips of glass between them, an open gallery, a dome with 16 dormers.
- Two decks with aerials, dishes and two tall dark aerials. Which aerial hangs where is chance; it changes from year to year in the photographs too.
- Mast: tubes that get thinner in four steps, four round platforms, red from 209.5 to 222.4 and from 235.6 to 248.1 m, and red again at the top. Bars are at least 5 cm thick so that they last to the eye from afar.
- The houses go down to 8 m below zero, because the hill falls away on the west side.

## Colour

Photograph under an even grey sky (2024): shaft .45 / .47 / .52 where the clouds are .75, so the shaft is nearly white. The stone of the round house is .46 as light as the shaft. The settings follow these two numbers.

## What the map must do, within 60 m

Numbers in the axes of the model.

- Road: a service road, 5 m wide, old asphalt, runs round the foot 27 to 36 m from the axis: (-38, 24), (-32, -16), (-28, -35), (2, -50), (11, -43), (22, -22), (38, -4), (42, 10), (34, 26), (11, 37). OpenStreetMap way 249222458. It is closed to
  the public; a gate in the south-west.
- Fence round the whole site, 60 to 120 m away: way 249222475.
- Paving: the model brings a ring of grey flags 2.6 m wide round the round house. Between it and the road: bare ground and dry grass.
- Trees: dense pines and cypresses 5 to 9 m high beyond the road on the north and east; none within 5 m of the houses. On the west the slope is grass and scrub.
- Small houses of one floor at (-28, -68) and (1, -58): plain, by the map team.
- Height: flat within the road at the zero of the model (139 m), then the hill falls to the west and to the bay. On the west side the ground may lie up to 5 m lower at the wall; the wall is there.
- White apartment blocks of 5 to 9 floors stand below the hill on the west side, at more than 60 m.
- Must not be there: nothing of the first model's plain foot; no parking on the ring of flags.

## What is guessed

- The long house to the south: only its outline is known. Its height, windows and door are made to fit the round house.
- Doors, windows and the machines on the roof of the round house. A photograph shows its wall, its ledge with a thin red line and its flat top, but trees hide the lowest 3 m.
- The strips of glass between the bands of the round body: in the photographs they lie in deep shade.

## What still differs

- In evening light the mast shows more small aerials than the model has.
- The concrete has a few long repairs in other shades that cannot be placed from the photographs.

## Proof

The last run of `check.py` ends with ALL GOOD (25 checks, 5 s). Two builds gave the same file. A copy with one ring of the mast 3 m too high, a thinner shaft, a higher house and a gap under the dome is refused with 6 failures.
