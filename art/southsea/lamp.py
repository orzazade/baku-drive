"""The lamp of the flag square and the shore: a black post, two silver arms that cross into a loop, two flat heads. 11 m."""
from base import *

def SquareLamp(own):
    BLACK, SILVER = steel('2b2d2f'), steel('b9bdbf')
    m.tube(BLACK, (0, 0, -.6), (0, 0, .5), .22, 10); m.tube(BLACK, (0, 0, .5), (0, 0, 8.3), .13, 10)
    for s in (-1, 1):
        p = [(0, 8.3), (-.05, 8.7), (-.55, 9.25), (-.72, 9.8), (-.55, 10.3), (.1, 10.75), (1.1, 10.98), (2.2, 11.05)]
        for (a, b), (c, d) in zip(p, p[1:]): m.tube(SILVER, (s*a, s*.06, b), (s*c, s*.06, d), .055, 6)
        box(BLACK, s*2.6, s*.06, 10.92, 1.05, .34, .16); m.face(paint('f6f1df'), *[(s*2.6 + x, s*.06 + y, 10.91) for x, y in ((-.42, .12), (.42, .12), (.42, -.12), (-.42, -.12))])
