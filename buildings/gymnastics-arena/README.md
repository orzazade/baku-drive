# National Gymnastics Arena

The low hall on the airport road, by the Koroglu metro station (opened 2014; the ribbon builder's slides name Broadway Malyan). It is built as it stood in **spring 2015**: the
newest free photographs of the outside are from March 2014 to May 2015. Newer ones (up to 2025) show only the inside, so changes since then are unknown.

| | |
| --- | --- |
| Files | `GymnasticsArena.glb` (10.5 MB), `GymnasticsArenaHit.glb` (what cars bump into, 2,144 triangles) |
| Triangles, materials, pictures | 154,484, 9, 11 |
| Build | about 9 s with 5 threads |
| Size | walls 121 by 165 m, with terrace, stairs and front step 141 by 192 m, 22.1 m high |
| Zero | the pavement in front, 3.3 m below the floor of the hall |
| Place and turn | as in `first-outlines.json` |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=GymnasticsArena.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P check.py -- GymnasticsArena.glb hit=GymnasticsArenaHit.glb
blender -b --factory-startup -P view.py -- GymnasticsArena.glb <folder> street near p_front above sky=<some .hdr> samples=40 scale=.5
```

`shape.py` holds the sizes and the lines of the ribbons, `skin.py` glass, stone, roof and ribbons, `grounds.py` terrace, stairs, rails, letters and the hull.
`textures.py` makes the pictures. `pipe` and `cloth` in `kit/ring.py` were made for this house. Sources and licences: `SOURCES.md`.

## What was wrong

- **The skin.** The task spoke of a pleated skin of narrow panels in changing colours. No photograph shows one. The hall has a leaning glass wall with
  **three waving ribbons of white cloth** in front of it, stretched between two steel pipes each. The colours are light: at night the ribbons are lit in
  the colours of the flag, blue, red and green from the top down.
- **Outline.** The first model was lopsided. The outline in OpenStreetMap is symmetric to one metre, about an axis turned 11 degrees against the clock from the
  model's y. Its middle lies 5 m to the left of the zero. The round nose looks at the airport road, the flat back away from it.
- **Height.** 25.1 m; the photograph gives 22 m for the rails on the roof.

So the new model does not fit the lines in `first-outlines.json`. The checks hold it to its own.

## Shape

The front photograph was solved for its camera (rms 2.7 pixels of 900) with the map outline and the heights in the ribbon builder's section drawing.

| | |
| --- | --- |
| Wall | leans outwards 21 cm for each metre; glass 14.4 m high above the hall floor, panes 1.42 m wide |
| Stone | the back half: lying slabs in light grey, mid grey and sandy yellow, falling to 11.9 m at the back corners (estimated from the drawing) |
| Ribbons | inner pipe 0.45 m, outer pipe 3.6 to 4.6 m before the glass; 33 thin masts on the roof, each with a wire down through the three outer pipes |
| Ribbon heights | read from the photograph on the front; on the right flank after the drawing; on the left flank after a photograph taken while it was built (rough, about 1 m) |
| Ends of the ribbons | on the right they bend down to the terrace one inside the other, on the left they run together into the stone wall |
| Roof | a slatted cover curves up behind the edge and lies flat over it; its height comes from its skyline in the photograph |
| Terrace | 3.3 m above the pavement, wide stairs down, pale slabs between them, a lower step with a glass rail before the doors |

## Decided here

- **Night.** Each ribbon has its own material and nothing else is in it: `HeroRibbonBlue` (top), `HeroRibbonRed`, `HeroRibbonGreen` (bottom). By day all three are white
  and give no light. The game makes them glow. Not tried at night.
- The glass is not see-through; a picture of the foyer lies on it. The hall inside is not built: from outside one sees only the foyer.
- The glass of the rails is plain dark green instead of clear, so from the front it hides the foot of the main doors.
- The house's own name stands on the front rail and "NGA" on the slab, as in the photographs. Its logo and the drawing under the name are left out.
- The ground is level all round. In truth it falls towards the back on the right side, by about 2 m.
- Not seen in any photograph, so kept plain: the back wall with its gates, the stairs on the flanks behind the drawings' last one, the roof behind the cover.

## For the map

Everything counted from the model's zero, x to the right, y to the back.

- **Room.** Keep x -72 to 70, y -104 to 89 free. The outline has moved and turned against the first model, so roads and paving that touched the old one must be cut anew.
- **Height.** Level at 0 round the terrace; the parts go 3 m into the ground.
- **Before it:** a pavement about 7 m wide in front of the lower step, its kerb near y -105, then the wide airport road, y -105 to -190. The beige wall at x 18 to 35 is part
  of the model and stands on the pavement, 1 m high.
- **Left** (x -110 to -130): the link road to the motorway. **Right** (x 45 to 85, y -20 to 110): rows of parking.
- **Paving** pale, 10 to 15 m wide round the stairs; beyond it lawn with pines and round bushes. A green strip between pavement and road on the left.
- **Lamps**: tall dark street lamps with several arms along the airport road. None close to the hall.
- **Behind** (y 125 and more): open ground and the white air dome of the training hall, which is a building of its own.

## Checks

Every check passes, on a fresh copy of the repo, and two builds give the same file. A copy with three mistakes on purpose (walls leaning half as much, no roof, no cover) fails
fourteen of them. Not tried: Unreal, and the ribbons at night.
