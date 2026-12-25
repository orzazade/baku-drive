# Baku shop bays

Load [Shops.glb](Shops.glb) by the part names in [shops.json](shops.json). Filter by street before using the relative weights. Each shop replaces one whole ground bay. Its origin sits on the pavement at the centre of the wall. X runs right, Y up and Z towards the street. The opening closes 0.40 m behind that plane. Keep the original shell 0.41 m back. The depth field `deep` measures only the projection into the street.

Scale the 3 × 3.6 m face by 0.88–1.12 horizontally and 0.8–1.35 vertically. Leave depth unchanged. The one opaque material uses vertex colours in linear light and shared base colour, normal and packed occlusion, roughness and metal maps.

Run `zsh -f make.zsh` here with Blender 5.3.1 and the system Python with Pillow. To check a saved export alone use `zsh -f run.zsh check.py`. The check compares winding to normals, checks front and back planes and samples the whole wall for holes. Small fittings still need visual review.

All shops · Measurements · 4 and 15 m · Street at 5 m · [Sources](SOURCES.md)

Each row of the street plate moves the camera 15 m along one continuous run. Eye height is 1.4 m. The figure in the individual views stands 1.75 m tall.

The 60 m inspection street uses all 20 entries once, in JSON order. Seven awnings extend 0.94–1.36 m. Six shops have projecting signs. The fruit, grocery, flower, book, carpet and tyre shops put goods on the pavement. The largest pavement display reaches 0.777 m from the wall. Check clearance after scaling the height, especially under awnings.

After rebuilding both kits, run `/usr/bin/python3 -B overview.py` to refresh all 37 parts.
