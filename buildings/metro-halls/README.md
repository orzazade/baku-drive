# The halls of the metro that stand in the street

Doors of the metro that are not at the bottom of a stair under the pavement. Without them a player stood before a plain house and could not see where to go in.

| Model | Which building | Outline | Seen on |
| --- | --- | --- | --- |
| `MayMetro` | the hall of 28 May: a sand-coloured band that leans out and rises to a high tip in the west, over glass; two sets of white doors | OpenStreetMap way 299627012 | photos of 2016 and November 2024 |
| `XetaiMetro` | the pavilion of Şah İsmayıl Xətai: pale stone, brass lattices, a leaning roof of dark wood with thin lines of light; doors in the south and in the east | way 331258188 | photo of 2019 |
| `NizamiMetro` | the front of Nizami: a flat white roof far out over the pavement with the name on it, stone lattices between glass doors | front 14 m of way 379529492; the house behind it stays | photos of 2018 and April 2026 |
| `MayPorch` | the second way out of 28 May, in the ground floor of way 384858670 | set against the wall of the house | a guess: the map calls it a glass hall in the ground floor, no photo was found |

Heights are read from photos, not measured: the tip of 28 May at 15 m, its low end at 8.2 m, the glass 4.2 m; Xətai 9 to 11.5 m with its roof; Nizami 7.5 m. The back of each hall is a guess. The back wall of 28 May has no doors here.
The metro's own mark of 2014 is left out, as every real mark: the way in is shown by a plain white M on a lit red box (`SignMetro` in `../underpass/things.py`), 1.2 m wide, with four faces, on a post, 6.2 m high.

`halls.py` holds the shapes and `GATES`, the places of the doors: the game puts its ways in there (`tools/citygen/src/bin/metro/stations.rs`, `STREET`). `ground.json` makes the pavement before Nizami level. The halls were shaped in a live Blender through its MCP.

```
nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/m/MayMetro.glb          all four; only=<name> for one, quick for no shade in the corners
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/m/MayMetro.glb hit=/tmp/m/MayMetroHit.glb
```

Stone, granite and the picture behind the doors come from `../president-office/`, `../finance-ministry/` and `../sahil-gate/`. Photos (Wikimedia Commons, the metro's own pages) were only looked at; none is in this repo or in a texture.
