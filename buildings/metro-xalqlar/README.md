# Xalqlar Dostluğu, from inside

Own pieces in Xalq.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-xalqlar/build.py -- out=<dir>/Xalq.glb
    python3 metro-xalqlar/xalqlar_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-xalqlar/check.py -- <dir>/Metro.glb,<dir>/Xalq.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Xalq.glb out.jpg eye=27,.3,1.65 to=60,0,2.6 wide=84 white=4600 station=metro-xalqlar/station.json table=metro/pieces.json,metro-xalqlar/pieces.json

The platform lies from x = 0 to 102, sixteen bays of 6 m between two end pieces of 3 m. At x = 102 two escalators and stairs go up to a hall, at x = 0 broad stairs. The names of that end have a 2.

## Sizes, and how they were read

From the metro's own pictures: people on the old one, the seats, the ticket machine and the station plates give the scale.

| What | Size |
|---|---|
| platform | 8.4 m wide |
| columns | twelve sides, 0.6 m across, two every 6 m, 4.7 m apart |
| flowers of brass | two rings of eight petals, 1.2 m across |
| white discs | 2 m across, 0.26 m thick, their lower side 3.3 m over the floor |
| rings of bulbs | 3 m across, 36 bulbs, one every 12 m |
| marble behind the track | up to 3.6 m |
| halls | 7.5 m over the platform |

## Works of art

The plants on the walls of the real station are not copied. The two here (nine broad leaves, a young pomegranate tree) are our own drawings in the same manner: golden lines let into the marble, made leaf by leaf by the code.

## Guessed

- How deep it lies: 12 m. Which end has the escalators, and that stairs run beside them.
- Where the plants stand along the wall.
- The halls: the picture shows the passage before them; its stone, beams and floor are used.
- The broken marble in the floor is laid at random.
- Where the seats, the screens and the names stand.

`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
