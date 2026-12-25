# Ismailiyya palace (İsmailiyyə sarayı)

Laid stone by stone from code. `palace.py` is the building, `sizes.py` its main sizes, `textures.py` paints the tile pictures, `view.py` holds the eyes
for the test pictures, `check.py` its numbers for the proof. Carving, ropes, tracery and tiles come from `kit/carve.py`. Sources: `SOURCES.md`.

| | |
| --- | --- |
| Palace | 963,000 triangles, 8 materials, 13 pictures up to 2048 px, 50 MB |
| Hull for cars (`IsmailiyyaHit.glb`) | 472 triangles, closed, thinnest part 0.54 m |
| Build on a Linux laptop | about 100 s on the processor; two builds gave the same file |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/ism/Ismailiyya.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/ism/Ismailiyya.glb hit=/tmp/ism/IsmailiyyaHit.glb
nice blender -b --factory-startup -P view.py -- /tmp/ism/Ismailiyya.glb /tmp/pictures left right street door near ribbon side gallery back above sky=<some .hdr>
```

The first command writes the palace and the hull side by side. The second stops with 1 if anything is wrong. `gpu=OPTIX`, `quick` and `keep=1` are for trials.

## How the sizes were found

x runs to the right along the street front, y to the back, z up, metres; the middle and the turn are those of the first model.
The cameras of three photographs (from the left above, twice, and from the right corner) were solved together with the main sizes; `view.py` keeps them
as `left`, `left2`, `right`, so a render can lie next to its photograph. Everything else was measured in photographs taken straight on.

| | |
| --- | --- |
| Ground floor | front line y = -29.05 at the corner parts, -28.60 in the middle; ledge at 8.42 m |
| Corner parts | 10.8 m wide, upper wall .33 m behind the ground floor |
| Middle | seven columns 3.93 m apart, six ogee windows, round windows at 18.1 m |
| Roof | cornice 20.95 to 21.68 m, stone lace to 23.6 m, piers 23.95 m |
| Highest points | gables about 29.5 m, spires about 27.4 m |

### Where it leaves the first model, and why

- The first model had pilasters 0.6 m deep in front of the corner parts (y = -29.6). The photographs show none: the ground floor is one flat wall there,
  so the foot of the front lies at -29.05 (plinth -29.15).
- The first model ended at 26.47 m. The solved cameras put the gable tips at 29.5 m and the spires at 27.4 m.
- Ledge, twisted corner shafts and gutter boxes reach further out than the old box, all above 8 m; at the foot nothing does.
- The back walls follow the old outline to 0.1 m.

## Ground

The pavement is flat at the door. The street falls to the left, towards the park; walls and steps go 3 m below zero, so the ground may fall that far.

## Colour

Shell limestone, warm yellow above the ledge, a little paler and greyer below. Average of a wall, linear, red against green and blue against green:

| Photograph | Photo | Render |
| --- | --- | --- |
| 118, front in evening sun | 1.54 / 0.41 | 1.34 / 0.54 |
| 057, front, sun from the side | 1.12 / 0.49 | 1.23 / 0.60 |
| 123, long side in sun | 1.20 / 0.76 | 1.27 / 0.56 |
| 041, front in shade | 1.28 / 0.67 | 1.10 / 0.77 |

The photographs differ more from each other than from the render: evening sun gives gold, open shade grey. The two rows of three factors behind `up` in
`build.py` move all stone, below and above the ledge.

## What stands around the palace, within 60 m

For the map; none of it is in the model. Read from the photographs and OpenStreetMap.

- Front: pavement of pale grey stone slabs, 6 to 8 m wide, average colour in the sun #BDB6AC. On it, along the kerb, clipped green hedges about 1 m high in
  low stone beds, with small round trees (olive and laurel, 3 to 4 m) between them; none stands before the door. Then Istiqlaliyyat street, dark asphalt.
- Black iron street lamps with two arms and white globes, about 7 m high, at the kerb, one near each corner.
- Left: a service road along the side at about x = -26 with parked cars and a barrier; behind it Sabir park with tall trees (up to 15 m) and lawns.
  At the back left, steps lead up from about (-26, 27) to (-25, 47).
- Back left: the wall of the old town with a round tower, about 9 to 12 m high, touches the bare brick end of the palace. The model's wall is only plain
  field stone and brick there.
- Right: a small court paved with grey slabs, open to the street, with a seated bronze statue on a block of red-brown granite (about 2 m) on two or three
  round grey steps; a low hedge. The neighbour, the Institute of Manuscripts, starts at about x = 34.
- Yard at the back: asphalt, no lawn.
- Must not be there: trees or lamps closer than 3 m to the front wall, grass at the foot of the walls, flags drawn into the wall (the flag poles at the
  door are left out).

## What still differs

- The curtains and rooms behind the glass are the painted ones of the kit, the same set as at Government House.
- The tile fields follow the pattern of the photographs, but the scrolls are drawn freely.
- The plain back walls to the yard are guessed: no photograph shows them near.
