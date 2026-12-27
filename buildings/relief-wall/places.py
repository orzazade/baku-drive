"""Where the nine pieces of the wall stand. The line is way 382241097 of OpenStreetMap (barrier=wall); it bends once. x of a piece runs up the street (north), y away from it (west).
at: middle of a piece, front of the low wall; z from the slope of the land, a straight line through the heights under the wall."""
from math import hypot, degrees, atan2
A, B, C = (-166.1, 1799.3), (-220.45, 1987.4), (-250.5, 2079.9)          # metres east and north of the zero of the game's map: start in the south, bend, end
ONE, GRADE, LOW = 8.4, .043, 15.6                                                  # length of a panel, slope of the street, height at the start
P, way = {}, 0.
for a, b, start, pieces in ((A, B, 2.6, (4, 4, 4, 4, 4, 3)), (B, C, .0, (4, 4, 3))):
    L = hypot(b[0] - a[0], b[1] - a[1]); u = (b[0] - a[0])/L, (b[1] - a[1])/L; s = start
    for n in pieces:
        first, last = s == 2.6 and a is A, n == 3; k = f'ReliefWall{len(P) + 1}'; m = s + n*ONE/2
        P[k] = dict(at=(round(a[0] + u[0]*m, 1), round(a[1] + u[1]*m, 1), round(LOW + GRADE*(way + m), 1)), turn=round(-degrees(atan2(u[1], u[0])), 1), panels=n, first=sum(q['panels'] for q in P.values()), before=2.6 if first else 0., after=round(L - s - n*ONE, 2) if last else 0.); s += n*ONE
    way += L
