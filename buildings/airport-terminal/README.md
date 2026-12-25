# Airport, Terminal 1

Terminal 1 of Heydar Aliyev International Airport, Baku (Arup, 2014). It is built the way it stood in **2025**: with the green glass
tunnel to the buses, without cranes or scaffolding. The newest photographs are of September 2025.

| | |
| --- | --- |
| Files | `AirportTerminal.glb` (43.5 MB), `AirportTerminalHit.glb` (what cars bump into, 1,436 triangles) |
| Triangles, materials, pictures | 534,241, 10, 15 |
| Build | about 26 s with 5 threads, 1.0 GB |
| Size | 290 m wide, 282 m deep, roof about 35 m high in the middle |
| Zero | the pavement before the front doors |
| Front | towards -y: car park, loop roads and taxis |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=AirportTerminal.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P check.py -- AirportTerminal.glb hit=AirportTerminalHit.glb
blender -b --factory-startup -P view.py -- AirportTerminal.glb <folder> street door air sky=<sky.hdr> samples=40 scale=.5
```

`shape.py` holds the sizes, `shell.py` the glass and the roof, `front.py` canopies, doors, tunnel, signs, paving and beds, `piers.py` the
arms towards the aircraft. `hall.py` builds the rooms behind the glass and photographs them into `textures/` (10 minutes, only needed when the
rooms change); `textures.py` makes roof, paving and lawn. Sources and licences: `SOURCES.md`.

## The drop-off road is not raised

There is no upper road, no ramp and no bridge in front. The road lies at ground level, 12 to 15 cm (estimated from the kerb in the photographs)
below the pavement. The paving in the model lies at +4 cm and ends at the kerb, y about -101.4 to -99.2.
The map's road should therefore lie at about -0.10 m.

## First model

`first-outlines.json` was right about the front, the place, the turn and the widest lines: the house keeps within 4.3 cm of them, arms included.
Heights, lean and roof are new, they come from the photographs.

## Shape

The cameras of three photographs were solved together with the shape: one from the air (April 2018, about 1.9 km away) and two from the pavement
(September 2025). The scale comes from the outline in OpenStreetMap.

| | |
| --- | --- |
| Glass panes | 1.95 m wide, rows of 3.14 m, 442 columns round the house |
| Lean of the glass | 24.7 degrees outwards |
| Upper edge | 21 m in the middle of the front, 17.4 m at the wing tips, 13 m at the north tip, 27.6 m on the two long sides |
| Roof | one soft hill, about 35 m in the middle |
| Rooflights | 31 six-sided ones: a large one with a ring in the middle, three more rings, three at each tip |
| Middle canopy | tips at 8.4 and 9.1 m, arch 5.5 m, feet at (-6.3, -81.7) and (26.6, -80.9) |
| Side canopies | mouth 4.2 m high |
| Bus tunnel | mouth 2.4 m high at (32.1, -84.3) |

`check.py` holds spots that were read off the photographs with the solved cameras, and the solved height of the glass edge at five places.

## Decided here

- **The glass is closed.** `BRIEF.md` allows no see-through material. A real hall (floors, lights, tree-shaped columns, desks, wooden cocoons) was built
  and photographed pane by pane from the height of a passing car, and the panes carry these pictures. They are half metal, so the engine mirrors
  the surroundings in them. Seen from far off to the side the hall does not shift the way a real one would.
- The cocoons stand close to the front glass so that they show from the road. In the real house most stand deeper inside.
- Six fixed arms with twelve fixed drums. The bridges that move to the aircraft are left out. Three arms are in the first outlines, the other three come
  from OpenStreetMap. Advertising on the arms is left out.
- Words on the model: HEYDAR ALIYEV AIRPORT on two garden signs, BUS STATION, GİRİŞ / ENTRANCE, ÇIXIŞ / EXIT. No airline or shop.
- Night: lamps and letters are the material `HeroLamp`; the game can make it glow, and `HeroHallA`, `HeroHallB` and `HeroSide` with their own
  pictures. Neither was tried.

## Colour

Linear, red / green / blue, against the white rim of the canopy in the same picture:

| | Photograph | Render |
| --- | --- | --- |
| Front glass | .133 / .205 / .172 | .088 / .120 / .108 |
| Front glass, another part | .111 / .173 / .150 | .093 / .139 / .107 |
| Side canopy | .521 / .714 / .908 | .530 / .675 / .901 |

## What still differs from the photographs

- The front glass is darker than in the photographs, by a fifth to two fifths in green.
- The north-east arm ends farther out than on the 2018 photograph. OpenStreetMap is newer, so it was taken.
- The bus tunnel is shorter and has fewer white rings than the real one. Its place is right to about a metre or two (estimated).
- Guessed: the doors under the canopies, the rooms behind the back and side glass (their pictures repeat), the undersides of the arms.
- Under the canopies it is darker than in the photographs, because the lamps there do not shine in the test pictures.
- It has not been seen in Unreal.

## What the map needs around it, within 60 m

Metres in the model's own directions: x to the right when you stand in the car park and look at the front doors, y from the car park towards the aircraft.

- **Before the doors**: the dark granite paving with white dots is in the model. Then the kerb, and a taxi lane along it.
- **Roads**: asphalt, level, no ramps. Middles at y about -105, -117 and -130, with narrow kerbed islands between. Three wide zebra crossings, at x about
  -33, 10 and 53. At both ends the roads turn in loops.
- **Car park**: from y about -134 to -264, x -100 to 121. Open, asphalt, full of cars.
- **Under the wings**: service roads at y about -80, west from x -64 to -105, east from x 80 to 130.
- **Gardens**: west x -110 to -66, y -134 to -85; east x 84 to 131, y -125 to -80. Dense green shrubs, a clipped hedge along the edge, dark slim
  cypresses near the signs. The model has only the signs, two lawns and four beds.
- **Kerb**: clipped hedge boxes in dark planters.
- **Lamps**: tall masts with floodlight heads in the car park and on the apron, small yellow signs on posts.
- **Palms**: none in any photograph.
- **Behind**: asphalt aprons with stands of lighter concrete, yellow and white lines; a hedge between gardens and apron.
- **Must not be there**: a raised road, cranes, scaffolding, a second terminal or arms from the first model inside this one.

## Proof

- Two builds of the same state give the same two files (sha256 `d229060877c2203b…` and `65f845fdeeac7230…`).
- `check.py` ends with 0: no open edges, no holes in 152,768 looks, no doubled faces in 120,000 samples.
- A copy with two mistakes on purpose (the glass edge 2 m too high, the rounded rim left out) fails: open edges, holes, wrong heights.
