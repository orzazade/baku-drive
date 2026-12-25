"""Sizes of the church, in metres. How they were found is in README.md under "Shape". Axes of the church: x to the right of the front (south), y from the front edge of the
large roof to the back (east), z up from the paving. The zero of the model is the middle of the outline on the map: x of the model = x here + MID."""
MID = 40.1
# the large roof: half width at the eaves, eaves, ridge, length; joints between its five panels; glass in the front gable
HALF, EAVE, RIDGE, LONG = 5.85, 7.0, 16.8, 23.6
JOINTS = 6.16, 11.68, 17.11
GLASS_Y, GLASS_TOP, GLASS_FOOT, GLASS_HALF = .62, 15.41, 6.74, 5.26
BARS, ROWS = [.05 + .98*(k + .5) for k in range(-5, 5)], (8.24, 9.82, 11.42, 13.04, 14.64)
REAR = 23.0                                         # the rear gable wall
# side under the eaves: beam, columns (middles, along y)
BEAM = 5.97, 6.69
COLUMNS = .25, 2.70, 5.00, 8.72, 12.45, 16.25, 19.35, 22.38
SIDE, RECESS = 5.60, 4.70
# block with the statue
BLOCK = -2.5, 5.15, -8.6, -.30, 6.94                # x, x, y, y, top
STATUE = 1.2, -8.0 + .75, 5.24                      # x, y of the middle, height with its foot
PEEPS = (-7.7, 4.62), (-6.0, 5.05), (-4.75, 3.8)    # small square windows in the right side: y, z
# bell tower
TOWER = -9.45, -5.65, -9.75, -2.20                  # x, x, y, y
UNDER, TOP = 6.10, 33.2
SLOTS, PITCH, FIRST = 30, .85, 7.01                 # rows of slots, from below
FLOORS = [31.4 - 2.6*i for i in range(10)]          # floors of the balconies in the rear side: upper edges of the openings
PILLARS = (-6.42, -9.2, .95, 1.0), (-6.1, -6.05, .9, .9), (-6.1, -2.70, .9, .9)      # x, y, size along x, along y
CROSS = -7.55, -5.7, 36.92
# the wall and the roof over the walk on the left of the court
WALK = -9.45, -36.4, -5.40, 5.62, 5.97              # face of the wall (x), west end (y), free edge of the roof (x), under side, top
# low houses round the court on the map (way 286020253), as boxes: x, x, y, y, top
LOW = dict(aisle=(-15.5, -5.5, -1.4, 26.6, 6.35), rear=(-15.5, 5.3, 23.0, 36.4, 6.70), spine=(-84.9, -15.5, 26.6, 36.4, 6.10), middle=(-55.3, -43.9, 3.5, 26.6, 6.10), north=(-84.9, -75.5, 2.6, 26.6, 6.10))
DRUM = -.1, 28.1, 1.32, 1.18, 8.35                  # x, y, radius below, above, top


def slope(z): return HALF*(RIDGE - z)/(RIDGE - EAVE)      # half width of the roof at a height
