"""The two houses of the museum as numbers; metres, x to the right of the front, y to the back, z up. How they were found: README.md."""
import numpy as np
PLACE = {'ArtMuseum1': ((-912.2, -762.0, -4.2), -154.1), 'ArtMuseum2': ((-964.0, -738.9, 2.1), -153.9)}
FOOT = -4.                                      # all walls go down to here
# --- the palace (Niyazi street 11). Zero: the pavement before the middle of the front
X, YF, YB = 15.58, -23.39, 23.65; SHIFT = -.32                # half its width; front and back wall; the middle of the front stands so far from zero
PLINTH, SILL, GTOP, BAND, LEDGE = 1.63, 2.57, 4.76, 5.40, 6.41
PED, SILL2, TOP2, ARCHI, FRIEZE, CORN, PARA = 7.34, 7.11, 9.48, 10.76, 11.02, 12.17, 13.13
W1, W2, W3, WP = 3.68, 6.85, 10.01, 13.21       # windows from the middle of the front; WP: middle of a corner pavilion
PI, RI, PD, ENT = 10.95, 2.42, .26, .78         # inner edge of a pavilion, half the middle part, how far their walls and their entablature stand out
PORCH = 3.66
PAV = 13.4                                      # the corner pavilions reach from the front corner to this far from the middle of the flank
LOG = (8.55, 4.15, 4.6)                         # loggia on the garden side: middle, half width, how far out
EAST = [2.2, -.9, -3.96, -7., -10.1, -13.1, -16.45, -19.2, -22.]; BALC = (-.9, -10.1); BREAK = -14.85
COURT = (-4.4, 5.9, -7.5, 6.3)
DOME = (2.27, -17.6)                            # half its side, y of its middle
# glass hall between the houses, in the axes of the palace
LINK = (X, 34.77, -7., 8., 12.75)               # x from, to, y from, to, top
# --- the school (number 13). Zero: the threshold of the door
CX, L2, R2, F2Y = -1.9, -22.8, 19.55, -27.65
S1, T1, B1, S2, T2, B2, S3, T3, C3, P3 = 2.04, 4.16, 5.05, 6.27, 8.70, 10.59, 12.46, 14.28, 16.36, 17.69
MH, RH, MOUT, ROUT = 8.3, 3.7, 1.6, 2.1; MB, MS, MT, MC, MP, GABLE = 12.22, 14.21, 16.44, 19.07, 20.47, 21.46
WM, WW = 5.35, (10.5, 14.3, 17.05, 19.7); BREAK2, OUT2 = 12.3, .3
OUT3, BACK3 = 1.43, 9.                          # how far the middle part stands before the wings; how deep it is where it looks over them
STEP3 = 8.3                                     # the ends of the front wings are this deep; behind them the flanks lie .3 back
f_, r_ = F2Y, F2Y + .31
PLAN2 = [(L2, f_), (CX - BREAK2, f_), (CX - BREAK2, r_), (CX - MH, r_), (CX - MH, f_ - OUT3), (CX - RH, f_ - OUT3), (CX - RH, f_ - OUT3 - .51), (CX + RH, f_ - OUT3 - .51), (CX + RH, f_ - OUT3), (CX + MH, f_ - OUT3), (CX + MH, r_), (CX + BREAK2, r_),
         (CX + BREAK2, f_), (R2, f_), (R2, f_ + STEP3), (R2 - .3, f_ + STEP3), (R2 - .3, -5.5), (-8.45, -5.5), (-8.45, 14.6), (22.78, 14.6), (22.78, 30.05), (L2 + .3, 30.05), (L2 + .3, f_ + STEP3), (L2, f_ + STEP3)]          # the school from above, the way round
# --- colours, linear light; measured in the photographs, see README.md
STONE1, STONE2, WOOD, IRON = (.68, .57, .41), (.64, .53, .375), (.075, .040, .026), (.035, .030, .028)
GREY = {'ArtMuseum1': {'HeroStone': .92, 'HeroZinc': .85}, 'ArtMuseum2': {'HeroStone': .92, 'HeroZinc': .85}}
