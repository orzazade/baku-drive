# Muhammad Mosque (Sınıqqala), Old City

The small mosque by the oldest dated minaret of the city, 1078/79: a hall of rough sandstone high over a lower yard, a half round tower behind the niche to Mecca, a stout round minaret with a
band of Kufic letters and hanging folds, and a corner block with two pointed doors on the street. Built as it stood in **2011 to 2019**; the street side as in **September 2026**.

| | |
| --- | --- |
| Files | `MuhammadMosque.glb` (19.7 MB), `MuhammadMosqueHit.glb` (what cars bump into, 548 triangles) |
| Triangles, materials, pictures | 382,157, 7, 9 |
| Build | about 25 s and 0.6 GB of memory with 5 threads |
| Size | x -10.5 to 9.4, y -4.5 to 9.3 (hall, minaret and stairs); minaret 23.6 m over the street, 28.7 m over the yard |
| Zero | the street at the corner beside the minaret. **The yard behind lies 5.1 m lower** |
| Place and turn | -665.0, -511.9 as in `first-outlines.json`, but **turn 148.5** in place of -141 |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=MuhammadMosque.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- MuhammadMosque.glb hit=MuhammadMosqueHit.glb
blender -b --factory-startup -P view.py -- MuhammadMosque.glb <folder> street yard p_front p_corner sky=<some .hdr> samples=40 scale=.5
```

`shape.py` holds the measured lines and heights, `hall.py` hall, half tower and corner block, `minaret.py` the minaret, `stairs.py` the way down to the yard, `hull.py` the hull, `carving.py` the
Kufic letters, `textures.py` the pictures.

## What was wrong with the first model

- **It stood about 70 degrees askew.** The right turn is 148.5: then the front (towards -y) looks to the street, 328.5 degrees by the compass, and the yard side with the niche looks to 148.5. Two
  things say so: the lines of street and houses in OpenStreetMap, and the shadow of the water spouts in a dated photograph (sun at about 140 degrees, the wall looks to about 150).
- **It was flat.** The yard behind lies 5.1 m under the street, so the back wall is 13.7 high and the front only 8.5.
- The minaret was 18.9 high; it is 23.5 over the street. The outer lines are new for all these reasons and do not fit those of the first model.
- OpenStreetMap has no outline of the mosque, only node 5004580825. The scale comes from the depth of the house next door, from door heights and from people in the photographs. It can be off
  by 4 %.

## Shape

Six photographs were solved (`SOURCES.md`). Metres; x to the right seen from the street, y to the back:

| | |
| --- | --- |
| Hall | no true rectangle: corners (0.85, 5.44), (-10.45, 5.44), (-10.45, -1.55), (1.65, -2.40); band at 7.75, teeth up to 8.53 |
| Half tower | middle (-4.75, 5.72), radius 1.44 at the foot, 1.17 on top |
| Corner block | corner (-6.24, -4.20), 4.85 high; doors 1.93 and 1.88 high |
| Minaret | middle (4.27, 0.82), radius 2.99 at the street, 2.38 at 16.35; balcony 18.15 to 19.85, drum up to 22.55, top 23.5 |
| Yard door | x -1.95 to -3.33, foot -5.03, tip -2.87 |

## Round 2 (26 December 2026)

- **The stones are flat.** Edges 9 mm where they were 21, joints 10 mm deep where they were 29 (85 on the round walls), filled with pale mortar as on the photographs. They are smaller, too: rows of 16 to
  35 cm in the hall, 19 to 31 cm in the minaret, and stand out from each other by a centimetre or two at the most. Low down they are rougher.
- **Grey-beige, not greenish yellow**; brown, violet and fresh stones differ less from their neighbours.
- **The minaret is a little crooked**: its top stands 17 cm towards the lane and its sides waver by 2 cm. Judged by eye, no photograph is good enough to measure it.
- **The ring of folds** has deeper hollows with soot in them; the stone lace over it, the band of writing and the drum stay.

## Colour

Means in sRGB; in brackets red minus blue. The game shows the texture about 1.3 times lighter in the sun.

| | Photographs in the sun | Texture | Picture, light of the game |
| --- | --- | --- | --- |
| Wall | 180 164 129 (51), 178 166 152 (26), 184 177 161 (23) | 172 158 131 (41) | 167 154 133 (33) |
| Minaret | 185 170 138 (47), 179 170 153 (26), 159 138 101 (58) | the same stone | 155 143 124 (30) |
| Wall in the shade | 128 114 101 (27) | | 122 112 96 (26), on the minaret |

## Decided here

- **The writing.** Round the minaret runs a line of the Quran in Kufic; which one, I could not find out, and the photographs do not show it well enough to read. The Bismillah stands in its place, and
  on the slab beside the street door too.
- **The stairs** between street and yard are only half seen in the photographs. The lower flight, the landing and the rail fit them; the upper flight beside the minaret is an estimate.
- The side of the hall towards the house next door is hidden from the streets and is plain.
- The signs (dark metal on the street, pale stone in the yard) carry lines, no readable words. Lamps, cables, dishes, the rain pipe and signs are left out.

## What the map must change around it (within 60 m)

- **Take out** the first model. No OpenStreetMap way stands for the mosque, so none has to go.
- **Ground**: the street (y below about 2) lies at x -40: -1.3; -11: -0.22; -6: -0.05; 1.6: 0; 5: 0.28; 16: 1.0; 45: 2.6. **The yard** (y above 2 behind the hall, above 3 behind the minaret,
  above 5 right of x 7) lies at -5.13, flat up to y 9, then falling 0.035 for each metre. Between them stands a wall; the mosque and its stairs fill it from x -10.5 to 9.4. Left and right of that the
  map must build the step itself (houses stand there).
- **Paving**: grey slabs in the street (OpenStreetMap footway 165508025) and pale slabs in the yard. No lawns. Kinds and lines are in `ground.json` (`ground.py` writes it; line of the street from OpenStreetMap, ODbL).
- **Stairs**: the model brings the stairs from the street at x 7.8 to 9.1, y 3 down to the yard at x 0.9, y 6.6 to 9. OpenStreetMap ways 176821574 and 1279671256 are these steps; do not
  draw them twice.
- **Lamps**: in the yard posts with one white ball, about 3.8 high; one stands at about x -4.6, y 9.3 (from a camera), a second one near the foot of the stairs (seen, not measured). A black iron rail
  runs along the yard at about y 8.5, 1 high. On the house left of the corner block one lantern on a bracket, about 3.5 high.
- **Trees**: none close by.
- **Houses**: way 425529868, the house left of the mosque, begins where the corner block ends, at x -10.5, and is higher than the hall; its line in OpenStreetMap is rough and must be pushed
  there. Way 1326224053 stands right.

## What still differs

- Real stones are broken and washed out in layers here and there, deeper than ours, most of all low on the minaret and on the half tower.
- The large folds under the balcony are plain hollows; the real ones have carved palmettes between them. Part of the real drum is patched with fresh yellow stone.
- The lean of the minaret is a guess.

## Proof

On a Linux laptop, 26 December 2026:

- `check.py` ends with 0 ("ALL GOOD in 10 s"): no open edge, no hole, no two faces in one plane, outlines and hull in place, all measured spots where the photographs show them.
- Two builds gave the same file, byte for byte: `MuhammadMosque.glb` sha256 `769cd5d5c8af8c5b…`, `MuhammadMosqueHit.glb` `6ae83924798e9342…`.
- Pictures `drive`, `lane`, `p_tower`, `p_front` laid beside the photographs, colours measured on both (above).
- The planted mistake was tried in round 1 only (`check.py` found it); it was not tried again.
