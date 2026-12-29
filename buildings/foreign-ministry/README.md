# The Ministry of Foreign Affairs (Xarici İşlər Nazirliyi), Şıxəli Qurbanov street

Folder `foreign-ministry/`, name `ForeignMinistry`. Two long wings of pale stone stand with their short ends to the street. Each end carries a tall blue metal roof with round-headed stone roof windows. Between the wings lies a court with trees behind iron rails and a gate house; at its back four giant columns carry the middle of the house with a carved gable. Five rows of windows, the fourth with round heads, under a heavy cornice.

- Place: OpenStreetMap way 222090633, turn -74.41: x runs along the street to the right (to the south), y to the back (to the east). The street is on the west. It takes the place of that box.
- Zero is the pavement of the street. The height in `at` (-6.9) is **estimated** from the land and the finished buildings. The land falls about 3 m to the east; the walls go down to -3.2 m.
- `Glazing` is every window. No `Lamp`.
- `ground.json` holds the pavement, the court, two lawns and 13 trees. The trees matter: from the street the court is half hidden by them.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/ForeignMinistry.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ForeignMinistry.glb hit=<dir>/ForeignMinistryHit.glb
      blender -b --factory-startup -P view.py -- <dir>/ForeignMinistry.glb <pictures> photo above court middle drive back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo` stands where the car with the camera stood in 2019, `above` where the photographer of 2012 stood on a high roof.

## Sizes and where they come from

- Outline from the map, made straight: the map draws the two long wings 2 and 4 degrees out of line, the photos show them straight.
- Rows and windows were measured by solving the street photo and a photo from above together (163 points, middle error 1.5 pixels). Good to about 20 cm on the north wing and the end of the south wing.
- The middle was read from a third photo with a middle error of 6 pixels: good to about 1 m. The map puts it 1.5 m further to the south; the photo was taken.

## What is seen and what is guessed

- Seen: the north side, both street ends, the south wing to the court, the roofs, the middle above the first floor.
- The south side is built as the mirror of the north side; only its round gable and roof windows are seen, from behind.
- The doors behind the columns are hidden by trees in every photo: guessed. So are the back court and the half round house in it, which is known from the map only.
- The rails and the gate house are seen in 2019. Their places are good to about 2 m. The rails before the north side are left out.
- No name on the house can be read in the photos, so there is none.

## What is still wrong

- The carving in the gable and over the windows is made of simple round and flat pieces.
- The flat pillars of the lower floors are smoother than the real ones.
