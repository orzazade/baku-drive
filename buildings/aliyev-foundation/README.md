# Heydar Aliyev Foundation, Azneft square

Folder `aliyev-foundation/`, name `AliyevFoundation`: six floors of grooved honey stone on the corner of İstiqlaliyyət and Niyazi. A round tower with a drum and a silver dome stands on the corner; in the middle of each front there is a portal under a tall stone lattice.

- Place: OpenStreetMap way 133160748, turn 204.48: x runs along the front on the square, from the tower (left) to the west, y to the back. It takes the place of that box.
- Zero is the pavement at the tower. The height in `at` (-20.3) is **estimated**: land of open-meteo.com, shifted by what the finished buildings round it differ from it (between 2 and 9 m, so it can be wrong by some metres). The game's land decides. The walls go down to -3.4 m.
- `Glazing` is every window. No shops, no lamps, no name on the front: there is none in the photos.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/AliyevFoundation.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/AliyevFoundation.glb hit=<dir>/AliyevFoundationHit.glb
      blender -b --factory-startup -P view.py -- <dir>/AliyevFoundation.glb <pictures> photo drive door back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo` stands where the photographer of the 2016 picture stood.

## Sizes and where they come from

- Outline from the map. Heights of all floors, windows and portals from two photos solved together (the corner of 2016 and the front on the square of 2013): the marks fit within 3 of 1920 pixels on average, 14 at worst (far end of the side front). Street photos of 2019 gave the same heights within 3 %.
- Main ledge 33.8 m, portals 34.8 m, dome 43 m, tip 46 m. The list of the game said 30 m.
- Glass, frames and stone by the photo of 2016, taken under cloud: stone in light 205 180 146, median 194 168 132.

## Still wrong, or guessed

- The dome is smooth; the real one has scales. The carved fields under the windows are a row of stars, the real ones have fine leaves.
- The stones of the hanging row under the ledge are plain steps; the real ones are little pointed shells.
- The two sides at the back and the top floor under the metal roof come from one picture from above (2019): number of windows guessed. From the avenue nobody sees the top floor, in the photos and here.
- Behind the wooden doors nothing is known, both are drawn the same.
