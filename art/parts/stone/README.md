# Cut limestone for Baku

All 52 parts and their nominal sizes · Carvings · Wall surfaces · [Sources](SOURCES.md)

[Stone.glb](Stone.glb) has 24,220 triangles. Each part is a separate mesh and node, in metres with Y up and +Z facing the street. All share one opaque material, `TintStone`, and three embedded 2048 × 2048 maps. [parts.json](parts.json) gives the names, reader words, nominal sizes and projections.

## Placement

- For trims and sills, use the middle of the window opening at its lower edge. Both sills hang below this point. Their 1.3 m nominal opening has a 1.746 m shelf with horns. TrimStalin has a 0.68 m apron. TrimKey fits a 1.3 × 2.1 m opening with the semicircle starting 1.45 m above the sill. Other trims fit 1.3 × 1.6 m rectangles.
- A straight run covers one metre. Each matching Corner replaces the last 0.5 m on one wall and the first 0.5 m on the next. Put its origin on the building corner. The incoming edge is at X = −0.5 and the outgoing edge at Z = −0.5, facing +X. The 0.5 m `deep` records that return. Keep the corner at nominal width and fit the intervening wall length with the straight pieces.
- Pilaster, Fluted, Column and Quoin stack vertically at one-metre intervals. Mirror Quoin for the right edge. PostFoot and the three capitals are single fittings. Use their names to distinguish them from shafts. Put the capital just below the head of the post.
- The reader has no separate words for the extra ornaments. This catalog groups Rosette and Urn with `medallion`, and Garland, ButaPanel, Shebeke, Cartouche and Gable with `relief`. Select Urn and Gable by name for roof positions only. A random choice across the whole group can put either on a wall. Pick BracketDeep by name for coffered eaves since Bracket has the same height.
- [walls.json](walls.json) gives the side length in metres for each square repeat. The wall normals use DirectX green down. The normal inside the GLB follows glTF. Read color in sRGB and normal and ARM as data. ARM stores occlusion, roughness and metal in that order.

## Rebuild and inspect

Run `zsh -f make.zsh` in this folder. It uses Blender 5.3 and its bundled Python with NumPy, plus the Mac system Python with Pillow. The committed reference crops let the comparison plates rebuild without the original photo cache. For a check alone, run `/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 -B check.py`.

The check reloads the saved mesh and pictures, measures the openings and projections, checks triangle winding against normals, tries 32 combinations of trim width and height, and compares the cut edges, including UVs and normals across rotated corners. It checks wall repeats on both axes and the normal direction at mortar joints.

The 8 m and 25 m views show a 14 m, three-storey trial front from a 1.4 m eye height. The left side uses oil-boom carving and the right side uses Stalin-era detailing. The side view shows the mitres and soffits. The comparison plates pair 4 m and 15 m views with a 1.75 m figure and local photographs. All renders use Blender Cycles.
