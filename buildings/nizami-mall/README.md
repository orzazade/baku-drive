# Nizami Mall, at the Nizami metro station

Folder `nizami-mall/`, name `NizamiMall`. A ribbon of flats, 25 m deep, that follows the street round three bends. In the south a dark tower: a corner of gold mirror glass over its whole height, two wavy bays, rounded open balconies, a silver giant column on the avenue side, a low dome. Then a white front of fourteen floors with four stacks of round balconies and flat strips of windows between them. In the north, facing the metro, a round white nose: fifteen rows of balconies between three grey giant columns, two set-back floors, a wide ledge, a crown floor and a small gable on the roof. Under all of it three high floors of shops.

- Place: OpenStreetMap way 383798607, turn 0: x runs to the east, y to the north. It takes the place of that box. The gold-beige tower behind it (way 222090635) and the green glass house to the north (way 222090637) are other houses and stay.
- Zero is the pavement at the south-east end. The street climbs about 3 m to the nose, so the lowest metres are in the ground there. The walls go down to -3.2 m. The height in `at` (-6.9) is **estimated** from the land.
- `Glazing` is every window, the gold glass too. No `Lamp`.
- `ground.json` holds the pavement along the shops and eight plane trees.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/NizamiMall.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/NizamiMall.glb hit=<dir>/NizamiMallHit.glb
      blender -b --factory-startup -P view.py -- <dir>/NizamiMall.glb <pictures> photo south nose avenue drive back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo`, `south` and `nose` stand where the car with the camera stood in 2019, `avenue` far down Azərbaycan avenue.

## Sizes and where they come from

- Four street photos were solved together with the outline of the map (77 points, middle error 2.5 pixels of 4000). The place in one photo's own data was about 55 m wrong; the metro house in its background shows the solved place is right.
- One floor is 3.235 m. The white front ends at 58 m, the dark tower at 55 m (dome 58.5 m), the nose at 72 m. The map says 14 floors; the photos show 3 floors of shops and 14 above them, on the nose 3 more over 15 rows.
- Balconies, columns and strips on the long front are good to about 30 cm, on the nose to about 1 m.

## What is seen and what is guessed

- Seen: the whole street side from the south-east corner to the nose, and the upper half of the south side from far away.
- The height of the dark tower comes from one small, far picture: good to about 3 m.
- Guessed: the side to the yard, the west side of the nose, the lower half of the south side, the flat roofs.
- The words "RESTORAN" and "RESTAURANT" hang there in 2019. Names and logos of shops are left out; the two large posters are white with grey stripes.
- The photos are from June 2019. Shops change.

## What is still wrong

- The band on the balconies carries a fine woven pattern; here it is a row of diamonds, and plain grey above the seventh floor.
- The gold glass really mirrors the sky and the houses opposite; here the panes have five fixed colours.
- The round balconies have a softer lower edge than the model.
- The forked columns under the flat roof at the metro side are simple, and their number is a guess.
- The steps up the side street at the south corner are missing.
