# Şah İsmayıl Xətai, from inside

Own pieces in Xetai.glb, the shared ones (tracks, tunnels, clocks, posters, steps) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-xetai/build.py -- out=<dir>/Xetai.glb
    python3 metro-xetai/xetai_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-xetai/check.py -- <dir>/Metro.glb,<dir>/Xetai.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Xetai.glb out.jpg eye=36,0,1.4 to=58,0,1.45 wide=84 white=4600 station=metro-xetai/station.json table=metro/pieces.json,metro-xetai/pieces.json

The platforms lie from x = 0 to 102, the hall between the pylons from 14.6 to 58.1. The escalators go up towards -x. The shapes of pylons, tunnel, round hall and way out come from `metro/pylons.py`.

## Sizes, and how they were read

From four photos. The yellow strip on the floor, taken as 30 cm wide, gives the metres; the doors in the end wall agree within a tenth.

| What | Size |
|---|---|
| hall between the pylons | 7.1 m wide at the floor, 6.6 m at the cornice, crown 4.9 m |
| ways through | 2.3 m wide, 2.78 m high; the pylon between two of them 5.4 m, the one in the middle 14.8 m |
| pylons | stone foot 0.72 m, white quilted panels over it, leaning 25 cm into the hall |
| wall behind the track | brown granite to 8 cm over the platform, white panels to 2.07 m |
| escalators | four, 48.7 m high (from the metro's own page) |
| round hall | 16 m across, band of golden net at 2.8 m, ring of light 7.7 m across |

## Guessed

- The second platform. The photos show one side only; the other is its mirror. One text says that only one side is in use.
- Where the hall lies along the platform, and how long its end pieces are.
- The size of the round hall and the two ways to the street, 4.5 m each. They are laid so that both street doors stand on their entrances of the map.
- The pavilion over it is not built here.

## The wall at the end of the hall

There the real station shows bronze figures and the head of a poet. Ours has the same stepped plates and golden arches with jugs and branches, and no person.

## Place on the map

`map` in station.json: both street doors lie on the two entrances of OpenStreetMap. The middle of the platform is where metro-list had it; the bearing of +x is 76.2 degrees, metro-list said 80 and is corrected.
