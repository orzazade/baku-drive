"""Sizes of 28 Mall in metres, zero at the paving. x to the right (towards the station square), y to the back (Fuzuli street), z up.
Read off photographs whose cameras were solved together with the outline in OpenStreetMap."""
from flat import UP, Side, quad, poly, wall, rim, block, box

P = 7.93                                   # from pilaster to pilaster on the square
# heights
GLASS1 = 11.78                             # head of the high openings
BAND, STRING = 14.20, 14.64                # stone course over the pilasters
CAP = 14.47                                # pilasters under the open terrace end here
ATTIC, ROOF = 19.72, 19.05                 # top of the slate storey, the flat roof behind it
FASCIA0, FASCIA1 = 20.75, 22.10            # roof over the terrace
CORNICE0, CORNICE1 = 22.32, 22.62
LANTERN, EAVE, DOME0, DOME1, MAST = 23.35, 26.68, 26.95, 29.50, 34.85
VAULT0, VAULT1 = 20.95, 24.30              # eaves and crown of the great curved roof
BOX = 30.30                                # cinema hall on the roof
LOW = -3.2
# plan
TOWERS = {'SE': (42.75, 56.65, -49.60, -35.70), 'NE': (41.90, 55.95, 35.60, 49.55), 'NW': (-39.75, -24.25, 35.0, 49.55), 'SW': (-38.85, -23.95, -49.40, -35.5)}
EAST, SOUTH, NORTH = 54.75, -47.95, 47.20  # planes of the walls between the towers
WEST = [(-55.75, -47.60), (-56.80, -45.40), (-36.85, 22.90), (-37.0, 35.2)]
SILL = [(-15.0, 45.8), (-11.3, 46.0), (-9.6, 47.9), (-4.4, 50.1), (.9, 50.3), (5.8, 49.2), (11.7, 46.3), (15.0, 45.8)]   # glass at the back of the terrace: y, x
