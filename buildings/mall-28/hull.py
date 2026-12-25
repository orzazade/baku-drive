"""What cars bump into: the block, the four towers, the vault and the hall on the roof."""
import mason
import shape as S
import roof


def build():
    p = mason.hull_prism; L = S.LOW
    p([(-37.05, 35.6), (-36.85, 22.9), (42.4, 22.9), (42.4, 35.6)], L, S.ATTIC); p([(-24.6, 35.0), (42.3, 35.0), (42.3, 47.6), (-24.6, 47.6)], L, S.ATTIC)
    p([(-36.85, 23.2), (-56.8, -45.4), (42.8, -45.4), (42.8, 23.2)], L, S.ATTIC); p([(-56.8, -45.0), (-55.75, -47.9), (43., -47.9), (43., -45.0)], L, S.ATTIC)
    p([(42.6, -36.), (55.15, -36.), (55.15, 36.), (42.6, 36.)], L, 14.3); p([(42.6, -36.), (55.15, -36.), (55.15, -14.7), (42.6, -14.7)], 13., S.ATTIC); p([(42.6, 14.6), (55.15, 14.6), (55.15, 36.), (42.6, 36.)], 13., S.ATTIC)
    p([(44., -18.9), (56.4, -18.9), (56.4, 18.8), (44., 18.8)], S.FASCIA0, S.FASCIA1)
    for x0, x1, y0, y1 in S.TOWERS.values(): p([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], L, S.CORNICE1); p([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1), (x1 - 1, y1 - 1), (x0 + 1, y1 - 1)], S.CORNICE1 - .5, S.EAVE); mx, my = (x0 + x1)/2, (y0 + y1)/2; p([(mx - 2.6, my - 2.6), (mx + 2.6, my - 2.6), (mx + 2.6, my + 2.6), (mx - 2.6, my + 2.6)], S.EAVE - .5, S.DOME1 - .6)
    for n, sides in (('SE', 'SE'), ('NE', 'NE'), ('NW', 'N'), ('SW', 'S')):               # the glass canopies over the doors, high enough for a car
        x0, x1, y0, y1 = S.TOWERS[n]; mx, my = (x0 + x1)/2, (y0 + y1)/2
        for q in sides: p({'S': [(mx - 4.9, y0 - 2.7), (mx + 4.9, y0 - 2.7), (mx + 4.9, y0 + .3), (mx - 4.9, y0 + .3)], 'N': [(mx - 4.9, y1 - .3), (mx + 4.9, y1 - .3), (mx + 4.9, y1 + 2.7), (mx - 4.9, y1 + 2.7)], 'E': [(x1 - .3, my - 4.9), (x1 + 2.7, my - 4.9), (x1 + 2.7, my + 4.9), (x1 - .3, my + 4.9)]}[q], 2.85, 3.45)
    Y = (-31., -22., -12., 0., 12., 22., 31.)
    for a, b in zip(Y[:-1], Y[1:]): p([(-20.5, a), (44.3, a), (44.3, b), (-20.5, b)], S.ROOF, [float(roof.curve(y)) for y in (a, a, b, b)])
    p([(-20., 34.6), (-36.3, 34.6), (-37.6, 21.5), (-53.8, -35.2), (-20., -35.2)], S.ROOF, S.BOX); p([(-23., -43.), (-20., -43.), (-20., -35.), (-23., -35.)], S.ROOF, S.BOX)
