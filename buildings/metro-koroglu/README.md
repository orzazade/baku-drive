# Koroğlu, from inside

Own pieces in Koroglu.glb, the shared ones (tracks, tunnels, clocks, posters, SOS posts) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-koroglu/build.py -- out=<dir>/Koroglu.glb
    python3 metro-koroglu/koroglu_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-koroglu/check.py -- <dir>/Metro.glb,<dir>/Koroglu.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Koroglu.glb out.jpg eye=6.7,0,1.31 to=20,0,1.33 wide=79 white=5800 bright=.5 station=metro-koroglu/station.json table=metro/pieces.json,metro-koroglu/pieces.json

A platform between two tracks, close under the street, x = 0 to 102. Stairs and a hall at both ends. The shapes come from `metro/columns.py`, the stone from `metro/stones.py`.

## Sizes, and how they were read

From two photos down the middle of the platform. The eye stands 1.31 m high; the track (edge 4.2 m from the middle) gives the metres.

| What | Size |
|---|---|
| columns | two rows of 16, 6.0 m apart, 1.95 m from the middle, 0.56 m square; granite to 2.63 m, steel above |
| slatted ceiling | 4.20 m high, 2.55 m to each side |
| white beams at the sides | 4.95 m |
| wall behind the track | grey marble to 2.66 m, dark band to 2.86 m |
| hall upstairs | 22 by 17 m, pillars 3.24 m from the middle, vault 3.75 m |

## Guessed

- The stairs: number of steps, width, walls. No photo shows them. The hall lies 5.44 m over the platform.
- The hall at x = 0. One hall is on the photos; the second is the same one turned round.
- The way from the hall to the street, and the hall under the glass wedge: not built. The doors open into the passages under the street.
- The tunnels behind the ends of the platform.

## Doors and place on the map

`entrances` in station.json lists the ways in from OpenStreetMap and the door of the hall each one belongs to. The middle of the platform lies where metro-list has it.

`tracks`, `waiting` and `benches`: see metro/README.md.
