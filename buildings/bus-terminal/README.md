# Baku International Bus Terminal, 2009

Moscow avenue, on the road to Sumqayit. A floor of shops half in the slope, the open floor of the buses on top of it, over that a white deck on steel trusses. On the deck stand six blue
drums hung from lattice masts, with glass halls between them, and in the middle an open hall under a vault of glass that hangs from eight steel columns. Built as it stands in
**November 2025**: with the white field over the light blue glass at the end of the row, and the dust of years on the vault.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/BusTerminal.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/BusTerminal.glb hit=<dir>/BusTerminalHit.glb
    blender -b --factory-startup --python-exit-code 1 -P view.py -- <dir>/BusTerminal.glb <pictures> front ramp gate hill square terrace yard above door link hall

`terminal.py` holds the parts (shops terrace ramps deck under drums links vault columns inside lamps pots) and the hull for cars, `build.py` lays them, colours them and writes the file.

## Place and size

Place, turn and front of the first model are right: (-3722.7, 5270.8, 91.5), turn 65.6. -y looks to the bus yard, +y to the highway, **the end at -x is the entrance with the big letters**.
x is right as seen from the yard, z up, metres; 0 is the forecourt before the shops.

| | first model | this one | from |
| --- | --- | --- | --- |
| deck | 250 x 80 | x -120.2 to 117.0, y -32.2 to 18.7 | OpenStreetMap way 1514065916 and the photographs, within half a metre of each other |
| square before the hall, part of the deck | none | x -24.2 to 24.4, y up to 45.0 | the same |
| floor of shops | y -38.8 to 12.6 | x -114.5 to 117.0, y -74.0 to 17.4 | photographs of the terrace and the front |
| drums, middles | up to 8 m too far inwards, 4 to 5 m beside in y | x -99.4, -63.7, -28.0, 35.5, 69.6, 104.75, y -7.4, each 13.2 x 36.6 | OpenStreetMap, the ends checked on photographs |
| top of the columns | 33.3 | 37.3 | photograph from the hill |

The model with its two ramps goes from x -166.0 to 117.3 and y -74.2 to 45.0. **Two parts of the first outline were wrong: the shops were too shallow by 30 m, and the columns too low by 4 m.**
Heights: floor of the buses 8.3, white edge of the deck 12.35 to 15.3, floor of the deck 15.2, top of the drums 26.6, of the masts 30.9, vault 21.3 at the edges and 26.0 in the middle.
The cameras of four photographs were solved together with these sizes; the scale comes from the map, the heights may be off by 3 %.

## What is guessed

- The long side to the bus yard: no photograph shows it from the ground. It has the white panels, the yellow stripe and the shop windows of the front.
- The far end at +x, where the hotel stands, and the side of the glass halls that looks to the yard (built as the mirror of the one to the highway).
- How far the ramps run out, and the outer edge of the terrace (y -74, from one photograph; within 3 m).
- The room under the hall: only the red moving stairs and the oval opening are known.

## Colour

Averaged in linear light, each against something white or steel in the same picture.

| | photograph | model |
| --- | --- | --- |
| blue drum in the sun, against a steel column (hill) | .55 as bright; blue to red 1.9 times that of the column | .58; 1.9 times |
| vault, against a steel column (hill) | 1.07, yellowish grey | .67, on purpose darker: from the square the same glass is dark |
| blue drum against the white field (gate, soft light) | .60 | .56 |
| glass of the halls against the white band over it | .15 to .3, green, a bright sky stands in it | .09, green, darker on purpose |

## What still differs from the photographs

- The badge between the two big names on the deck is left out, and so are the signs of the shops, flags, screens, the information pillar and posters. The name of the place itself stays, as at the airport.
- The vault is one closed skin with the look of dusty glass; one can't see the sky through it.
- The real struts beside the drums are lattice poles, here they are round poles that grow thinner upwards.
- The shop fronts under the ramps are dark openings; the photographs show changing stalls there.

## What it replaces, and what stands around it within 60 m

Out go the OpenStreetMap ways **1514065916, 283564693, 283564687, 1329966344 to 1329966352, 283564698** and **1205959554 to 1205959558**. Everything else stays, also the **hotel** at the
end of the row (283564686 and 283564706, x 126 to 196, 7 floors): white, with a band of round windows and a dark glass corner to the highway. It is a house of the map and not part of this model.
The low trade rows 1206233854 to 1206233862 (y -86 to -96) stay too. In metres of the model:

- **The game's roads:** way 33849 (at x -122) and ways 96963, 96964 and 96968 (y -55 to -35, x -178 to -114) run through the place of the ramps. The model brings both ramps itself, from x -166 to
  -114.5: y 17.65 to 27.2 and y -58.0 to -33.4, foot at height 0. The roads end at x -166 and go on over the terrace at height 8.3, where buses drive at y -33 to -46.
- **Free room:** y -74 to -84 the lane of the yard before the shop windows; x -114 to -166 between the ramps the forecourt, open to people.
- **Forecourt**, x -166 to -114.5, y -33 to 17: paving of large beige slabs with a darker field to the left, height 0. No lawn.
- **Service road** along the highway side, y 28 to 44, in a cut beside the deck; its outer wall is bare concrete about 6 m high with a railing on top.
- **Highway** (way 1548246996, y about 77), level with the deck. The square meets the road before it at y 45, height 14.9.
- **Yard**, y below -84: asphalt.
- **Trees seen in photographs** (places within 5 m): a silver spruce at (-137, 6), a fan palm at (-134, 4) and one at (-137, -26), clipped round bushes at (-133, 1) and (-134, -22), dark cypresses and
  spruces at (-150, -26) and (-145, -30), deciduous trees 8 m high along the drive at x -200 to -180, y 10 to 25; low pines at the edge of the highway at x 45 to 110, y 48 to 54; four slim cypresses at
  x 60 to 75, y 60. Nothing grows on the deck but the bushes in pots, which are in the model.
- **Lamps:** black posts with two hanging lanterns on the forecourt at (-140, 9) and (-140, -24).

### Height of the ground round the walls

| place | height | |
| --- | --- | --- |
| before the doors (-114.5, -8) | 0.0 | measured, is the zero |
| forecourt (-150, -8) | 0.0 | measured, with people and cars on it |
| foot of the ramp at the highway (-164, 22) | 0.0 | measured, photograph from the ramp |
| service road at (-90, 36) | 7.9 | measured on the wide photograph of the highway side |
| edge of the square (0, 45) | 14.9 | measured on the same photograph |
| edge of the highway (80, 48) | 15.0 | measured, photograph from the hill |
| corner (117, 17) | 8 | guessed from the service road |
| corner (117, -74) | 0 | guessed |
| yard (0, -76) | 0 | guessed; the yard is flat in the photograph of the terrace |

## Numbers

273,318 triangles, 9 materials, 16.4 MB; hull 896 triangles, with the forecourt, the floor of the buses under the deck, both ramps and the square free to drive on. A build takes about 20 s.
Two builds gave the same file (sha256 dfb102de36c1..., hull 1c46eadc1417...). `check.py` ends with 0: no open edges, none of 162,026 looks meets the back of a surface, none of 120,000 spots
lies on two faces in one plane. Built without the drums on purpose it ends with 1 (outline of the upper part moved by 92 m, 4 checks failed).
