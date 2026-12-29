# Cəfər Cabbarlı, from inside

Own pieces in Cabbarli.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-cabbarli/build.py -- out=<dir>/Cabbarli.glb
    python3 metro-cabbarli/cabbarli_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-cabbarli/check.py -- <dir>/Metro.glb,<dir>/Cabbarli.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Cabbarli.glb out.jpg eye=22,.3,1.65 to=50,0,1.5 wide=84 white=4300 station=metro-cabbarli/station.json table=metro/pieces.json,metro-cabbarli/pieces.json

The platforms lie from x = 0 to 102, the narrow hall between the pylons from 10.5 to 60. Three escalators go up towards -x to a hall under the station square. At the other end of the hall ten steps go up to the tunnel to 28 May.

## Sizes, and how they were read

From the metro's own pictures: the eye stands about 1.7 m high in the hall and 1.45 m on the platform (a seat with its back is 0.85 m high).

| What | Size |
|---|---|
| hall between the pylons | 4.5 m wide, stone to 1.95 m, crown 3.55 m |
| ways through | 2.3 m wide, 2.26 m high towards the hall, 3.08 m under the hood towards the platform; 7.7 m from one to the next |
| platform | 3.7 m from the pylon to the edge, stone to 2.65 m, over it the cornice like lace |
| fields of stone behind the track | 6 m, white panels between them |
| steps | ten, 15 cm each |

## Guessed

- The second platform. The photos show one platform, and a hall with ways through on both sides. One text says that the two tracks lie on both sides of 28 May. Here both tracks lie beside the same hall, so that trains stop in both directions.
- How deep it lies: 30.8 m, and the escalators climb 26.2 m of it. metro-list says why it was moved.
- How many bays the hall has (six), and where it lies along the platform.
- The hall upstairs. No photo shows it. It has the stones of the station.
- The posters, the seats' places, the screens.

## The way to 28 May

The door `may28` in station.json is the open end of the tunnel, 1.5 m over the platform. 28 May has its own open end, the door `cabbarli`. In the game the two stations do not meet: that end lies about 124 m away and 9 m deeper, behind a track. The game takes the player from one door to the other.

## Works of art

A plaster relief and a carpet of red marble are written about, but no photo shows them. They are not built.

`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
