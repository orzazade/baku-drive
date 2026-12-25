# Baku Olympic Stadium

The stadium by Lake Boyukshor (Heerim Architects, 2015, about 68,700 seats). It is built as it stood in **2024**: the newest photographs of the outside
are from September and November 2024. The house itself has not changed since it opened. The white halls of the climate conference that stood round it that
autumn were temporary and are left out.

| | |
| --- | --- |
| Files | `OlympicStadium.glb` (26.0 MB), `OlympicStadiumHit.glb` (what cars bump into, 2,724 triangles) |
| Triangles, materials, pictures | 460,804, 10, 13 |
| Build | about 24 s with 5 threads |
| Size | skin 301 m across, terrace 337 m across, roof up to 60.7 m above the ground |
| Zero | the paving round the terrace, in the middle of the pitch |
| Place and turn | as in `first-outlines.json` |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=OlympicStadium.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P check.py -- OlympicStadium.glb hit=OlympicStadiumHit.glb
blender -b --factory-startup -P view.py -- OlympicStadium.glb <folder> near ramp p_ramp p_air sky=<some .hdr> samples=40 scale=.5
```

`shape.py` holds the sizes, `skin.py` the cushions, the steel behind them and the roof, `bowl.py` stands, field, doors, terrace, ramps and the hull.
`textures.py` makes the pictures. General parts for round buildings are in `kit/ring.py`. Sources and licences: `SOURCES.md`.

## What was wrong with the first model

- **Too small.** Its skin had a radius of 137 to 140 m and its terrace 150.5 m. The map and the photographs both say 150.6 m and 168.5 m.
- **Ramps.** It had two, to the north and to the east-south-east, ending about 217 m from the middle. There are three, 120 degrees apart: north, east and
  south-west. They run down to 331 m from the middle, the south-western one to 380 m.
- **Height.** 64.3 m; the photographs give 60.4 m for the inner edge of the roof (published: about 60 m).
- Place and turn were right: the middle of the map outline lies 5 cm from its zero.

So the new model is larger than the old outline at the foot. The map must make room for it.

## Shape

Two photographs were solved with one set of sizes: one from the south-western ramp, one from the air in the north. The scale comes from the outlines in
OpenStreetMap. The top row fits the air photograph with 60 cushions within one pixel; 56 and 64 fit worse.

| | |
| --- | --- |
| Skin | 10 rows of 60 air cushions, each about 14.6 by 3.1 m, bulging on both sides |
| Lower and upper edge | 13.95 m and 51.5 m high, radius 145.5 m and 150.6 m: it leans outwards |
| Slits | 1.15 m wide, slanted; each row stands a third of a cushion to the right of the row above |
| Roof | 420 half-round ribs (estimated from their spacing), 6 dark joints, opening of 197 m |
| Sun blades | inside the opening, only east and west, 10 m wide |
| Terrace | 7.3 m high, 120 columns under its edge |
| Ramps | 82 m wide where they leave the terrace, then 35 m |

## Decided here

- **Night.** The cushions are the only thing in the material `HeroSkin`, so the game can make them glow, all in one colour or in a moving pattern. By day it
  gives no light. `HeroLamp` holds floodlights and lamp heads. Neither has been tried at night.
- The slits are real openings. One looks through them at steel, columns, stands and the sky behind, as in the photographs.
- Stands are smooth slopes with a picture of the seats; they fade from teal below to white at the top. The high upper stands are only east and west.
- The space under the terrace is open between the columns, about 22 m deep. Its floor belongs to the map.
- The hull has terrace, walls, columns and ramps, so a car can drive up and round. The leaning posts are inside its wall.
- Words: only the names of the gates (N, S1, E2 ...). The yellow boards have no text. The name sign in front of the south-western ramp stands outside the model.
- The white painting on ramps and terrace (June 2015, partly still there later) is left out.

## Colour

Linear, red / green / blue. Sunlit concrete of the terrace wall against a sunlit cushion is .76 / .66 / .53 in one photograph and .80 / .75 / .65 in another;
the model has .70 / .64 / .55 before shade and weather.

## What still differs from the photographs

- In the photographs the slits look a little narrower from far off.
- Guessed: the rooms behind the glass, the wall under the terrace, which gate has which name (only S was seen, the others follow its boards), the
  length of the eastern ramp.
- The south-western ramp ends on higher ground in reality. Here all three end at zero.
- The steps of the stands, the tunnels of the players and the press boxes are missing.
- It has not been seen in Unreal.

## What the map needs around it, within 60 m

Metres in the model's own directions: x to the right, y to the back, which is roughly north.

- **Ground**: level at zero, out to about 230 m from the middle, also under the terrace (in to 146 m) and at the feet of the ramps.
  North ramp foot at (4, 331), 42 m wide; east (331, -4), 42 m wide; south-west (-194, -327), 30 m wide.
- **Paving**: pale grey-beige blocks right round the terrace, darker asphalt on the car parks.
- **North**: open car park with rows and tall lamp masts, on both sides of the ramp.
- **West**: a round car park, x about -295 to -170, y -80 to 65.
- **South**: a low oval house of two storeys with a wall of small white panels, x -44 to -1, y -282 to -202. The map needs a model for it.
- **Lawns** between the ramps, with young trees in rows, clipped hedges, low concrete walls and dark metal fences.
- **South-west**, in front of the ramp: a wide square of pale blocks with a slanted white name sign about 2.5 m high (estimated).
- **Lamps**: slim masts with a round head on terrace and ramps are in the model. Tall masts with several floodlights stand in the car parks.
- **Must not be there**: the white halls and fences of 2024, cranes, the terrace and ramps of the first model, trees or lamps inside 171 m or on the ramps.

## Proof

- Two builds of the same state give the same two files (sha256 `18843db2bafbdbb8…` and `20a5fd2973ed9d67…`).
- `check.py` ends with 0: no open edges, no holes in 147,607 looks, no doubled faces in 120,000 samples, 600 cushions, nine measured spots.
- A copy with three mistakes on purpose (a row of cushions missing, a radius of 149 m, bodies without ends) fails eight checks.
