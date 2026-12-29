# Sapphire Hotel, Səməd Vurğun street

Folder `sapphire/`, name `Sapphire`. Two towers of honey coloured stone, 47.5 m high, with a lower house of 42 m between them. To each street a front with a column of open balconies, a strip of blue glass, balconies between slender columns under a flat arch, a bay with tall blue glass that bends back to the corner, and on top four blue windows three floors high under a wide cornice. Below, a restaurant of two floors with large green glass between pillars. Letters: SAPPHIRE HOTEL & RESTAURANT, five stars, ARISTOKRAT RESTORAN.

- Place: OpenStreetMap way 178623077, turn 16.78: x runs to the east, y to the north. The photographed front is the side at x = 36. It takes the place of that box.
- Zero is the pavement at the restaurant door. The height in `at` (-8.9) is **estimated** from the finished buildings around it. The game's land decides; the walls go down to -3.2 m.
- `Glazing` is every window; the restaurant's panes are darker and greener. No lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/Sapphire.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/Sapphire.glb hit=<dir>/SapphireHit.glb
      blender -b --factory-startup -P view.py -- <dir>/Sapphire.glb <pictures> photo drive door west back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo` stands where the photographer stood.

## Sizes and where they come from

- Outline from the map. The front from one sharp photo with its real focal length: 39 marks on it fit within half a pixel of 1000, and the place that comes out lies about 6 m from the place written in the photo. Storeys come out at 2.96 m each.
- Height 47.5 m to the cornice, 51.4 m with the mast. The list of the game said 61 m, the map 20 levels; the photo shows sixteen rows and is clear about it.

## What is seen and what is guessed

- The west front is the mirror of the east one: seen from its right half in a photo of 2016. If it has letters is not known, so it has none.
- The lower house in the middle: its large windows on top, the open loggias and the round gable are in a photo of 2016, half hidden behind another house. Its lower floors are guessed.
- The long sides of the towers and all of the north side are guessed after the fronts.
- The map draws two small parts on the north side (about 12 by 5 m). The photo shows nothing there above the ground beside the east tower, so they are left out.

## Still wrong

- The letters are plain; the real ARISTOKRAT RESTORAN is in a curly script.
- The balconies' iron is simpler than the real one, the heads of the pillars are simple blocks.
- The small square with the fountain and the white plant tubs in front is not here.
- The photo is from 2014: the restaurant may have another name today.
