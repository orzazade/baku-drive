"""What is built on the square before the museum (round 2): the raised strip of granite along the wall, the low steps to the Nizami garden, pale walls with benches and stone vases beside them.
After the photographs of 2015, 2019 and 2024. World axes: x to the right along the front, y to the back; `d` of mason runs to the front, so d = -y."""
import numpy as np
import mason as m
from mason import box, boxes, turned

GRANITE, PALE, WOOD = np.array([.250, .243, .232]), np.array([.52, .47, .375]), np.array([.17, .085, .040])
X0, X1, Y0, Y1 = -13.6, 5.4, -32.6, -36.4                                         # the steps: from, to, first edge, back edge (the axis of the garden lies at x -4, not before the middle of the house)
END = (-24.3, 19.2); WALL = -34.6
dice = np.random.default_rng(1939)


def slabs(x0, x1, d0, d1, top, long=1.2, tone=GRANITE):
    """Slabs of granite that go down 3 m as one wall."""
    n = max(1, round((x1 - x0)/long)); u = np.linspace(x0, x1, n + 1)
    for a, b in zip(u, u[1:]): box(a + .0015, b - .0015, d0, d1, -3., top + dice.uniform(-.001, .001), mat='HeroStep', tone=tone*dice.uniform(.90, 1.10), bevel=.008)


def vase(x, d, z):
    turned(x, d, [(.17, z), (.17, z + .05), (.08, z + .10), (.07, z + .16), (.17, z + .24), (.29, z + .40), (.33, z + .56), (.31, z + .60), (.37, z + .64), (.37, z + .68), (.27, z + .68), (.24, z + .60), (.01, z + .59)], 20, False, tone=PALE*1.12)


def bench(x, d):
    boxes([(x, d + .02 + i*.115, .44) for i in range(4)], (1.9, .095, .045), mat='HeroWood', tone=WOOD, bevel=.006); boxes([(x + e*.72, d + .19, .06) for e in (-1, 1)], (.09, .42, .70), tone=PALE*.9, bevel=.015)


def build():
    slabs(-24.9, 24.9, 23.05 - .4, 24.62, .085)
    for i in range(3): slabs(X0, X1, -Y0 + .42*i, -Y0 + .42*(i + 1) + (.0 if i < 2 else .9), .11*(i + 1), 1.35, GRANITE*1.10)
    slabs(X0, X1, -Y0 + 2.16, -Y1, .33, 1.35, GRANITE*1.06)
    for (a, b), n in (((END[0], X0 - .72), 3), ((X1 + .72, END[1]), 4)):
        k = max(2, round((b - a)/1.3)); u = np.linspace(a, b, k + 1)
        for p, q in zip(u, u[1:]): box(p + .001, q - .001, -WALL, -WALL + .34, -3., .66, tone=PALE*dice.uniform(.94, 1.05), bevel=.008)
        box(a - .03, b + .03, -WALL - .05, -WALL + .39, .66, .745, tone=PALE*1.08, bevel=.015)
        for i in range(n): bench(a + (b - a)*(i + .5)/n, -WALL - .62)
    for x in (X0 - .36, X1 + .36, END[0] - .32, END[1] + .32): box(x - .36, x + .36, -WALL - .22, -WALL + .50, -3., .92, tone=PALE*1.02, bevel=.015); box(x - .42, x + .42, -WALL - .28, -WALL + .56, .92, 1.02, tone=PALE*1.10, bevel=.02); vase(x, -WALL + .14, 1.02)


def hull():
    m.hull_box(-24.9, 24.9, -24.62, -22.9, -3., .085)
    m.hull_box(X0, X1, Y1, Y0, -3., .30)
    for a, b in ((END[0] - .7, X0), (X1, END[1] + .7)): m.hull_box(a, b, WALL - .52, WALL + .02, -3., .85)
