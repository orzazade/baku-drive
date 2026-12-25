# Taza Pir Mosque (Təzəpir məscidi)

The mosque of 1905 to 1914 on the hill over the old town (architect Zivar bey Ahmadbeyov): two round minarets with golden caps, the great dome with its golden
fields, three arches before a deep porch, the small open porch on the right. With it the court of 2005 to 2009: paving, fountain, the wall round it, the tall
gate to the back street and the wide stairs behind it.

`building.py` puts everything in its place, `court.py` holds the court, `parts.py` the pieces (cornice, battlements, windows, pinnacles, screens), `textures.py`
makes the pictures, `hull.py` what cars bump into, `view.py` the eyes for the test pictures. Star patterns come from `../kit/girih.py`, lofted and turned stone
from `../kit/mosque.py`.

| | |
| --- | --- |
| Mosque and court | 792,107 triangles, 10 materials, pictures up to 2048 px, 48.7 MB |
| Hull for cars (`TazaPirMosqueHit.glb`) | 1,576 triangles. It carries the floor of the court. All stairs are ramps; the arches, the small porch and the gate are open |
| Build on a Linux laptop | 2 min 13 s to 2 min 15 s on the processor, 1.3 GB of memory; two builds gave the same file |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/taza/out/TazaPirMosque.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/taza/out/TazaPirMosque.glb hit=/tmp/taza/out/TazaPirMosqueHit.glb
nice blender -b -t 5 --factory-startup -P view.py -- /tmp/taza/out/TazaPirMosque.glb /tmp/pictures photo13 photoside street door gate above sky=<some .hdr>
```

Names of parts after `out=` build only those (`front towers side right back porch dome stairs fountain court`). `gpu=OPTIX` takes the corner shade from the
graphics card for a trial; the final file is made on the processor.

## Place and levels

**The first model was turned a quarter turn wrong.** Its front looked to -y. The real front looks to **-x** of the model. Place and turn in
`first-outlines.json` stay as they are; the new model is built the right way round inside them. The outline of the mosque lies where the map draws it.

The scripts draw with x along the front (to the right, seen from the court), y to the back, zero in the middle of the front. In the model that is
(y - 13.3, 1.8 - x).

**The ground is not flat.** Zero is the paving of the court. Walls go on 3.2 m below zero. The land outside must be (numbers in the model's own x and y):

| Place | Height |
| --- | --- |
| Court (part of the model), x -46 to 27, y -32 to 25 | 0. The land under it must lie lower, at -0.1 or less; the hull carries the floor |
| Behind the hall on the left (part of the model), x 5 to 22, y 25 to 46 | 0, then stairs up to +1.5 |
| Floor behind the gate (part of the model), x 19 to 26, y 11 to 46 | +1.5 |
| Back street, Nabat Aşurbəyova küçəsi, at the gate (x 25, y 21) | +1.5, level with the floor in the gate |
| The same street towards the right corner (x 28, y -15) | about +1.2 |
| Right side, Bəşir Səfəroğlu küçəsi, y below -34 | about -1.8 |
| Before the front, x below -46 | not seen in any photograph; -1.8 is likely |
| Left side, y above 25, between the mosque and the school | 0, level with the court |

The heights outside are estimated from photographs of the walls (the wall stands about 3 m over the back street and 4.8 m over the street on the right), not
measured.

## Where it leaves the first model, and why

The sizes come from four photographs solved as cameras together (`Taza Pir Mosque 13`, `5` and `7` and the long view from the left, all on Commons), a few dots
of error each. The scale comes from the map: the minarets stand 20.8 m apart. The outline of the map (28.5 x 27.7 m) agrees with it.

| | First model | Now |
| --- | --- | --- |
| Direction of the front | -y | -x |
| Tip of the minarets | 33.0 | 31.7 m |
| Walk of the minarets | - | 25.4 m |
| Main cornice, top | - | 12.05 m |
| Gable over the portal | - | 17.1 to 18 m |
| Dome: top, distance across | - | 25.0 m, 18.6 m |
| Porch on the right | - | there |
| Court with wall, gate, stairs, fountain | - | there |

Outer lines now (low x, high x, low y, high y): all heights -45.97, 28.07, -32.75, 46.06; walls at 10.6 to 11.3 m -13.81, 13.51, -14.67, 14.07; minarets at 20
to 22 m -13.14, 10.34, -10.43, 14.03 (the high x and y there belong to the dome and its lamps).

## What to take out of the map

| Way | What it is |
| --- | --- |
| 174900792 | the mosque |
| 379525880, 379525881 | the two minarets |
| 379525882 | the dome |
| 379525870 | the wall round the court. The model has it from the front corner on the left round the right side to 20 m past the gate. The last 14 m, to the school, are left to the map |

## What stands around it, within 60 m (for the map)

- **Left (y above 25):** the school and offices, four floors, pale yellow stone, pointed windows in pairs, a flat roof with small stone bulbs (OSM 174900780). Before
  it, half sunk in the court, the library: one low floor with a wide flat dome of blue glass in a pierced stone ring, round it a low stone wall with pierced
  panels (OSM 379525884, 380450288). The strip between the model and the library is paved like the court.
- **Behind (x above 28):** a narrow street of dark asphalt with a dark stone pavement; on its far side low old houses of one and two floors and new towers further off.
- **Right (y below -34):** a street, about 1.8 m lower, then Mərkəzi Park: clipped hedges, cypresses in rows, long flat pools with fountains, pale paving, flower beds.
  A footbridge from the park reaches the court near x -16, y -29 (OSM 781132714). A white iron gate at its end
  is seen from far away only, so the wall is closed there.
- **Before the front (x below -46):** a footpath leaves the court near x -44, y 17 (OSM 379525872), through a second gate with stairs down. It is not built: photographs show
  only its inside.
- Paving of the court: squares of 1.75 m, red-brown granite with pale lines, dark bands, small white stones at the crossings, laid slantwise.
- Must not be there: trees or parked cars in the court, houses against the wall.

## Colour

Compared by numbers, sRGB and in brackets red over green and green over blue in linear light:

| Place | Photograph | Render |
| --- | --- | --- |
| Stone in the sun | dome 164 148 131 (1.25, 1.30) | front, light of the game 204 187 162 (1.22, 1.38) |
| Front under a blue sky, no sun | none; at dusk 117 99 81 (1.43, 1.52) | 198 191 180 (1.08, 1.14) |

The photographs differ much among themselves (the oldest are very yellow), so the stone sits in the middle: warm and pale, a few courses ochre, a few grey. The paving is
red-brown, 121 111 112 in the light of the game.

## Writing

- On each of the twelve fields of the dome stands the word "Allah" (الله) in golden square letters. It was drawn after a photograph, letter by letter, and reads the right
  way round. Please do not mirror this model.
- Not readable in the photographs, so left out on purpose: the golden band under the walk of the minarets (now a plain ornament), the gable over the portal (plain
  golden rings), the names in the blind niches, the plates and the word over the gate. Please do not add writing there.

## What still differs

- The inside is not built: dark glass and closed doors.
- The carving is our own drawing in the same places and of the same kind, not a copy line for line. The iron of the gate is plainer than the real one.
- The second gate at the front and the end of the footbridge are missing (see above). The front wall is LIKELY: it follows the map and the pattern of the other walls.
- Left out: a small cellar door at the foot of the left wall, a low shed along the back wall inside the court, the lamp posts of the court.
- The back is seen in few photographs; its windows follow the left side.
- The niches of the walk of the minarets are simpler than the real stalactites.
