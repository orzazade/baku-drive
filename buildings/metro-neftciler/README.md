# Neftçilər, from inside

Own pieces in Neft.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-neftciler/build.py -- out=<dir>/Neft.glb
    python3 metro-neftciler/neftciler_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-neftciler/check.py -- <dir>/Metro.glb,<dir>/Neft.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Neft.glb out.jpg eye=27,.3,1.65 to=60,0,2.6 wide=84 white=4600 station=metro-neftciler/station.json table=metro/pieces.json,metro-neftciler/pieces.json

The platform lies from x = 0 to 102, sixteen bays of 6 m between two end pieces of 3 m. At both ends broad stairs go up to a hall. The names of the end at x = 0 have a 2.

## Sizes, and how they were read

From the metro's own pictures: people and trains on the old ones, the station plates and the seats give the scale.

| What | Size |
|---|---|
| platform | 8.4 m wide |
| columns | 0.7 m across, sixteen strips, two every 6 m, 4.7 m apart |
| beams | one every 1.5 m, 3.7 m over the floor |
| fields of light | 6.2 by 1.06 m, a grid of 16 by 13 cm |
| marble behind the track | up to 3.6 m |
| mosaics | shield 3.9 by 2.95 m, round one 2.5 m, long one 5 by 2 m |
| halls | 6.1 m over the platform |

## Works of art

The mosaics of the station are by Arif Ağamalov (1972). They are not copied. The three here have the shapes of the old ones and show our own pictures: drilling towers in the sea before a sun, a drop of oil, a road on piles with towers and tanks. The code draws them stone by stone. The long relief in the hall is our own too; the real one hangs in the passage.

## Guessed

- How deep it lies: 10.6 m (0.6 m more than first listed, so that the trains can climb).
- Where along the wall the mosaics hang and how many there are; one of each stands on both sides.
- The hall: only the passages are on pictures, their stone, beams and floor are used.
- Where the seats, the screens and the names stand.

`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
