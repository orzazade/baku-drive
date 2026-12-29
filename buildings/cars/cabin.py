"""Passenger compartment, in the same local coordinates as the body."""
import numpy as np
from shapes import basis_from
from wheels import PERFORMANCE

PLAIN_SEATS = ('CrownSaloon', 'BroadSaloon', 'FirstSaloon', 'RearMini', 'FarmLorry', 'NarrowSaloon', 'CanvasFour', 'ForwardVan')          # years without head restraints


def interior(c):
    b, g = c.bag, c.k['glass']
    layout = g.get('cabin', {})
    rows = layout.get('rows', (-.10, .85))
    sport, bus = c.name in PERFORMANCE, c.name == 'CityBus'
    vintage = c.paint == 'faded'
    dash, back = layout.get('dash', -.75), layout.get('back', 1.35)
    x, y = layout.get('wheel', (.36, -.52))
    w = c.k.get('house', {}).get('belt', 1.25) - .055
    z = g['z'][0] - .09
    bottom = max(c.k.get('floor', .19) + .06, z - .65)
    # Between the rear wheels the tub is narrower, and the door cards end before them.
    tub, cards = layout.get('tub', w), layout.get('cards', back)
    # Floor, firewall, rear bulkhead and luggage shelf cover the inner wheel wells.
    b.box('under', (0, (dash + back) / 2, bottom), (2*tub, back - dash + .48, .07))
    b.box('trim', (0, dash - .1, (bottom + z) / 2), (2*w, .12, z - bottom))
    b.box('bolster', (0, back, (bottom + z) / 2), (2*tub, .07, z - bottom))
    if 'house' in c.k:
        end = c.k['house']['base']
        if end > back:
            # The body draws in towards the tail and may lie lower there: the shelf ends inside it, on both sides and behind.
            u, v = np.meshgrid(np.linspace(.01, .99, 200), np.linspace(.02, .98, 80))
            P = np.vstack([k.at(u.ravel() * k.S, v.ravel()) for k in (c.low, getattr(c, 'cab', None)) if hasattr(k, 'S')])
            P = P[(np.abs(P[:, 2] - z - .040) < .027) & (P[:, 1] > back)]; middle = np.abs(P[:, 0]) < .3        # the skin just above it
            last, half = end + .04, tub
            if middle.any(): last = min(last, P[middle, 1].max() - .03)
            for t in np.linspace(last - .08, last + .04, 9):                      # the narrowest place counts: the corners are round
                side = np.abs(P[np.abs(P[:, 1] - t) < .02, 0])
                if len(side): half = min(half, side.max() - .035)
            if half > .2 and last > back: b.box('bolster', (0, (last + back - .04) / 2, z - .015), (2*half, last - back + .04, .055))
    fabric = 'cloth' if bus else 'saddle' if vintage or c.name in ('GrandTourer', 'Roadster', 'ExecutiveSaloon', 'BigOffroader') else 'leather'
    for s in (-1, 1):
        # Door cards, armrests, pull and bright latch.
        length = cards - dash
        b.box('bolster', (s*w, (dash + cards) / 2, (bottom + z) / 2), (.074, length, z - bottom + .08), .025)
        for row in rows[:2]:
            b.box(fabric, (s*(w - .04), row - .12, z - .13), (.02, .55, .19), .009)
            b.box('trim', (s*(w - .066), row - .09, z - .21), (.085, .40, .054), .02)
            b.box('satin', (s*(w - .06), row - .24, z - .088), (.022, .115, .023), .009)

    def seat(cx, cy, head, driver):
        # Reclined seat back with darker side rolls and a separate squab.
        a = .27 if sport else .14
        M = np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]])
        width = .43 if driver else .40
        base = max(bottom + .09, z - .37)
        b.box('bolster', (cx, cy - .14, base), (width, .46, .125), .056)
        b.box(fabric, (cx, cy - .155, base + .05), (width - .1, .385, .04), .018)
        b.put((cx, cy, base), M)
        h = max(.34, head - base - .215)
        b.box('bolster', (0, .036, h / 2), (width, .115, h), .05)
        b.box(fabric, (0, -.014, h * .53), (width - .10, .054, h * .85), .025)
        if driver and c.name not in PLAIN_SEATS:
            for sign in (-1, 1):
                b.blob('bolster', (sign*(width/2 - .042), -.052, h*.51), (.045, .085, h*.47), (3, 3), (10, 8))
                b.tube('steel', [(sign*.062, .026, h - .01), (sign*.062, .026, h + .065)], .007, 6)
            for level in (.33, .53, .73):
                b.tube('bolster', [(-.15, -.041, h*level), (.15, -.041, h*level)], .002, 5)
        if c.name not in PLAIN_SEATS:
            b.box(fabric, (0, .026, h + .12), (.23, .125, .175), .05, 2 if sport else 1)
        b.put()

    if bus:
        rows=(-4.9,-3.63,-2.87,-2.11,-1.35,-.59,.28,1.04,1.80,2.56,3.32,4.08,4.84,5.48)
    for i, row in enumerate(rows):
        head = min(float(c.roof(row)) - .134, z + .35)
        if bus:
            seat(.62, row, 1.65, True) if not i else seat(.87, row, 1.65, False)
            if i and all(abs(row-door)>.71 for door in (-.52,4.6)):
                seat(-.87, row, 1.65, False)
        else:
            for sign in (-1, 1):
                drop = (.052 + .027 * (sign > 0)) if i and c.name in ('Van','FamilyVan','Pickup','BigOffroader') else 0
                seat(sign * abs(x), row, head-drop, i == 0)
    if bus:
        for sx in (-.56, .56):
            b.tube('yellow', [(sx, -4.7, 2.16), (sx, 5., 2.16)], .018, 8)
            for sy in (-4.64,-3.3,-1.45,.33,1.68,3.26,4.8):
                b.tube('yellow', [(sx, sy, bottom), (sx, sy, 2.16)], .018, 8)
    # Padded dash, binnacle, instruments, centre stack and shifter.
    b.box('trim', (0, dash - .045, z - .11), (2*w, .38, .26), .065, 2)
    b.box('wood' if vintage else 'satin', (0, dash + .146, z - .099), (1.85*w, .012, .017))
    b.blob('bolster', (x, dash + .06, z), (.21, .155, .093), (3, 3), (16, 10))
    M = basis_from((0, 1, .18))
    for xx in (x - .069, x + .069):
        b.put((xx, dash + .198, z), M)
        b.turned('satin', [(.06, -.03), (.06, .002), (.054, .003)], 18)
        b.turned('piano', [(.055, .001), (0, .001)], 18)
        b.tube('drl', [(0, 0, .003), (.032, .026, .003)], .0025, 5)
        b.put()
    b.box('piano', (0, dash + .149, z - .057), (.236, .05, .157), .018)
    b.box('steel' if vintage else 'lcd', (0, dash + .177, z - .05), (.193, .009, .094))
    for sx in (-1, 1):
        b.box('gap', (sx * (w - .11), dash + .147, z - .065), (.112, .018, .053))
    if not bus:
        b.box('bolster', (0, dash + .43, bottom + .106), (.17, .73, .22), .04)
        b.tube('steel', [(0, dash + .38, bottom + .18), (0, dash + .42, bottom + .34)], .013)
        b.blob('trim', (0, dash + .42, bottom + .35), (.035, .036, .04), n=(10, 8))
    # The column points aft and up. The rim, spokes and hub lie in its local XY plane.
    centre = np.array([x, y, z + .005])
    b.tube('trim', [(x, dash, z - .12), centre], .037, 12)
    b.put(centre, basis_from((0, 1, .48)))
    radius = .161 if sport else .182
    t = np.arange(40)*np.pi/20
    b.tube('trim', np.stack([radius*np.cos(t), radius*np.sin(t), 0*t], -1), .016, 10, closed=True)
    for dx, dy in ((-1, .02), (1, .02), (0, -1)):
        b.tube('steel' if vintage else 'trim', [(0, 0, -.024), (radius*dx, radius*dy, 0)], .019, 8)
    b.turned('bolster', [(.062, -.046), (.068, .006), (.061, .019), (0, .023)], 18)
    b.put()
    if c.name != 'Roadster':
        point = c.cab.at(0, .55)[0]
        b.tube('trim', [point + [0, .02, 0], point + [0, .115, -.042]], .009)
        b.box('trim', point + [0, .12, -.046], (.235, .03, .078), .014)
        b.box('mirror', point + [0, .136, -.046], (.21, .004, .060))
