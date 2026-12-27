"""Where things go: for places.json, for the hit boxes and lamps in pieces.json, and for the test pictures."""
import numpy as np
from sizes import *

SEAT_W, ROW, WALL, CEIL, POLE = .49, 1.47, 1.243, 3.335, .62
R = lambda a: [round(float(x), 3) + 0. for x in a]


def doors_():
    """Every leaf: at, turn (degrees about z), and how it opens: first `out`, then `slide` (both in the car's own axes)."""
    r = []
    for wall in (1, -1):
        for x in DOORS:
            for name, s in (('DoorLeft', 1), ('DoorRight', -1)): r.append(dict(piece=name, at=[x, wall*SIDE, FLOOR], turn=0 if wall > 0 else 180, out=[0, wall*.062, 0], slide=[wall*s*.70, 0, 0]))
    return r


def wheels_(): return [dict(piece='Bogie', at=[x, 0, 0], turn=0) for x in BOGIES], [dict(piece='Wheels', at=[round(x + a, 3), 0, WHEEL], radius=WHEEL) for x in BOGIES for a in (-AXLE, AXLE)]


def rows(head):
    """(side, first seat's edge, how many) of every row of seats."""
    return [(g, c - ROW, 3 if head and g < 0 and c > 4 else 6) for g in (1, -1) for c in WINDOWS]


def sit(head):
    """Where people sit: the spot on the seat, and which way they look (degrees, 0 = +x). kind lean: against the padded wedge at the end."""
    r = [dict(kind='seat', at=R([x0 + (i + .5)*SEAT_W, g*(WALL - .34), FLOOR + .45]), turn=-90 if g > 0 else 90) for g, x0, n in rows(head) for i in range(n)]
    r += [dict(kind='lean', at=R([e*(8.075 + i*.475), g*(WALL - .16), FLOOR + .80]), turn=-90 if g > 0 else 90) for e in ((-1,) if head else (-1, 1)) for g in (1, -1) for i in range(2)]
    if head: r.append(dict(kind='driver', at=R([9.06, .43, FLOOR + .475]), turn=0)); r.append(dict(kind='wheelchair', at=R([5.45, -.55, FLOOR]), turn=180))
    return r


def stand(head):
    """Where people stand, with the pole or bar their hand finds."""
    r = []
    for c in DOORS:
        for g in (1, -1): r += [dict(at=R([c + e*.52, g*.40, FLOOR]), turn=0 if e < 0 else 180, hand=R([c + e*.775, g*POLE, FLOOR + 1.3])) for e in (1, -1) if not (head and g < 0 and c > 6)]
    for c in WINDOWS:
        for g in (1, -1): r += [dict(at=R([c + x, g*.28, FLOOR]), turn=90*g, hand=R([c + x, g*POLE, 2.99])) for x in (-.7, .7) if not (head and g < 0 and c > 4)]
    return r


def places():
    b, w = wheels_(); r = {}
    for k in ('HeadCar', 'MiddleCar'):
        h = k == 'HeadCar'; r[k] = dict(floor=FLOOR, couplings=[dict(at=[-CUT, 0, .70], to='next car, its own coupling at the same spot'), dict(at=[10.43, 0, .66], to='front, automatic coupler') if h else dict(at=[CUT, 0, .70], to='next car')], doors=doors_(), bogies=b, wheels=w, sit=sit(h), stand=stand(h), eyes=[dict(what='driver', at=[9.18, .43, FLOOR + 1.22], turn=0)] if h else [])
    return dict(about='Metres in the axes of the car: x along the train (the cab looks to +x), y to the left, z up from the top of the rail. turn: degrees about z. Doors: at = shut; to open move by `out`, then by `slide`. A train: HeadCar at 0, MiddleCar every 20.04 m behind it, the last car a HeadCar turned by 180.', track=1.52, pitch=2*CUT, platform=1.10, cars=r)


