"""National Gymnastics Arena: a round glass front on a dark terrace, three white ribbons that wave round it, a light grille along the roof, the hall behind.
The ribbons of the front are read off a photo: at so many pixels across, the upper and the lower edge. The rest of the way round they go on in the same manner."""
from base import *
RIBBONS = [
    '212 729 733 263 726 734 313 725 731 364 722 732 415 721 732 465 722 734 516 719 729 567 711 721 617 698 714 668 686 710 719 680 711 820 676 719 900 690 737 960 700 742 1020 706 740 1080 706 727 1130 707 718 1200 709 716 1290 711 716 1370 706 714 1450 712 728 1510 728 741',
    '212 674 682 263 679 689 313 672 679 364 655 668 415 635 655 465 631 657 516 635 655 567 642 653 617 647 658 668 635 658 719 620 650 769 607 638 820 593 620 900 578 607 980 572 603 1050 588 618 1130 610 635 1200 631 642 1270 628 640 1340 610 635 1430 615 640 1510 630 656',
    '212 601 608 263 597 605 313 589 597 364 569 587 415 552 577 465 534 564 516 521 554 567 507 551 617 496 551 668 489 547 719 482 541 769 479 538 820 477 535 920 483 537 1010 492 541 1130 503 549 1200 520 562 1270 538 566 1350 546 567 1430 538 563 1510 549 585']
FOCUS, EYE, HORIZON, MIDDLE, AWAY = 1720., 1.7, 857, 858, 86.       # of that photo
FLOOR, TOP = 2.6, 21.2

def along(p, n):
    """`n` + 1 points at even steps on an open line."""
    d = [0]
    for a, b in zip(p, p[1:]): d.append(d[-1] + dist(a, b))
    out, j = [], 0
    for i in range(n + 1):
        t = d[-1]*i/n
        while j < len(p) - 2 and d[j + 1] < t: j += 1
        f = (t - d[j])/(d[j + 1] - d[j]); out.append((p[j][0] + (p[j + 1][0] - p[j][0])*f, p[j][1] + (p[j + 1][1] - p[j][1])*f))
    return out, d[-1]
def smooth(p, n=8):
    q = [p[0], *p, p[-1]]; out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            t = i/n; out.append(tuple(.5*(2*b[k] + (c[k] - a[k])*t + (2*a[k] - 5*b[k] + 4*c[k] - d[k])*t*t + (3*b[k] - a[k] - 3*c[k] + d[k])*t**3) for k in (0, 1)))
    return out + [p[-1]]
def push(p, by):
    """The line moved sideways to its right (outward, when it runs against the clock); `by` is a number for every point."""
    out = []
    for i, (x, y) in enumerate(p):
        a, b = p[max(0, i - 1)], p[min(len(p) - 1, i + 1)]; l = dist(a, b); out.append((x + (b[1] - a[1])/l*by[i], y - (b[0] - a[0])/l*by[i]))
    return out

