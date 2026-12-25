# Sea terminal

The old passenger terminal on the seafront (Dənizkənarı Vağzal), between Neftçilər avenue and the water. The front is shown as in the photograph of 13 March 2024; the side to the sea after older photographs.

    nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/SeaPort.glb
    nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SeaPort.glb hit=<dir>/SeaPortHit.glb

Metres. x to the right seen from the avenue, y to the sea, z up; zero is the car park in front of the steps.

103,000 triangles, 7 materials, 14 pictures, 9.9 MB, hull 1,168 triangles, 8 s to build on a Linux laptop.

## The first model was wrong in two things

Checked against OpenStreetMap way 25402557 and six photographs whose cameras were solved (mean error 1 to 4 pixels).

- **Turn**: the side with the six pillars, the steps and the name looks at the avenue. The first model has it to the sea. The turn must be **162.5** degrees, not −17.5. The place (1227.3, 352.9) stays.
- **Height**: the edge of the roof is **17.2 m** high and the letters reach 19.5 m. The first model has 30.55 m.
- The outline 84.7 x 42.5 m of the roof is right. The walls stand 2 m inside it at the ends and 11 m inside it on the sea side, where ten round columns carry the roof.

## What comes from photographs and what does not

- Front, both wings, pillars, roof edge, steps, lawns with anchors, letters: from photographs.
- Sea side: columns, glass wall, terrace and the letters BAKI from two older photographs. The place of the steps to the quay is good to about 1 m.
- End walls: the left one from an evening photograph, the right one is its mirror.
- Roof behind its edge: only the small house on it shows in a photograph. The other machines are chosen.
- The bays beside the hall and the balcony over it: from the view of the drone and of 13 March 2024.
- Left out: hotel and restaurant signs, the canopy of the restaurant on the terrace, flags, the blue stair rail.

Colours, averaged in linear light, photograph under a grey sky: roof edge .28 to .34, wall .27, pillars .38, glass .02/.036/.043 to .038/.058/.062, granite .042 to .076, steps .09, floor of the plaza .53 to .80, lawn .10/.14/.04.

## What the map must know within 60 m (metres of the model, with the new turn)

It replaces way 25402557 and nothing else.

- **Free**: the model brings its own steps, lawns and terrace: x −43.3 to 43.3, y −27.8 to 24.2. Nothing else may stand there.
- **Level**: 0 all round. The plaza and the terrace of the model lie at 2.2.
- **Front**: asphalt car park from y −28 to about −50, with the service road (way 1415063209) at its far side. Neftçilər avenue passes at y −76. Lamps with two globes stand on the pavement at about (−24, −30) and (25, −30).
- **Left**: service road at x −58 (way 503888266), behind it the Crescent City tower (way 1067699501, x −116 to −63, y −25 to 11).
- **Right**: lawns (ways 1413346247, 1413346246) at x 46 to 71, trees (ways 1413346248, 1413346249) at x 84 to 116.
- **Back**: service road (way 1290401939) at y 35 to 40, then the promenade.
- **Paving**: pale slabs round the house, 5 m wide.
- **Trees**: four single trees at (80, 57), (70, 44), (69, 10) and (68, −10). None in front of the pillars.

## Files

`shape.py` measures, `skin.py` walls, windows and panes, `house.py` the four sides and the court, `roof.py` the roof edge, the pillars and what stands on the roof, `ground.py` plaza, steps, lawns, terrace, `hull.py`, `textures.py` makes `textures/`, `view.py` pictures from the places of the photographers.
