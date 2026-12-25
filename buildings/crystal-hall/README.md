# Baku Crystal Hall

The hall of the Eurovision Song Contest 2012, on the point behind State Flag Square, as it stood in **August 2025** (the newest free photograph that shows it whole; nothing was taken down by then). Made from
code. `shape.py` is the form as numbers, `skin.py` the folded skin with its frames and lamps, `hall.py` the red wall, doors, roof, walk, steps and ramps, `textures.py` the pictures, `view.py` the eyes for the
test pictures, `check.py` the proof, `lines.json` the outer lines it holds. Shared code is in `../kit`. Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB | Build |
| --- | --- | --- | --- | --- |
| `CrystalHall.glb` | 136,468 | 9 | 12.6 | 25 s, 0.5 GB |
| `CrystalHallHit.glb` | 1,744 | | 0.15 | closed bodies: hall, skin above 4 m, one foot per bay, walk with its steps as a slope, ramps |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/baku/CrystalHall.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/baku/CrystalHall.glb hit=/tmp/baku/CrystalHallHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/baku/CrystalHall.glb /tmp/pictures street close corner back above inside skin photo2013 photo2025 night sky=<some .hdr>
```

`quick` leaves the corner shade out, for trials. Zero, place and turn are those of `first-outlines.json`.

## Light

- `Led` is every lamp on the bars of the skin (6,200 of them) and the caps of the bollards. It carries a weak blue light of its own (`emissiveFactor` .10 .30 1.0). By day the game sets it to nothing: the
  lenses are pale grey. At night it turns it up, in any colour: the real lamps change colour one by one.
- The real cloth glows softly between the lamps, because light falls on it from behind. For that the game gives `Skin` a weak glow in the same colour at night. `view.py night` shows both together.
- The openings between the feet shine red at night, from white light on the red wall. A few spot lights on the walk behind the skin do that.

## What was wrong in the first model

| | First model | Now | From |
| --- | --- | --- | --- |
| Folds | 35 bays | 36 bays of 5 flat panels, 180 in all | counted in two photographs, and the papers of the maker |
| Form of a bay | one zigzag outline that hardly changes between 8 and 13 m | a kite that leans out to 3.9 m at 8.4 m height, two panels above, a folded one below over the opening | photograph of 2013 |
| Upper edge | tips above 24.2 m, box up to 25.5 m | tops at 23.65 m, low points at 19.55 m; only the middle of the roof is higher | camera of the same photograph |
| Behind the skin | no doors, no walk | ruby red wall, doors, open walk | photographs of 2012 and 2015 |

Size, place and turn were right: the skin is 168.6 x 207.4 m as before (the check allows 35 cm, it is within 20). Only steps, ramps and the paved edge reach further, up to 4 m.

### How the sizes were found

The camera of `Baku bolvard and flag square.JPG` was solved together with the hall: 76 corners of the skin, the horizon, and the corners of State Flag Square from OpenStreetMap. Every start gives the same
answer. The corners fit within 3.4 of 3,840 pixels, about 0.4 m. That gave the heights and how far each corner stands out. The 36 bays are equally wide (17.2 m) along the outline.

## Shape

- Skin: each panel is flat. Dark mesh in strips between aluminium bars, a pale grey sheet as its back, frames along all folds, a knot plate where six panels meet. The edge of the roof shows through as a paler line.
- Steel tubes tie the skin to the wall. Every second one can be seen from the walk.
- Wall: sheet in ruby red (RAL 3003), four main entrances with glass doors and canopies in the middle of each side, smaller doors between them.
- Walk: 0.45 m above the plaza, three steps all round, eight ramps with rails.
- Roof: white, gently domed to 25.3 m, with small roof lights in askew rows and 16 grey machine houses round them.

## Open points, decided here

- Doors: the photographs show one entrance clearly. The other three are built the same.
- The papers name 5,400, 9,500 and 80,000 lamps. One lamp each 1.2 m of bar gives the picture of the night photographs.
- Letters: no name stands on the hall in the photographs after 2012, so none is built.

## For the map: what stands within 60 m

- Ground: flat, at the zero of this model (27.5 m below the zero of the city). Pinkish grey paving all round, 25 to 40 m wide. No kerbs near the hall.
- City side (+x here): three long lawns with a paved way between them, street lamps on black posts in rows, a few young trees. Then the sea wall.
- Side towards State Flag Square: paving, rows of lamps and flagpoles, parked cars.
- East of the hall a separate long low white hall stands (OpenStreetMap 249204050 and 249204039). It is not part of this model.
- Cars can drive round the hall. The hull closes the gap between the feet at the red wall, not at the skin: a car can roll up the steps into the walk.

## Checked

`check.py` ends with 0. Two builds give the same file. It failed as it should on a copy with a wrong fold, see the numbers it prints: tops, low points, feet and lamps are held to the photographs. It also reads how bright the cloth is: the corner shade that is worked into the other colours is left off the cloth and the metal, because it made the hall half as bright as it is.
