# Front parts: how every house gets its own real front

Each house in Baku that shows up in a street photo is rebuilt from that photo. A reader looks at the photo, laid flat on the wall with a ruler, and writes down where every
window, door, balcony, sign and band is (`mapdata/fronts/README.md`). The city builder then makes the bare wall with real holes in it and puts these parts into the holes and
onto the wall, at the size the photo shows. So parts are single things (one window, one balcony, one metre of cornice), never a whole bay of wall.

Read `art/BRIEF.md` first. Its rules hold here too, with these changes.

## Shape
| Rule | Value |
|---|---|
| Zero point | wall face, middle of the part, at its lower edge. A window: middle of the lower edge of its hole. Front looks to -Y, the wall face is Y = 0, into the house is +Y |
| Size | made at the nominal size in the lists below. The builder stretches it in width and height by 0.75 to 1.35, never in depth. Keep frames, rails and mouldings so that this looks right |
| Tiling parts (`role` "metre") | exactly 1 m wide (upright ones: 1 m high), ends flush, no end caps, they meet the next copy without a seam or a shift in the pattern |
| In a hole | windows and doors bring their own reveal: the four inner sides of the hole, 0.18 to 0.25 m deep, closed at the back. Nothing sticks out in front of Y = 0 except sills, handles, bars |
| Round and pointed tops | the hole in the wall is always a rectangle. The part fills the corners above the arch itself, flush with the wall, in the `TintWall` material |
| Triangles | window 200-900, door 400-1,500, balcony 600-3,000, a metre of cornice 60-600, capital under 2,500 |

## Colour
The city gives each copy one colour. It goes to every material whose name starts with `Tint`.
- Windows and doors: the wall around them, so `TintWall` on reveal and corners. Frames have fixed colours, one part per colour (`Win2White`, `Win2Brown`, `Win2Dark`).
- Stone trims, balconies, awnings, sign boxes, bands: the part's own colour, `TintStone`, `TintPaint`, `TintMetal`, `TintCloth`, `TintSign`.
Paint `Tint` surfaces near white with dirt and grain in the picture: the colour is multiplied.

## Glass
Dark and smooth, with a room behind it painted into the picture: net curtains, heavy curtains, blinds, a plant, a dark room. Give each window kind an `A` and a `B` look
(`Win2WhiteA`, `Win2WhiteB`), so neighbours differ. Glass gets a little sky colour, roughness near 0.08.

## The list file
`parts.json` in your folder: `[{"part": "Win2WhiteA", "of": "win2", "frame": "white", "top": "flat", "role": "window", "w": 1.3, "h": 1.6, "deep": 0.22, "out": 0.05}]`.
`deep` is how far it goes into the wall, `out` how far in front. `of`, `frame` and `top` are the words of the reader's list, so use exactly the words in your order.

## Check
`check.py` as in the brief, and also: every metre part tiles (compare the two ends), nothing goes past the nominal width or height except balconies, sills, hoods and capitals,
`parts.json` matches the file. Make one picture `views/All.jpg` with every part next to a 1.75 m figure, and one picture of a trial wall 12 m wide that uses many of your parts together.
