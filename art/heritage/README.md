# Old houses, churches and halls

Ten known buildings of Baku, copied from photos. [Placements](places.json) · [Sources](SOURCES.md) · Pictures

Each file is one mesh in metres. Its front looks to −Y, the middle is the middle of the map outline, and z = 0 is the highest ground near the front, the height the city gives a landmark. The walls go at least 3 m deeper, so slopes stay covered. The numbers come from `check.py`, which reads the finished GLB.

| File | What it is | Width × depth × height (m) | Triangles | Materials |
|---|---|---|---:|---:|
| [ArtMuseum1.glb](ArtMuseum1.glb) | Museum of Art, De Boure's palace, Niyazi Street 9 | 33.8 × 52.2 × 22.0 | 40,158 | 4 |
| [ArtMuseum2.glb](ArtMuseum2.glb) | Museum of Art, the old girls' school, Niyazi Street 11 | 46.4 × 62.5 × 21.2 | 32,745 | 3 |
| [LutheranChurch.glb](LutheranChurch.glb) | Lutheran church | 19.4 × 32.7 × 44.9 | 21,110 | 4 |
| [MusicAcademy.glb](MusicAcademy.glb) | Academy of Music | 71.1 × 53.1 × 23.6 | 34,480 | 2 |
| [Manuscripts.glb](Manuscripts.glb) | Institute of Manuscripts | 56.8 × 56.5 × 15.7 | 38,168 | 4 |
| [EconomicUniversity.glb](EconomicUniversity.glb) | University of Economics, Istiglaliyyat Street | 124.4 × 80.9 × 32.4 | 81,397 | 4 |
| [PuppetTheatre.glb](PuppetTheatre.glb) | Puppet Theatre | 32.4 × 42.9 × 18.7 | 74,494 | 4 |
| [MyrrhbearersCathedral.glb](MyrrhbearersCathedral.glb) | Cathedral of the Holy Myrrh-bearers | 25.7 × 37.1 × 29.1 | 64,333 | 4 |
| [CatholicChurch.glb](CatholicChurch.glb) | Catholic church of the Immaculate Conception | 72.8 × 91.6 × 42.7 | 17,593 | 3 |
| [NationalLibrary.glb](NationalLibrary.glb) | Akhundov National Library | 98.3 × 68.7 × 26.1 | 51,160 | 4 |

The heights count spires, needles and crosses. Only the university and the Catholic church carry their own names; the monogram over the theatre door is left out.

## Build, check, look

```sh
python3 sites.py
blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py -- PuppetTheatre
blender -b -t 4 --factory-startup --python-exit-code 1 -P check.py
blender -b -t 4 --factory-startup --python-exit-code 1 -P views.py -- PuppetFront
```

`sites.py` reads the map and writes `places.json`; `python3 sites.py --corners PuppetTheatre` prints an outline in the model's own metres with the ground at each corner. `old.py` holds what the old houses share: windows, arches, cornices, columns, stone rails. It builds on `../north/kit.py` and `../places/stone.py`. `views.py` also lays a render beside its photo in `target/compare/`, if the photo is in `target/heroes/heritage/`.

`check.py` fails on more than 90,000 triangles or 4 materials, walls that end above −2.98 m, faces without area, more than 0.6 % of rays that meet the back of a face, a map outline less than 97 % covered, a road that runs into a model, or a `places.json` that is not current. Two churches have a lower limit for the outline (90 % and 88 %), because the map draws a plain box where the church leaves corners free.

## Putting them in the city

- `replaces` in `places.json` names the map houses that must go.
- **University of Economics**: the order named way 134925203. That house stands 2 km away on Murtuza Mukhtarov Street. The famous one on Istiglaliyyat Street is way 152110144, and that is the one built here.
- **Cathedral**: the order put it on Shamsi Badalbeyli Street. The coordinates on Wikimedia Commons and a second listing in a web search both point to 40.3897, 49.8210. Way 377851489 stands there and has the right size, among long rows that look like the old barracks it was built for. The map does not name it, so this is likely, not proven.
- **Museum of Art**: two files, because the houses stand apart on a slope. The palace walls go 5 m deep.
- **Catholic church**: it stands 1.5 m further south than the outline, and its yard wall is 2.7 m from the middle of the lane behind it. The yard is paved in the model.
- Ground falls about 2 m from front to back at the cathedral. The white foot of its walls gets taller there.
- Not tried in Unreal, and not built into the city yet.

## What is guessed

Heights were read from photos against the map's widths, so they can be off by a metre or more.

- **De Boure's palace**: the long sides past the first corner, the back, the roof.
- **Girls' school**: the court and back walls, the number of windows on the long east side, the balcony rail.
- **Lutheran church**: the back wall and the inner corners.
- **Academy of Music**: the set-back front wings below their top row, the sides on the court, the back. A small light well is left out.
- **Institute of Manuscripts**: the long sides past the first bay, the court, the chimneys, how deep the raised middle goes.
- **University of Economics**: the court, the south and east sides, the roofs, where exactly the two domes stand, the number of windows.
- **Puppet Theatre**: the whole west side past its first bay (made like the east side, without a door) and the back.
- **Cathedral**: the low rooms beside the altar on the north side, the altar end, the back of the roof. The green roof colour comes from small patches in one photo.
- **Catholic church**: the size of everything (worked out from people and stone rows in the photos), the east end, and all of the parish house behind, which no photo shows.
- **National Library**: the west end, the court, the long wall on Nizami Street, the windows inside the entrance. The statues are the right number in the right places, but not portraits. Two are from the 1960s photo and may be gone.