def hits(head):
    """Boxes: what a person bumps into or stands on. All doorways stay open: the leaves are boxes of their own."""
    B = []; box = lambda what, x0, x1, y0, y1, z0, z1: B.append(dict(what=what, middle=R([(x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2]), size=R([x1 - x0, y1 - y0, z1 - z0]))); x0, x1 = -HALF, 10.4 if head else HALF
    box('floor', -CUT, x1 if head else CUT, -1.30, 1.30, .92, FLOOR); box('roof', x0, x1, -1.30, 1.30, CEIL, 3.75); edges = [x0] + [q for c in DOORS for q in (c - .69, c + .69)] + [x1]
    for g in (1, -1):
        for a, b in zip(edges[::2], edges[1::2]): box('wall', a, b, *sorted((g*1.20, g*1.343)), FLOOR, CEIL)
        for c in DOORS:
            box('lintel', c - .69, c + .69, *sorted((g*1.12, g*1.343)), 3.10, CEIL)
            for e in (1, -1): a, b = sorted((c + e*.69, c + e*.845)); box('post', a, b, *sorted((g*.965, g*1.20)), FLOOR, 3.10)
        for e in ((-1,) if head else (-1, 1)):
            a, b = sorted((e*8.80, e*HALF)); box('end wall', a, b, *sorted((g*.72, g*1.20)), FLOOR, CEIL); a, b = sorted((e*7.84, e*8.79)); box('leaning seat', a, b, *sorted((g*1.04, g*1.20)), FLOOR + .6, FLOOR + .95); a, b = sorted((e*HALF, e*CUT)); box('bellows', a, b, *sorted((g*.72, g*1.17)), FLOOR, 3.45)
    for g, x, n in rows(head): box('seats', x, x + n*SEAT_W, *sorted((g*.665, g*1.20)), FLOOR + .20, FLOOR + .44); box('backs', x, x + n*SEAT_W, *sorted((g*1.09, g*1.20)), FLOOR + .44, FLOOR + .93)
    for e in ((-1,) if head else (-1, 1)): a, b = sorted((e*8.80, e*CUT)); box('over the way through', a, b, -.72, .72, 3.135, 3.45)
    if head: box('cab wall', 8.24, 8.40, -1.20, 1.20, FLOOR, CEIL); box('desk', 9.52, 10.26, -.16, 1.02, FLOOR, 2.2); box('nose', 10.15, 10.55, -1.2, 1.2, .9, 3.4); box('coupler', 9.9, 10.48, -.27, .27, .55, .95)
    return B


def lamps(head):
    """Every lamp of the ceiling as a light. warm in kelvin."""
    x0, x1 = -8.805, 8.245 if head else 8.805; L = []
    for x in np.arange(x0, x1, .93):
        a, b = max(x + .008, x0 + .07), min(x + .922, x1 - .07)
        if b - a > .1: L.append(dict(at=R([(a + b)/2, 0, CEIL - .01]), size=R([b - a, .21]), warm=5000, lumen=round(1150*(b - a)/.914)))
    for c in DOORS: L += [dict(at=R([c, g*.17, CEIL - .01]), size=[.464, .12], warm=5000, lumen=260) for g in (1, -1)]
    if head: L += [dict(at=[x, -.56, 3.26], size=[.56, .12], warm=5000, lumen=260) for x in (8.8, 9.6)]
    return L


def about(name):
    if name in ('HeadCar', 'MiddleCar'): return dict(hit=hits(name == 'HeadCar'), lights=lamps(name == 'HeadCar'))
    if name.startswith('Door'): s = -1 if name == 'DoorRight' else 1; return dict(hit=[dict(what='leaf', middle=[s*.415, -.03, 1.0], size=[.83, .06, 2.09])], pivot='where the two leaves meet, in the outer skin of the car, at the height of the floor')
    if name == 'Bogie': return dict(hit=[], pivot='its middle, on top of the rail')
    return dict(hit=[], pivot='the middle of the axle, 0.43 m over the rail; turns about y')
