# Roof fittings

[Roofs.glb](Roofs.glb) has one mesh per [placement entry](roofs.json). The origin is the centre of the foot on the roof deck. Size is the full bounding box in metres, ordered X width, Y height, Z depth. A pipe or receiver can extend farther on one side. The five numbers in each weight map give relative frequencies by building type. Zero excludes a part. These are design choices based on the street sheets.

Choose the roof covering separately from the fittings. Stretch a tin roof across a 10 × 8 m footprint, from 0.6 to 1.6 on X and Z independently. The 2 m ridge runs along X. Repeat the parapet every 3 m on a flat deck. Keep the tank and pigeon loft legs on the deck. Turn the dishes towards the open sky.

Run `zsh -f make.zsh` here with Blender 5.3.1 and the system Python with Pillow. For the checks alone run `zsh -f ../shops/run.zsh check.py`. The checker reloads the GLB, measures the feet and outer planes and checks triangle winding against the normals. It also checks the roof slopes independently. The normal test cannot identify every reversed internal fitting.

Hill views · Measurements · Views at 4 and 15 m · [Sources](SOURCES.md)

The camera looks across the deck from 1.4 m high. For the large frame and hipped roofs the distance starts at the near edge. The figure stands 1.75 m high. The overview raises the camera to show the roof surface from uphill.
