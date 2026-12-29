# State Maritime Academy, Zərifə Əliyeva street 18

Folder `maritime-academy/`, name `MaritimeAcademy`. An old corner house of pale stone with four floors: large windows and two doors below, two floors of round arched windows between small pillars, stone with deep joints, iron balconies, two pairs of columns at the right end, a smooth floor on top behind the letters DƏNİZ AKADEMİYASI, a stone parapet, a grey metal roof.

- Place: OpenStreetMap way 152192175, turn 288.95: x runs along the front to the south, y to the back (east). It takes the place of that box.
- Zero is the pavement at the doors. The height in `at` (-17.0) is **estimated** from the finished buildings near it. The game's land decides; the walls go down to -3.2 m.
- `Glazing` is every window. No lamps, no shops.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/MaritimeAcademy.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/MaritimeAcademy.glb hit=<dir>/MaritimeAcademyHit.glb
      blender -b --factory-startup -P view.py -- <dir>/MaritimeAcademy.glb <pictures> photo drive door back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo` stands where the drone stood.

## Sizes and where they come from

- Outline from the map. Heights and places of the windows from one drone photo of the whole front, its camera solved from the ends of the front on the map: 50 marks, the worst 4 of 900 pixels off. A height can be wrong by half a metre.
- Parapet 22.0 m, main cornice 17.6 m. The list of the game said 17 m.
- Counted in the photo: nine windows on a floor, their arches, balconies, doors, columns, drain pipes and air conditioners.

## Still wrong, or guessed

- **The side to Zərifə Əliyeva street is guessed.** No free photo shows it. It has the order of the front, with eleven windows. A photo of this side is what the house needs most.
- The south and the back are plain rows of windows, guessed too. The inner part of the roof is closed; the photo does not show if there is a yard.
- Carved leaves over the arches and the heads of the pillars are simple blocks here.
- The date of the photo: the page says 2013, but the hotel behind it was built after that. It is likely from 2016 to 2018.
- The dark trees in front are not here.
