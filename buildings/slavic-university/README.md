# Bakı Slavyan Universiteti, Süleyman Rüstəm street 6

Folder `slavic-university/`, name `SlavicUniversity`. A university of the Soviet years: a high block with a mosaic of 18.6 by 7.25 m over a dark red porch, a long wing with four rows of windows in pairs, a north wall of patched sandstone with tall windows.

- Place: OpenStreetMap way 222091561, turn 252: the model's front (-y) looks east-north-east, to Süleyman Rüstəm street; the sandstone wall looks north. It takes the place of that box. The outline covers the ring of the map by 0.95 (with the sign of the turn changed 0.11).
- Zero is the pavement before the porch; 10.1 in `at` is **estimated** from the land. The walls go down to -6 m, the land falls to the west.
- `HeroPoster` is the mosaic, with its own picture in `textures/`; `HeroPane` is the windows.
- `ground.json` holds the pavement before the porch.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/SlavicUniversity.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SlavicUniversity.glb hit=<dir>/SlavicUniversityHit.glb
      blender -b --factory-startup -P view.py -- <dir>/SlavicUniversity.glb <pictures> photo street door north wing air back sky=<some .hdr>
      blender -b --factory-startup -P textures.py       draws the mosaic again; the build does not need it
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo` stands about where the photographer stood.

## Sizes and where they come from

- Seven street photos of 2015 were solved together with the length of the map (73 m along the street, 43 m along the north wall): middle error 3.8 pixels of 1920.
- The block is 20.85 m high to the wall top, 21.3 m with the roof edge; the wing 19.05 and 19.4 m. The mosaic stands from 5.65 to 12.9 m. The red band is .42 m thick, 2.87 to 5.65 m high.
- Windows of the wing: pairs of 2 x 2.45 m every 6.12 m, floors of 3.72 m. North wall: ten windows of 2.22 m every 3.56 m, 5.05 and 4.45 m high.

48,684 triangles, seven materials.

## What is real, what is guessed

- **Mosaic**: our own simple drawing with the colours and the order of the real one: the writing man with the golden feather in the middle, round pictures of poets, dome, bird and scroll, towers, green arcs. It is no copy, and the faces are nobody's portrait. The lower right part hides behind a tree on every photo.
- **Name**: `AZƏRBAYCAN RESPUBLİKASI TƏHSİL NAZİRLİYİ` and `BAKI SLAVYAN UNİVERSİTETİ`. The first word, the second, the third and the start of the last line can be read on the photos, the rest is filled in. The ministry has another name today; whether the board was changed is unknown. The round blue sign is a plain disc, not the real one.
- **Porch**: the two piers on the left and the plaques are measured; the third pier is seen from the side; the doors stand behind a tree and are **guessed**.
- **Ground floor of the wing**, its far end, the south wall, the yard: no photo, guessed with the same windows.
- The photos are of 2015. What was changed since then is unknown.

## Still wrong

- In reality two big evergreen trees stand before the porch and hide a third of the mosaic; the game has to plant them.
- The stones of the north wall are laid by chance, dark ones mostly in the upper half as on the photos, not stone for stone.
