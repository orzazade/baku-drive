"""The sizes of the Taghiyev palace in metres. x to the right of the front (the front looks to Taghiyev Street, compass 230, so right is south-east), y to the back, z up. Where they come from: README.md."""
AT, TURN = (-202.98, -59.96), 50.                              # place in the game's map and turn, from OpenStreetMap
# corners: front from left to right, cut corner, Zarifa Aliyeva Street, cut corner, Mammadaliyev Street, cut corner, Abdulkarim Alizade Street, cut corner
P = [(-40.7, -17.85), (39.05, -18.02), (42.37, -14.54), (43.61, 15.10), (39.88, 18.75), (-40.1, 23.25), (-43.55, 20.0), (-44.0, -14.4)]
YARD = (-27.5, -12.0, -.5, 8.1)                    # x, x, y, y
FOOT, SHUT, RUST = .6, 3.5, 4.65                   # base, head of the shop openings, end of the rough stone
BELT, SILL, HEAD = 5.75, 6.45, 9.10                # floor of the balconies; windows of the upper floor
FRIEZE, CORNICE, RAIL = 11.6, 12.85, 13.8
ATTIC = 15.5                                       # carved blocks over the cut corners
OUT = .35                                          # towers and halls stand before the front
TOWERS = (9.9, 26.7, 49.45, 66.25)                 # left edges along the front, 3.6 m wide
WIDE = 3.6
HALLS = ((13.5, 26.7), (53.05, 66.25))             # between them: four arches each
HALLTOP, TOWERTOP, DOME, SPIKE = 16.6, 17.8, 22.0, 27.0
