# Fire station with the domes, Heydar Aliyev avenue

Folder `dome-house/`, name `DomeHouse`: a fire station of yellow stone. Four big round arches on columns over brown timber gates, two square towers with pale green domes and round windows, a big clock in a round gable, and a wide green dome with a railing behind it.

- **No free photograph of this house was found.** It is built from the outline of the map and the written description of the task. Compare it with a picture before it gets a close-up.
- Place: way 366730305 of OpenStreetMap, lat 40.413802, lon 49.902522, turn 147.5 (counted as in `../first-outlines.json`), x to the right of the front (south-west), y to the back (south-east). It replaces **this one map house and nothing else**.
- Zero is the yard before the gates. The height in `at` (24.2) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 133 m away). The game's land decides.
- Nothing solid stands over a road. The yard before the gates ends about 8 m before the middle line of the avenue's road; the map's service road to the gates runs over it.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/DomeHouse.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/DomeHouse.glb hit=<dir>/DomeHouseHit.glb
      blender -b --factory-startup -P view.py -- <dir>/DomeHouse.glb <pictures> front left gate above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline from OpenStreetMap: 29.1 x 23.1 m. The towers stand 45 cm before it.
- 11.2 m to the edge of the roof: from the task.
- The map calls the house a fire station (three levels), and its service road leads to the long side at the avenue. So the gates face north-west.

## Guesses

- All heights above the roof edge: towers 16.2 m, small domes to 22.3 m with their points, wide dome to 22.8 m.
- Size of the gates (4.4 x 6.0 m), of the clock (2.2 m across) and of the domes (5.2 and 11.5 m across), and where the wide dome stands.
- One gate in each tower and two between them.
- The windows over the gates, both sides, the rear, the ledges, the colours, the hands of the clock.
- The map says three levels; two rows of windows are built.
- Trees and grass beside the yard.
