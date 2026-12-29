# Elmlər Akademiyası, from inside

Own pieces in Elmler.glb, the shared ones (tracks, tunnels, clocks, posters, steps) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    python3 metro-elmler/elmler_station.py                 # writes station.json and ways.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-elmler/build.py -- out=<dir>/Elmler.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-elmler/check.py -- <dir>/Metro.glb,<dir>/Elmler.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Elmler.glb out.jpg eye=31.5,0,1.65 to=60,0,2.2 wide=84 white=4400 station=metro-elmler/station.json table=metro/pieces.json,metro-elmler/pieces.json

The platforms lie from x = 0 to 102, the hall between the pylons from 23.9 to 73.3. Three escalators go up at both ends: at +x to the round hall in the house, at -x to a hall under the street. `ways.json` holds the three ways from the round hall to the street doors; the build reads it.

## Sizes, and how they were read

From two photos of the hall. The people on the older one (1.7 m) give the metres.

| What | Size |
|---|---|
| hall between the pylons | 7.8 m wide, stone to 2.45 m, crown 5.2 m |
| one bay | 6.6 m: way through 2.4 m, pylon 4.2 m with a red niche of 1.1 m in its middle |
| ways through | round top at 3.65 m, cuts into the vault |
| chandeliers | 1.3 m across, one over the middle of each way through |

## Guessed

- Both platforms and the wall behind the track. No photo shows them. They have the stones of the hall and a band of red.
- How deep it lies: 60.4 m. metro-list says why it was moved. The round hall lies 0.8 m over the pavement; five steps lead down to each door.
- How many bays (seven). With seven, both halls come to lie where the map has their doors.
- Both halls upstairs, and that the second one also has three escalators.

## Works of art

The carved frames and the medallion are our own drawings in the size and place of the real ones. The real medallion shows an open book; ours is a star.

`tracks`, `waiting` and `benches`: see metro/README.md.

## Place on the map

The street doors `street`, `street 2`, `street 3` stand exactly on the entrances 14120427905, 14120427906 and 5161326967 of OpenStreetMap. The middle of the platform is where metro-list has it.
