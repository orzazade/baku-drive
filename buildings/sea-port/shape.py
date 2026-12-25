"""All measures of the sea terminal in metres: x right seen from the avenue, y to the sea, z up; zero is the car park in front. How they were found: README.md."""
import numpy as np

X, Y, TOP = 42.35, 21.23, 17.2          # upper outer edge of the roof
WX, WF, WB = 40.38, -19.78, 10.4          # walls: side, front, sea side
SOFFIT, FLOOR, ROOF = 13., 2.2, 14.5          # underside of the roof edge, terrace round the house, the flat roof behind its edge
COURT, HALL = 26.6, -2.7          # side walls of the open court, glass wall of the hall behind it
PILLARS = np.array([-19.5, -11.7, -3.9, 3.9, 11.7, 19.5]); PW, PF, PB = 1.0, -19.53, -15.69          # the six pillars: middle, width, front and back
COLS = 36.1 - 7.92*np.arange(10); COL_Y, COL_R = 16.73, .56          # round columns on the sea side
BAND = -15.5          # back edge of the roof band over the pillars
STEP, TERRACE = -21.7, 19.9          # front edge of the plaza, edge of the terrace on the sea side
INNER, INNER_Y, INNER_TOP, INNER_LOW = 24.7, -8.4, 14.75, 12.15          # the lower roof edge round the court
JOINTS = [2.2, 4.0, 5.65, 7.05, 8.5, 9.95, 11.4, 13.42]
