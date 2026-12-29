# İdman Sarayı, the Sports Palace on Neftçilər avenue

Folder `sports-hall/`, name `SportsHall`. Also called Əl Oyunları Sarayı (palace of hand games). A long low box between the avenue and the boulevard, next to the Carpet Museum. Its mark is the white band on top: 6 m high, it leans outwards on all four sides and carries a grey net of waves, dashes and dots. Under it, on both long sides, thirteen pairs of windows (the upper ones with a flat pointed head) between sloping cream and white piers. The foot stands 2 m back and has six-sided windows. At the south end white piers carry the band down to the ground.

- Place: OpenStreetMap way 118055768, turn 260.5: the model's front (-y) looks west to the avenue. It takes the place of that box.
- Zero is the road in front. The walls go down to -3.2 m. The height in `at` (-23.9) is **estimated** from the land; the Carpet Museum beside it stands at -23.2.
- `Glazing` is every window. No `Lamp`.
- `ground.json` holds the pavement along the avenue.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/SportsHall.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SportsHall.glb hit=<dir>/SportsHallHit.glb
      blender -b --factory-startup -P view.py -- <dir>/SportsHall.glb <pictures> photo middle north drive back above sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo`, `middle` and `north` stand where the cameras stood in 2019.

## Sizes and where they come from

- Three street photos were solved together; two show the front from the south and the middle, one from the north. Most points fit within 10 pixels of 4000. The number of windows (13) was counted in two photos.
- The photos alone gave a length of 100 m, the map says 93 m. The model takes 6.00 m from window to window: then the band is 91.6 m long. So all heights hang on that: top of the band 18.8 m, **good to about 1 m**; the proportions are good to about 20 cm.
- The net was drawn by hand after a straightened photo: one wave is 22.2 m long, and the waves go on round the corners as in the photo.

## What is seen and what is guessed

- Seen: the whole avenue side, the south-west corner, the first two piers of the south end, the upper part of the boulevard side.
- Estimated from one photo: the white pleated tower and the smooth wall at the south-east corner, their place and height (about 20 m).
- Guessed: the north end behind the porch, the porch's depth and windows, the rest of the south end, the foot on the boulevard side, the order of the net on the white piers.

## Still wrong

- The net in the photo is made of thousands of small tiles; here it is dashes, a little coarser when you stand right below it.
- The bronze panel on the tower is only a frame with crossed bars.
- The low wooden house with green walls on the boulevard side (photo of 2015) is left out: it is another building and it is not known if it still stands. The lamp posts with four round lamps are left out too.
- The colours come from photos in evening sun and under clouds; between the two the model is a bit cooler than the evening photo.