def build(own):
    n = len(own); i = max(range(n), key=lambda i: (own[i][1] + own[(i + 1) % n][1]) if dist(own[i], own[(i + 1) % n]) > 50 else -999)
    line = own[(i + 1) % n:] + own[:(i + 1) % n]             # from the left end of the straight back, down the left side, round the front, up to the right end
    rim, _ = along(smooth(line), 240);
    end = max(y for x, y in rim); front = min(y for x, y in rim)
    def inset(x, y): f = max(0, min(1, (y - front)/(.55*(end - front)))); b = max(0, min(1, (y - end + 45)/45)); return (7.8 + 13.5*(1 - f)**2.2)*(1 - b) + .7*b
    wall, long = along(push(rim, [-inset(x, y) for x, y in rim]), 288); N = len(wall) - 1; step = long/N
    rim = push(rim, [-6.5*max(0, 1 - (dist(p, (31., 47.4))/13)**2)**.5 - 1.4*max(0, 1 - ((p[1] - 27.)/14)**2)*(p[0] > 0) for p in rim])      # service roads of the map end there and pass there
    # terrace: a dark foot, stairs in three places
    stair = lambda x, y: y < front + 62 and (x > 24 or x < -34)
    lid('8d8f8f', rim, FLOOR); depth = 4.6; rise = 7
    for j, (a, b) in enumerate(zip(rim, rim[1:] + rim[:1])):
        o = Vector((b[1] - a[1], a[0] - b[0], 0))
        fit('4d5357', [(*a, FOOT), (*b, FOOT), (*b, FLOOR), (*a, FLOOR)], o)
    rail = push(rim, [-.4]*len(rim))
    for a, b in zip(rail[4:-5], rail[5:-4]):
        if stair(*a): continue
        with edge(a, b):
            w = dist(a, b); quad(glaze('6aa598'), -w/2 + .03, w/2 - .03, FLOOR, FLOOR + 1.35, 0); m.face(glaze('6aa598'), (w/2 - .03, .06, FLOOR), (-w/2 + .03, .06, FLOOR), (-w/2 + .03, .06, FLOOR + 1.35), (w/2 - .03, .06, FLOOR + 1.35))
            box(paint('c5c8c8'), 0, .03, FLOOR + 1.35, w, .1, .06, '')
    runs = []                                                # stairs lie against the foot, outside it by their own width
    for j in range(len(rim) - 1):
        if stair(*rim[j]) and (j % 26) < 21: runs.append(j)
    for j in runs:
        a, b = rim[j], rim[j + 1]
        for k in range(rise):
            l = dist(a, b); nx, ny = (b[1] - a[1])/l, (a[0] - b[0])/l; u, v = .36*k + .02, .36*(k + 1) + .02; z = FLOOR*(1 - (k + 1)/(rise + 1))
            q = lambda p, d, z: (p[0] + nx*d, p[1] + ny*d, z)
            m.face('7c8184' if k % 2 else '888d90', q(a, u - .02, z), q(a, v, z), q(b, v, z), q(b, u - .02, z)); m.face('5f6568', q(a, v, FOOT if k == rise - 1 else z - .4), q(b, v, FOOT if k == rise - 1 else z - .4), q(b, v, z), q(a, v, z))
            for p, other, first in ((a, b, True), (b, a, False)):
                if (j - 1 if first else j + 1) not in runs: fit('5f6568', [q(p, u - .02, FOOT), q(p, v, FOOT), q(p, v, z), q(p, u - .02, z)], (p[0] - other[0], p[1] - other[1], 0))
    # the glass, four floors, a thick post at every sixth line
    levels = steps_(FLOOR, TOP - .6, 4); G = ['43565b', '4b5f64', '3d4d52', '52666a', '475b5d']; mid = min(range(N), key=lambda i: wall[i][1] + abs(wall[i][0])*.05)
    for i, (a, b) in enumerate(zip(wall, wall[1:])):
        with edge(a, b):
            w = dist(a, b); quad(paint('8d8780'), -w/2, w/2, FLOOR, TOP, 0)
            for f, (z0, z1) in enumerate(zip(levels, levels[1:])):
                cut = z0 + (z1 - z0)*(.66 if f % 2 else .34)
                for s0, s1 in ((z0 + .12, cut - .05), (cut + .05, z1 - .06)): quad(glaze(G[(i*7 + f*3 + (s0 > cut)) % 5]), -w/2 + .06, w/2 - .06, s0, s1, -.04)
            if i % 6 == 0: box(paint('a39c92'), -w/2, -.12, FLOOR, .2, .3, TOP - FLOOR, 'ub')
            for z in levels[1:-1]: box(paint('8f8982'), 0, -.06, z - .06, w, .14, .16, 'brl')
            box(paint('d9d9d5'), 0, -.2, TOP - .6, w, .5, .6, 'brl')
    a, b = wall[-1], wall[0]                                 # the straight back: metal with doors for lorries
    with edge(a, b):
        w = dist(a, b); quad(steel('b9bcbd'), -w/2, w/2, FLOOR, TOP, 0)
        for x in row(w, 5): box(paint('5c6265'), x, -.1, FLOOR, 7, .25, 5.2, 'ub')
        for x in row(w, 9): quad(glaze('56686d'), x - 2.6, x + 2.6, 11.5, 14.5, -.05); quad(glaze('56686d'), x - 2.6, x + 2.6, 16.3, 18.6, -.05)
    def door(c, wide, high=4.4):                             # a dark frame that stands out, bright doors
        with edge(wall[c - 1], wall[c + 1]):
            quad(paint('5b5f61'), -wide/2, wide/2, FLOOR, FLOOR + high, -1.)
            for s in (-1, 1): fit(paint('6a6e70'), [(s*wide/2, -1., FLOOR), (s*wide/2, 1.2, FLOOR), (s*wide/2, 1.2, FLOOR + high), (s*wide/2, -1., FLOOR + high)], (s, 0, 0))
            m.face(paint('6a6e70'), (-wide/2, -1., FLOOR + high), (wide/2, -1., FLOOR + high), (wide/2, 1.2, FLOOR + high), (-wide/2, 1.2, FLOOR + high)); quad(paint('2f3437'), -wide/2 + .6, wide/2 - .6, FLOOR, FLOOR + high - .5, -1.03)
            c_ = round((wide - 1.4)/1.25)
            for x in row(wide - 1.4, c_): quad(glaze('9cc9d2'), x - .56, x + .56, FLOOR + .1, FLOOR + 2.7, -1.07)
    for d in (-3, 3): door(mid + d, 8.4)
    door(mid + 34, 6.4, 3.6); door(mid - 34, 6.4, 3.6)
    # ribbons
    eye = (0., wall[mid][1] - AWAY); hang = push(wall, [2.6]*len(wall))
    def seen(px):
        dx = (px - MIDDLE)/FOCUS; best = None
        for i, (a, b) in enumerate(zip(hang, hang[1:])):
            fa, fb = [(p[0] - eye[0]) - dx*(p[1] - eye[1]) for p in (a, b)]
            if fa*fb <= 0 and fa != fb:
                t = fa/(fa - fb); d = a[1] + (b[1] - a[1])*t - eye[1]
                if d > 0 and (best is None or d < best[1]): best = (i + t, d)
        return best
    for k, text in enumerate(RIBBONS):
        v = list(map(float, text.split())); known = []
        for px, up, lo in zip(v[::3], v[1::3], v[2::3]):
            s = seen(px)
            if s: known.append((s[0], EYE + (HORIZON - up)*s[1]/FOCUS, EYE + (HORIZON - lo)*s[1]/FOCUS))
        known.sort(); s0, s1 = known[0][0], known[-1][0]; mean = (8.7, 13.6, 18.4)[k]
        def free(s): w = s*step; c = mean + .9*sin(w/8.5 + 2.1*k) + .5*sin(w/5.1 + k); h = 1.5 + 1.1*sin(w/12. + 1.7*k); return c + h/2, c - h/2
        def edges_(s):
            if s0 <= s <= s1:
                for (a, u0, l0), (b, u1, l1) in zip(known, known[1:]):
                    if a <= s <= b: t = (s - a)/max(1e-6, b - a); t = t*t*(3 - 2*t); return u0 + (u1 - u0)*t, l0 + (l1 - l0)*t
            u, l = free(s); e = known[0] if s < s0 else known[-1]; t = min(1, abs(s - e[0])*step/14); t = t*t*(3 - 2*t); return e[1]*(1 - t) + u*t, e[2]*(1 - t) + l*t
        first, last = 26, N - 26; body = range(first, last + 1); shape = []
        up_, lo_ = [], []
        for i in range(N + 1):
            u, l = edges_(i); w = i*step; close = min(1, max(0, (i - first)/9), max(0, (last - i)/9)); h = max(.35, u - l)*(.25 + .75*close); c = (u + l)/2
            side = min(1, abs(wall[i][0])/45); out = (2.6 + 1.6*side + (1. + .5*side)*sin(w/7.3 + 2*k))*(.25 + .75*close); up_.append(out); lo_.append((out - .5 - .22*h)); shape.append((c + h/2, c - h/2, h))
        T, B, W = push(wall, up_), push(wall, lo_), push(wall, [.05]*len(wall)); M = push(wall, [(a + b)/2 - .16*q[2] for a, b, q in zip(up_, lo_, shape)])
        P = [[(*W[i], shape[i][0] - .55), (*T[i], shape[i][0]), (*M[i], (shape[i][0] + shape[i][1])/2), (*B[i], shape[i][1])] for i in range(N + 1)]
        tone = ['f1f1ee', 'ebebe7', 'dfe0dc']
        for i in list(body)[:-1]:
            o = Vector((*T[i], 0)) - Vector((*wall[i], 0)); d = o.normalized()*.07
            for j in range(3):
                q = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]; look = Vector((0, 0, 1)) if j == 0 else o; fit(paint(tone[j]), q, look)
                back = Vector((0, 0, -.07)) if j == 0 else -d; fit(paint('c9cac6'), [tuple(Vector(p) + back) for p in q], -look)
            a, b = P[i][3], P[i + 1][3]; fit(paint('9a9c9a'), [a, b, tuple(Vector(b) - d), tuple(Vector(a) - d)], (0, 0, -1)); a, b = P[i][1], P[i + 1][1]
            if i % 6 == 0:
                m.tube(paint('b4b6b5'), P[i][3], (*wall[i], shape[i][1] - .3), .06, 3); m.tube(paint('b4b6b5'), P[i][1], (*wall[i], shape[i][0] + 1.), .045, 3)
                if k == 2:                                   # masts on the roof edge and their cables
                    r = push(wall, [-.3]*len(wall))[i]; z = TOP + 2.5; box(paint('e3e4e2'), *r, TOP, .2, .2, 2.5); m.tube(paint('c8cac9'), (*r, z), P[i][1], .04, 3); m.tube(paint('c8cac9'), (*r, z), (r[0] - o.x*.9, r[1] - o.y*.9, TOP + .2), .04, 3)
        for i in (first, last):
            o = Vector((*wall[i + 1], 0)) - Vector((*wall[i], 0)); fit(paint('d5d6d3'), P[i], -o if i == first else o)
    # roof: the grille that leans in, the flat ring, the hall
    a, b, c = push(wall, [-.6]*len(wall)), push(wall, [-7.]*len(wall)), push(wall, [-7.2]*len(wall)); cut = slice(20, N - 19); R0, R1, H0, H1 = a[cut], b[cut], TOP + .1, TOP + 2.9
    lid('a9aaa8', wall, TOP)
    for i in range(len(R0) - 1):
        for f, g, s in ((.0, .16, 0), (.24, .40, 1), (.48, .64, 0), (.72, .88, 1)):
            at = lambda p, q, t: (p[0] + (q[0] - p[0])*t, p[1] + (q[1] - p[1])*t, H0 + (H1 - H0)*t**.8)
            q = [at(R0[i], R1[i], f), at(R0[i + 1], R1[i + 1], f), at(R0[i + 1], R1[i + 1], g), at(R0[i], R1[i], g)]; fit(paint('e6e7e4' if s else 'dcdeda'), q, (0, 0, 1)); fit(paint('bfc1be'), [(x, y, z - .05) for x, y, z in q], (0, 0, -1))
        if i % 3 == 0: bar(paint('cfd1ce'), (*R0[i], H0), (R1[i][0], R1[i][1], H1), .14, .18)
        if i % 3 == 0: bar(paint('cfd1ce'), (*R1[i], TOP), (*R1[i], H1), .14, .14)
    cx = 0.; y0, y1 = wall[mid][1] + 15, end - 38; w = 41; hall = [(cx - w + 13, y0), (cx + w - 13, y0), (cx + w, y0 + 14), (cx + w, y1 - 12), (cx + w - 12, y1), (cx - w + 12, y1), (cx - w, y1 - 12), (cx - w, y0 + 14)]
    mid_x = sum(p[0] for p in own if p[1] > end - 25)/max(1, sum(p[1] > end - 25 for p in own)); hall = [(x + mid_x*max(0, (y - 0)/end)*.6, y) for x, y in hall]
    prism(steel('d9dad8'), hall, TOP, TOP + 2.6, 'd5d3cc'); 
    for x in (-24, 0, 24):
        for y in (y0 + 24, (y0 + y1)/2, y1 - 24): box(paint('b9bcbc'), x + mid_x*max(0, y/end)*.6, y, TOP + 2.6, 3.2, 5., 1.3)
