# Map data for Baku

Kept apart from the game's own art because of the ODbL licence.

| File | What | Source and licence |
|---|---|---|
| `source/osm-central-baku-2026-12-23.json.gz` | Roads, buildings, crossings, lights, trees. Box 40.350,49.810 to 40.420,49.900 | © OpenStreetMap contributors, ODbL. Query: `source/osm-query.txt`, overpass-api.de, 23 Dec 2026 |
| `source/srtm-30m-n40e049.tif` | Ground height, one point per 30 m, whole metres | NASA SRTM GL1, through OpenTopography's public bucket (`raster/SRTM_GL1/SRTM_GL1_srtm/N40E049.tif`). Cited as: NASA Shuttle Radar Topography Mission (2013), SRTM GL1, distributed by OpenTopography, https://doi.org/10.5069/G9445JDF |
| `source/houses-extra-2026-12-23.json.gz` | 5,742 houses that OpenStreetMap lacks, and heights seen from space | Shapes: Overture Maps Foundation, Microsoft, ODbL. Heights: 3D-GloBFP, Che et al. 2024, CC BY 4.0, doi:10.5281/zenodo.11391077, file `Albania_Andorra_Austria_Azerbaijan.rar`, put right with the heights read from photographs. Shapes picked by `tools/citygen/src/bin/houses.rs` from Overture (`overturemaps download --type=building`, release of Dec 2026), heights by `bin/heights.rs`. On 420 houses with a good photograph the middle miss is 1.9 m |
| `source/osm-more-2026-12-24.json.gz` | The same for the bigger map: 43,415 pieces, 66 barriers that lift. Box 40.345,49.805 to 40.440,49.890. Read after the first file, which wins | © OpenStreetMap contributors, ODbL. Same query, 24 Dec 2026 |
| `source/houses-more-2026-12-24.json.gz` | 29,837 houses OpenStreetMap lacks in that box, 28,346 with a height seen from space. Those inside the old centre are skipped, `houses-extra` has them | As `houses-extra`. |
| `source/osm-more-southwest-2026-12-24.json.gz` | What the two files before it lack in the west and the south: 57,556 pieces. Boxes 40.328,49.770 to 40.440,49.832 and 40.328,49.825 to 40.360,49.900 | © OpenStreetMap contributors, ODbL. Same query, 24 Dec 2026. overpass-api.de answers 406 to a caller without a program name of its own |
| `source/houses-more-southwest-2026-12-24.json.gz` | 31,204 more houses there, 30,355 with a height seen from space. Their numbers start at -200001 (`houses-more`: -100001) | As `houses-more` |
| `source/osm-more-east-2026-12-24.json.gz` | What the files before it lack in the east, up to the Olympic Stadium: 103,296 pieces. Box 40.350,49.889 to 40.445,49.965 | © OpenStreetMap contributors, ODbL. Same query, 24 Dec 2026 |
| `source/houses-more-east-2026-12-24.json.gz` | 36,642 more houses there, 35,857 with a height seen from space. Their numbers start at -300001 | As `houses-more` |
| `source/srtm-30m-n40e050.tif` | The same for 50 to 51 degrees east. Its first column is the last one of the file before it | As `srtm-30m-n40e049.tif`: `raster/SRTM_GL1/SRTM_GL1_srtm/N40E050.tif`, read 25 Dec 2026 |
| `source/trees-2026-12-26.bin.gz` | 583,483 trees: place, height, crown, and how green the spot is in winter and in summer. Made by `tools/citygen/src/bin/trees.rs` from the two maps in the next column. 12 bytes a tree, see the head of that file | High Resolution Canopy Height Maps v2, Meta and World Resources Institute, CC BY 4.0, tiles 1230001103, 1230001112, 1230001121, 1230001130 ([registry](https://registry.opendata.aws/dataforgood-fb-forestsv2/)). Contains modified Copernicus Sentinel data 2026 ([registry](https://registry.opendata.aws/sentinel-2-l2a-cogs/)), 4 January, 18 February and 22 August. Both read 26 Dec 2026 |
| `source/green-2026-08-22.bin.gz` | How green the ground is in summer, one point per 10 m | Contains modified Copernicus Sentinel data 2026, 22 August |
| `source/osm-more-airport-2026-12-25.json.gz` | What the files before it lack along the airport road and at Heydar Aliyev International: 24,305 pieces, 414 buildings, 1,705 roads and paths, runways, taxiways, aprons, stands and 54 car parks. Boxes 40.4299,49.9296 to 40.4497,50.0356 and 40.4299,50.0344 to 40.4722,50.0733, and of those only what lies on the strip of tiles in `tools/citygen/src/region.rs` | © OpenStreetMap contributors, ODbL. 25 Dec 2026. The query with `way["aeroway"];node["aeroway"];way["amenity"="parking"];relation["amenity"="parking"];way["man_made"];` added |
| `source/houses-more-airport-2026-12-25.json.gz` | 6,162 more houses there, all with a height seen from space. Their numbers start at -400001 | As `houses-more`. East of 50 degrees both height collections go on in the file `e050_n45_e055_n40` |
| `source/mapillary-photos-*.json.gz` | Which street photos there are: old centre, north (63,394), east (55,393), west (7,972) and south (7,813; both mostly of 2015), far east (19,128). The photos themselves are not in the repo | Mapillary contributors, CC BY-SA 4.0. `photocity list` |
| `source/mapillary-things-*.json.gz` | Lamps, poles, benches, bins, signs that Mapillary recognised in them: 20,294 in the centre, 16,412 north, 14,879 east, 2,269 west, 4,418 south, 5,546 far east. Where the boxes overlap, `things.rs` keeps one | The same. `photocity things` |
| `central-baku-3d.jpg` | The grey city from above | Made from all of these |
| `central-baku.jpg` | Picture of the data. Grey building = floor count missing | Made from the two above |

## How good it is (measured 23 Dec 2026)

Box 40.355,49.820 to 40.385,49.865, about 3.8 x 3.3 km.

| Thing | Result | What it means |
|---|---|---|
| Roads | 116 km of streets, plus 76 km of yards and service roads | Enough for the first map |
| Joined up | 99.5% of road points can be reached and left again, one-way streets kept | Good. Turn bans were not tested (698 are in the wide box) |
| Buildings | 1,984; 1,097 have a floor count or height, which is 67% of the built area | The other third needs a guess, then our own film |
| Crossings | 766 crossing points, 124 traffic light points | Good |
| Lanes | 314 of 959 street pieces. Real width on only 3 | Weak: guess from street type, fix from film |
| Street lamps, trees | 72 and 556 | Far too few: place our own |
| Ground | From -29 m at the sea to 140 m | A real hill city |
| Slope of streets over 90 m long | Middle 2.3%, steepest tenth over 6.9%, top 13.8% | Copernicus 90 m data agrees (2.3%, 6.4%, 11.2%) |

**With the extra houses:** 7,098 houses in the small box, 5,026 of them new. 5,940 heights are guessed from neighbours, size and the
height from space: 70% of guesses land within 2 floors (tested on 4,304 houses with known floors).

Traps:
- The map gives no control tower at the airport, and no heights in metres there.
- Overpass answers 502 when it is busy, and the text of that answer looks like a file: look at the code it gives.
- A height from space is about 7 m too high for low houses here. Use it as a hint only.
- An Overpass answer with `out body; >; out skel` lists a node twice. The second copy has no tags and wipes out the crossings if it wins.
- Copernicus 30 m gives 404 for this tile. The 90 m version works.
- Radar height data includes roofs and is coarse: smooth it, and set road heights along the road, not point by point.
- Some blocks in the north-west show streets with few houses. Not known yet if they are empty or only not drawn.

## Which sources we may use (checked 23 Dec 2026)

The project is open source, so every source must be free for everyone, also for selling.

Google Maps, its pictures and Street View are out. Google's own pages say no, and we found no exception for games that cost nothing:
- "You may not use output [...] from Google Earth, Google Earth Pro, or Earth Studio to reconstruct 3D models or create similar content", and
  "Creating data from Street View images, such as digitizing or tracing information from the imagery" is on the not-allowed list. The non-commercial
  exceptions there are for printing, and for showing pictures and videos in things like news and blogs.
  https://about.google/brand-resource-center/products-and-services/geo-guidelines/
- "use Google Maps to create or augment any other mapping-related dataset" is forbidden. https://www.google.com/help/terms_maps/

| Source | Use it for | May we? |
|---|---|---|
| OpenStreetMap | Streets, house shapes | Yes, ODbL. Name it |
| Overture Maps, buildings | Missing houses: 7,884 in the small box, 5,742 of them from Microsoft. Only 1,205 have a height or floors | Yes, ODbL. Credit "© OpenStreetMap contributors, Overture Maps Foundation" |
| 3D-GloBFP | House heights | Yes, CC BY 4.0. Credit Che et al. 2024, doi:10.5281/zenodo.11391077 |
| GlobalBuildingAtlas LoD1 | House heights, used until 25 Dec 2026 | No: CC BY-NC 4.0, nobody may earn money with it |
| Our own film and photos | How everything looks | Yes, ours. No faces or number plates |
| Google Maps, Earth, Street View | Looking at, to plan filming | Not as a source, see above |
| Mapillary photos | - | Terms and Baku coverage not read yet |

Overture's streets are the same as OpenStreetMap's here (4,065 of 4,066), so we stay with OpenStreetMap for those.
A free Baku city in the browser that mixes the same sources: https://github.com/nomadical/metabaku
