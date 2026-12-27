"""The parallel twin, its cooler and the exhaust."""
import numpy as np
import mesh, paint
from mesh import q, circle, unit, spline, fillet, frame, ANG
from photo import R, L, R1, L1

SIDE = {-1: np.array([[0, 0, -1.], [1, 0, 0], [0, 1, 0]]), 1: np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]])}   # local: back, up, outwards


def side(p, s): return p.at((0, 0, 0), SIDE[s])


def bolts(p, s, pts, w, kind='flange', d=.006, mat='Zinc'):
    side(p, s)
    for y, z in (R if s < 0 else L)(pts, w): p.bolt((y, z, w), (0, 0, 1), d, kind, mat)


def raised(p, text, c, wide, high, z, mat, lift=.0005, lean=.12, s=1):
    """Letters standing on a flat place (local x, y); s < 0: seen from the right, where back is on the left."""
    if mesh.FAR: return
    for o, holes in paint.word(text, -wide / 2, -high / 2, wide, high, .16, lean): f = lambda a: np.stack([c[0] + s * a[:, 0], c[1] - a[:, 1]], -1); p.slab(mat, f(o), z, z + lift, .0001, [f(h) for h in holes])


def round_cover(p, s, c, x, R_=.0805):
    """The big round lid with its bright ring of six teeth and the maker's sign."""
    p.at((s * 0, *c), SIDE[s]); k = 'EngineGrey'
    p.turned(k, [(R_ + .006, x - .050), (R_ + .006, x - .030), (R_, x - .024), (R_, x - .010), (R_ - .006, x - .003), (.0660, x - .002), (.0640, x - .0055), (.0570, x - .0060), (.0560, x - .0040), (.0480, x - .0040), (.0465, x - .0065), (.0440, x - .0070), (0, x - .0062)], 72, 30)
    ring = []; n = 6
    for i in range(n):
        a = np.pi / 2 + i * 2 * np.pi / n; w = 2 * np.pi / n
        for d, r in ((-.066, .0560), (-.060, .0655), (-.085, .0668), (-.085, .0700), (.085, .0700), (.085, .0668), (.060, .0655), (.066, .0560)): ring.append((r * np.cos(a + d), r * np.sin(a + d)))
        for t in np.linspace(.12, .88, 7): ring.append((.0560 * np.cos(a + w * t), .0560 * np.sin(a + w * t)))
    p.slab('RackSilver', np.array(ring), x - .008, x - .0012, .0006, [circle(.0488, 60)], 30)
    if not mesh.FAR:
        for i in range(n):                                                      # raised arcs between the teeth
            a = np.pi / 2 + (i + .5) * 2 * np.pi / n; t = np.linspace(-.36, .36, 12); o = np.vstack([np.stack([.0745 * np.cos(a + t), .0745 * np.sin(a + t)], -1), np.stack([.0625 * np.cos(a + t[::-1]), .0625 * np.sin(a + t[::-1])], -1)]); p.slab(k, fillet(o, .001, 1), x - .006, x - .0008, .0012)
        # the sign: a triangle of bars, and the name
        f = -1 if s < 0 else 1
        for i, (a, b) in enumerate(((-.0185, .0185), (-.0125, .0160), (-.0068, .0120))): y = .0150 - i * .0068; p.slab(k, fillet(np.array([(f * a, y), (f * b, y), (f * (b - .0030), y - .0042), (f * (a + .0040), y - .0042)]), .0004, 1), x - .0066, x - .0050, .0003)
        p.slab(k, np.array([(f * -.0020, -.0060), (f * .0070, -.0060), (f * .0022, -.0130)]), x - .0066, x - .0050, .0003); raised(p, 'VOGE', (0, -.0205), .024, .0060, x - .0066, k, .0014, 0, f)
    p.at()


def engine(p):
    ek, eg = 'EngineBlack', 'EngineGrey'
    # cases, both halves, seen from the right
    case = R([(903, 660), (930, 632), (975, 622), (1010, 628), (1034, 648), (1052, 676), (1095, 688), (1100, 745), (1075, 772), (1050, 792), (955, 796), (920, 768), (900, 735)], .15)
    side(p, -1); p.slab(ek, fillet(case, .008), -.160, .158, .004, [], 34, k=2)
    side(p, 1); out = fillet(case * [1, 1], .008); p.slab(ek, out, .157, .163, .002)
    # right: flange, clutch lid, lower lid with the drain hollow, small lid
    fl = R([(904, 664), (912, 648), (933, 634), (972, 623), (1003, 630), (1030, 652), (1047, 678), (1082, 688), (1095, 722), (1092, 745), (1066, 758), (1040, 780), (1002, 792), (962, 786), (934, 748), (912, 708)], .165)
    side(p, -1); p.slab(ek, fillet(fl, .007), .157, .170, .002, [], 34, k=2)
    low = R([(935, 730), (955, 772), (968, 784), (1022, 786), (1048, 760), (1062, 742), (1030, 722), (985, 742)], .18); p.slab(eg, fillet(low, .008), .160, .186, .006, [], 34, k=2)
    hol = R([(966, 764), (970, 761), (1003, 761), (1018, 777), (1008, 781), (972, 781)], .186); p.slab(ek, fillet(hol, .003), .1840, .1866, .001); y, z = R1(980, 772, .19); p.at((0, y, z), SIDE[-1]); p.turned('Zinc', [(.0075, .184), (.0075, .1905), (.0060, .1920), (0, .1920)], 6, 20); p.turned('Bronze', [(.0052, .1918), (.0052, .1930), (0, .1930)], 16)
    round_cover(p, -1, R1(976.5, 694, .20), .206)
    c = R1(1055, 715.7, .185); p.at((0, *c), SIDE[-1]); p.turned(ek, [(.0560, .150), (.0560, .168), (.0520, .178), (.0440, .1830), (.0410, .1835), (.0400, .1800), (0, .1800)], 56, 30)
    p.turned('Bronze', [(.0392, .1800), (.0392, .1850), (.0380, .1862), (.0262, .1862), (.0250, .1850), (.0215, .1850), (.0200, .1866), (.0120, .1866), (.0112, .1850), (0, .1850)], 56, 25); p.turned('Bronze', [(.0072, .1848), (.0072, .1880), (0, .1880)], 6, 20)
    if not mesh.FAR:
        for i in range(6):
            a = i * np.pi / 3 + .35; t = np.linspace(-.30, .30, 8); o = np.vstack([np.stack([.0252 * np.cos(a + t), .0252 * np.sin(a + t)], -1), np.stack([.0228 * np.cos(a + t[::-1]), .0228 * np.sin(a + t[::-1])], -1)]); p.slab('RackSilver', o, .1848, .1866, .0003)
            b = a + np.pi / 6; d = np.array([np.cos(b), np.sin(b)]); n_ = np.array([-d[1], d[0]]); p.slab('Deep', np.array([d * .0278 + n_ * .0006, d * .0278 - n_ * .0006, d * .0376 - n_ * .0009, d * .0376 + n_ * .0009]), .1858, .1864, .0001)
    bolts(p, -1, [(908, 666), (933, 638), (972, 628), (1003, 634), (1028, 655), (1046, 680), (1081, 690), (1090, 723), (1089, 741), (1065, 751), (1036, 775), (1000, 786), (962, 779), (936, 745), (915, 707)], .170)
    # clutch arm and cable
    y, z = R1(957, 646, .19); side(p, -1); p.slab(eg, fillet(R([(944, 634), (956, 630), (966, 656), (955, 660)], .19), .003), .172, .198, .002); p.at(); a = np.array([-.185, *R1(947, 632, .185)]); p.tube('Rubber', [a, a + [0, .012, .010], a + [.002, .026, .022]], [.0050, .0065, .0045], 10); p.tube('Zinc', [a + [.002, .026, .022], a + [.003, .036, .031]], .0038, 8)
    p.tube('Cable', spline([a + [.003, .034, .029], (-.165, *R1(990, 602, .165)), (-.150, *R1(1013, 582, .15)), (-.130, *R1(1022, 545, .13)), (-.085, -.130, .850), (-.070, -.185, .885)], 9), .0040, 8)
    # block and head lean forward
    side(p, -1); block = R([(1036, 682), (1094, 694), (1113, 618), (1050, 600)], .13); p.slab(ek, fillet(block, .003), -.142, .142, .003, [], 32)
    head = R([(1048, 604), (1113, 621), (1120, 590), (1112, 560), (1060, 548), (1044, 570)], .13); p.slab(ek, fillet(head, .005), -.146, .146, .004, [], 32)
    lid = R([(1052, 560), (1110, 572), (1116, 548), (1100, 532), (1064, 526), (1050, 540)], .11); p.slab(eg, fillet(lid, .006), -.128, .128, .006, [], 34, k=2)
    def rib(a, b, w0, w1, t, m=ek): d = unit(np.array(b) - a); n = np.array([-d[1], d[0]]) * t / 2; p.slab(m, np.array([a - n, b - n, b + n, a + n]), w0, w1, min(.001, t * .3))
    for s in (-1, 1):
        side(p, s)
        for t in (.12, .34, .80, .95): a = np.array(block[0]) * (1 - t) + np.array(block[1]) * t; b = np.array(block[3]) * (1 - t) + np.array(block[2]) * t; rib(a, b, .138, .148, .0045)
        for t in (.02, .22, .72): a = block[0] * (1 - t) + block[3] * t; b = block[1] * (1 - t) + block[2] * t; rib(a + (b - a) * .1, b, .138, .1465, .004)
        a = R([(1048, 603), (1113, 621)], .14); rib(a[0], a[1], .140, .1475, .0018, 'Zinc')
        if s < 0:
            y, z = R1(1070, 652, .148); k = np.array(block[1] - block[0]); k = unit(k); n = np.array([-k[1], k[0]]); c = np.array([y, z]); p.slab('PrintGrey', np.array([c - k * .011 - n * .011, c + k * .011 - n * .011, c + k * .011 + n * .011, c - k * .011 + n * .011]), .1415, .1432, .0002)
            if not mesh.FAR:
                g = np.random.default_rng(7)
                for i in range(9):
                    for j in range(9):
                        if g.random() < .48: e = c + k * (i - 4) * .0022 + n * (j - 4) * .0022; p.slab('Deep', np.array([e - k * .001 - n * .001, e + k * .001 - n * .001, e + k * .001 + n * .001, e - k * .001 + n * .001]), .1431, .1434, 0, back=False)
    p.at()
    for s in (-1, 1):
        for px in ((1066, 594), (1094, 602)): y, z = R1(*px, .145); p.bolt((s * .1405, y, z), (s, 0, 0), .006)
    # throttle bodies, their rail and the rubber necks to the filter box
    for x in (-.055, .055):
        a = np.array([x, *R1(1040, 588, 0)]); d = unit(np.array([0, *(R1(985, 556, 0) - R1(1040, 588, 0))])); p.tube(ek, [a, a + d * .030], .029, 24); p.tube('CastSilver', [a + d * .028, a + d * .078], .026, 24); p.tube('Rubber', [a + d * .076, a + d * .110], [.031, .030], 24); p.tube('Zinc', [a + d * .082, a + d * .087], .0320, 24)
        p.tube('Plastic', [a + d * .040 + [0, -.010, .026], a + d * .018 + [0, -.020, .048]], .0085, 12)
    a = np.array([0, *R1(1022, 560, 0)]); p.tube('Steel', [a + [-.100, 0, .0], a + [.100, 0, .0]], .0070, 12); p.box('Plastic', (-.098, *R1(1000, 585, .1)), (.030, .040, .034), .004); p.box('Plastic', (.100, *R1(1006, 578, .1)), (.030, .036, .030), .004)
    p.box('Plastic', (0, *R1(955, 540, 0)), (.200, .150, .110), .02, 2)
    # left side: generator lid, gear lid above, cover of the chain wheel
    side(p, 1); lf = L([(826, 704), (846, 690), (862, 680), (880, 652), (896, 640), (920, 644), (928, 672), (927, 700), (922, 745), (905, 786), (868, 800), (836, 786), (815, 750)], .17); p.slab(ek, fillet(lf, .008), .158, .170, .002, [], 34, k=2)
    g = L([(852, 694), (880, 664), (893, 650), (912, 652), (924, 676), (923, 712), (906, 716)], .17); p.slab(eg, fillet(g, .006), .165, .182, .005, [], 34, k=2); y, z = L1(900, 676, .18); p.at((0, y, z), SIDE[1]); p.turned(eg, [(.0135, .180), (.0135, .1835), (.0125, .1845), (0, .1845)], 28)
    round_cover(p, 1, L1(872, 743, .195), .198)
    side(p, 1); sc = L([(920, 709), (930, 706), (974, 716), (972, 778), (930, 788), (902, 790), (912, 770), (922, 742)], .17); p.slab(eg, fillet(sc, .005), .140, .172, .005, [], 34, k=2); p.slab(eg, fillet(L([(932, 716), (964, 724), (962, 770), (934, 778)], .172), .004), .170, .1745, .003)
    bolts(p, 1, [(861, 682), (825, 707), (816, 750), (837, 782), (868, 799), (890, 650), (917, 647), (926, 673), (931, 688)], .170); bolts(p, 1, [(966, 697), (960, 791), (923, 795), (946, 795)], .1625)
    # sump with fins, filter and drain
    side(p, 1); sump = L([(838, 806), (850, 850), (866, 868), (884, 875), (950, 875), (962, 850), (972, 800), (900, 796)], .05); p.slab(ek, fillet(sump, .006), -.100, .088, .008, [], 34, k=2)
    for x0 in (866, 893, 951): a = L([(x0, 822), (x0 + 4, 822), (x0 + 4, 866), (x0, 866)], .08); p.slab(ek, a, .080, .0915, .0012)
    p.slab(ek, fillet(L([(850, 818), (962, 818), (962, 825), (852, 825)], .08), .002), .080, .0935, .0015)
    y, z = L1(936, 838, .09); p.at((0, y, z), SIDE[1]); p.turned(ek, [(.0200, .080), (.0200, .098), (.0170, .101), (0, .101)], 28); p.bolt((0, 0, .1), (0, 0, 1), .010, 'button'); p.at()
    a = np.array([0, *L1(846, 800, 0)]); p.tube(eg, [a + [.03, .02, .0], a + [.03, -.055, -.006]], .034, 30); p.tube('Rubber', [a + [.03, -.020, -.002], a + [.03, -.026, -.0025]], .0352, 30)
    # starter behind the block, water pump and its hoses, breather
    b = np.array([0, *R1(1000, 640, .02)]); p.tube(ek, [b + [-.10, 0, .01], b + [.06, 0, .01]], .030, 26); p.tube('Rubber', spline([(.135, *L1(808, 700, .13)), (.150, *L1(790, 740, .15)), (.140, *L1(790, 790, .14)), (.110, *L1(840, 820, .11)), (.120, *L1(905, 812, .12)), (.125, *L1(950, 780, .12))], 9), .0145, 14)
    p.tube('Rubber', spline([(.110, -.300, .800), (.125, -.250, .770), (.120, -.165, .720), (.090, -.120, .700)], 8), .0150, 14); p.tube('Rubber', spline([(.130, *L1(944, 620, .15)), (.168, *L1(950, 648, .17)), (.176, *L1(946, 690, .17)), (.168, *L1(944, 716, .17))], 8), .0125, 12); p.tube('Rubber', spline([(.120, *L1(920, 612, .13)), (.166, *L1(934, 640, .17)), (.174, *L1(932, 676, .17)), (.165, *L1(934, 706, .17))], 8), .0095, 12)
    p.tube('EngineGrey', spline([(.130, *L1(962, 636, .15)), (.166, *L1(974, 644, .17)), (.170, *L1(994, 664, .17)), (.166, *L1(1000, 690, .17)), (.150, *L1(1002, 704, .16))], 8), .0115, 14); p.box('Plastic', (.160, *L1(992, 748, .17)), (.030, .044, .118), .004, 2); [p.box('Plastic', (.176, *L1(992, 718 + i * 15, .17)), (.004, .036, .008), .001) for i in range(5)]
    p.tube('Cable', spline([(.130, *L1(975, 715, .13)), (.140, *L1(972, 790, .13)), (.120, *L1(962, 832, .12)), (.090, *L1(920, 855, .1))], 8), .0040, 8)
    if not mesh.FAR:
        g = np.random.default_rng(12)                                           # leads and small hoses that fill the space over the cases
        for i in range(16):
            s = -1 if i % 2 else 1; y0 = g.uniform(-.13, .10); a = np.array([s * g.uniform(.08, .15), y0, g.uniform(.60, .66)]); b = np.array([s * g.uniform(.05, .13), y0 + g.uniform(-.12, .12), g.uniform(.70, .78)]); c = (a + b) / 2 + g.uniform(-.03, .03, 3); p.tube('Cable', spline([a, c, b], 8), g.choice([.0022, .003, .0045]), 7)
        for px in ((1040, 624), (1052, 615), (1004, 612), (985, 600)): c = np.array([-.138, *R1(*px, .14)]); p.box('Plastic', c, (.018, .022, .014), .002); p.tube('Cable', [c, c + [.020, 0, -.030], c + [.030, .004, -.090]], .004, 8)
    # horn, right in front
    c = np.array([-.130, *R1(1130, 716, .13)]); M_ = frame((-.75, -.62, 0)); p.at(c, M_); p.turned('PlasticGloss', [(0, -.018), (.030, -.018), (.036, -.010), (.0370, .004), (.0340, .008), (.0320, .006), (.0180, .010), (.0160, .007), (0, .007)], 36, 30); p.turned('Zinc', [(.0376, .001), (.0376, .0045), (.0340, .0075), (.0335, .0055)], 36); p.bolt((0, 0, .007), (0, 0, 1), .006); p.at(); p.box('Frame', c + [.020, .012, .040], (.004, .020, .070), .001); p.tube('Frame', [c, c + [.030, .040, .046], c + [.052, .060, .090]], .006, 10)
    # panel over the head with its bright edge, both sides
    for s, tr in ((-1, R), (1, R)):
        side(p, s); o = tr([(1043, 552), (1055, 549), (1082, 569), (1092, 554), (1108, 558), (1116, 606), (1056, 597)], .15); p.slab('Plastic', fillet(o, .002), .142, .156, .002); e = tr([(1046, 548), (1056, 546.5), (1081, 565), (1090, 551), (1107, 554)], .158); p.tube('RackSilver', np.c_[e, np.full(5, .1545)], .0032, 6)
    p.at()


def radiator(p):
    A, B = np.array([0, -.298, .575]), np.array([0, -.306, .850]); u = unit(B - A); n = np.array([0, -u[2], u[1]]); H = np.linalg.norm(B - A); M_ = np.stack([[1., 0, 0], u, -np.cross([1., 0, 0], u) * -1], -1); M_ = np.stack([np.array([1., 0, 0]), u, np.cross([1., 0, 0], u)], -1)
    p.at((A + B) / 2, M_); W = .150; f = 1 if M_[1, 2] < 0 else -1                                   # local z looks back or front
    p.box('Radiator', (0, 0, 0), (2 * W, H - .05, .018), .001)
    for s in (-1, 1): p.box('Plastic', (s * (W + .010), 0, 0), (.026, H - .02, .034), .006, 2)
    for s in (-1, 1): p.box('Plastic', (0, s * (H / 2 - .012), 0), (2 * W + .02, .022, .034), .004)
    if not mesh.FAR:
        for i in range(27): p.box('Radiator', (0, -H / 2 + .032 + i * (H - .064) / 26, f * .0115), (2 * W - .004, .0018, .008), .0004)
        for i in range(60): x = -W + .004 + i * (2 * W - .008) / 59; p.box('Radiator', (x, 0, f * .0098), (.0007, H - .055, .004), .0001)
        for i in range(9): p.box('Plastic', (0, -H / 2 + .040 + i * (H - .080) / 8, f * .0200), (2 * W - .006, .0030, .006), .001)
        for x in (-.050, .050): p.box('Plastic', (x, 0, f * .0195), (.004, H - .05, .006), .001)
    p.at((0, -.2735, .715), M_); p.turned('Plastic', [(.105, -.012), (.105, .012), (.100, .014), (.098, .010), (.098, -.010), (.100, -.014)], 48, closed=True)
    if not mesh.FAR:
        for i in range(7): a = 2 * np.pi * i / 7; p.sheet('Plastic', [[(r * np.cos(a + d), r * np.sin(a + d), z) for r in (.028, .060, .094)] for d, z in ((-.22, -.006), (.22, .006))], .0015, nu=2, nv=2, smooth=False)
        p.turned('Plastic', [(.030, -.012), (.030, .010), (.026, .013), (0, .013)], 24); p.box('Plastic', (0, .012, -.011 * f), (.204, .008, .004), .001); p.box('Plastic', (0, -.012, -.011 * f), (.204, .008, .004), .001)
    else: p.turned('Plastic', [(.098, -.002), (0, -.002)], 16)
    p.at(); p.tube('Plastic', [(.120, -.300, .836), (.120, -.298, .868)], [.017, .017], 16)


def exhaust(p):
    pts = lambda L_: np.array([(x, *R1(a, b, -x if x < 0 else 0)) for a, b, x in L_])
    # two pipes from the head down to the collector under the engine
    for i, x in enumerate((-.050, .050)):
        path = np.array([(x, -.150, .620), (x, -.215, .600), (x - .004, -.262, .560), (x - .006, -.274, .500), (x - .008, -.264, .420), (x * .8 - .010, -.230, .330), (x * .55 - .018, -.172, .268), (x * .45 - .030, -.090, .247), (x * .30 - .044, -.030, .242)]) + ([0, .020, .006] if i == 0 else [0, 0, 0]); X = spline(path, 9); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]); u = d / d[-1]; r = .0168 + .0058 * (np.clip((u - .28) / .03, 0, 1) - np.clip((u - .47) / .03, 0, 1))
        p.tube('HeatSteel', X, r, 20, uv='run')
        for t in (.275, .312, .468, .502): k = int(np.argmin(abs(u - t))); weld(p, X[k], unit(X[k + 1] - X[k - 1]), r[k] + .0004)
        p.at(X[int(len(X) * .06)], frame(unit(X[4] - X[2]))); p.slab('Zinc', fillet(np.array([(-.034, 0), (0, .024), (.034, 0), (0, -.024)]), .012), -.004, .004, .001, [circle(.0165, 20)]); p.at()
        k = int(np.argmin(abs(u - .20))); e = X[k] + [-.014, -.010, 0]; p.tube('Zinc', [e, e + [-.012, -.014, .004]], .0062, 6); p.tube('Zinc', [e + [-.012, -.014, .004], e + [-.026, -.030, .009]], .0048, 12); p.tube('Cable', spline([e + [-.026, -.030, .009], e + [-.040, -.030, .050], (-.130, -.250, .640), (-.120, -.180, .690)], 7), .0026, 7)
    # box under the engine and the pipe out to the right
    S_ = []
    for y, x, w, h, z in ((-.050, -.044, .040, .021, .243), (-.020, -.046, .056, .028, .241), (.060, -.056, .058, .029, .240), (.110, -.075, .040, .024, .242), (.150, -.092, .0230, .0225, .2445)): r = mesh.ring_oval(w, h, q(28, 14), 2.4); S_.append(np.c_[x + r[:, 0], np.full(len(r), y), z + r[:, 1]])
    p.loft('Steel', S_)
    tail = pts([(904, 843, -.094), (882, 844.5, -.108), (850, 845, -.128), (818, 839, -.147), (794, 822, -.158), (773, 792, -.163), (762, 750, -.165), (753, 710, -.166), (745, 676, -.169), (733, 659, -.174), (714, 649.5, -.179), (697, 643, -.183)]); X = spline(tail, 8); p.tube('Steel', X, .0212, 24)
    weld(p, X[2], unit(X[3] - X[1]), .0216); a = X[4]; d = unit(X[5] - X[3]); p.tube('Steel', [a - d * .013, a + d * .013], .0238, 24); p.at(a, frame(d)); p.box('Zinc', (0, -.029, 0), (.012, .016, .022), .002); p.bolt((.006, -.031, 0), (1, 0, 0), .008); p.at(); weld(p, X[20], unit(X[21] - X[19]), .0215)
    # heat shield on the rising pipe
    o = R([(740, 640), (747, 646), (756, 659), (764, 684), (769, 703), (782, 790), (788, 799), (816, 826), (822, 835), (806, 838), (796, 831), (767, 806), (758, 790), (744, 706), (735, 694), (717, 688), (722, 671)], .195); f = mesh.Plate([(*R1(740, 645, .19), .1960), (*R1(722, 680, .19), .1960), (*R1(750, 700, .19), .1955), (*R1(766, 700, .19), .1955), (*R1(775, 795, .19), .1920), (*R1(765, 795, .19), .1920), (*R1(815, 833, .18), .1760), (*R1(800, 830, .18), .1790)])
    ax = R([(735, 660), (751, 690), (760, 740), (772, 794), (815, 833)], .19); f.fold(ax, -.45, -.45, .006); p.panel('Steel', fillet(o, .004), f, -1, .0016, .0012, .010, lines=[ax])
    for px in ((750.5, 684.5), (791.5, 819)): y, z = R1(*px, .195); p.bolt((-f(np.array([[y, z]]))[0], y, z), (-1, 0, 0), .006, 'washer')
    if not mesh.FAR:
        for i in range(3): y, z = R1(764.5 + i * 2.6, 742 + i * 10, .195); x = f(np.array([[y, z]]))[0]; d = unit(np.array([.55, .30])); p.at((0, y, z), SIDE[-1]); p.slab('Deep', fillet(np.array([d * -.0075 + [-.0, .0010], d * -.0075 - [0, .0010], d * .0075 - [0, .0010], d * .0075 + [0, .0010]]), .0004, 1), x - .001, x + .0006, .0001); p.at()
    silencer(p)


def weld(p, c, d, r):
    """A seam: small overlapping scales round a pipe."""
    if mesh.FAR: return
    M_ = frame(d); n = 30; t = np.linspace(0, 2 * np.pi, n * 3, endpoint=False); X = c + (np.cos(t)[:, None] * M_[:, 0] + np.sin(t)[:, None] * M_[:, 1]) * r; p.tube('Steel', X, .0016 + .0005 * np.cos(t * n), 6, True, crease=80)


SIL = dict(a=np.array([-.186, *R1(484, 559, .186)]), b=np.array([-.183, *R1(692, 641, .186)]))


def silencer(p):
    a, b = SIL['a'], SIL['b']; d = unit(b - a); up = unit(np.cross(np.cross(d, (0, 0, 1.)), d)); M_ = np.stack([np.cross(up, d), up, d], -1); p.at(a, M_); Lg = np.linalg.norm(b - a); ins = -1 if M_[0, 0] > 0 else 1        # local x that looks outwards
    def ring(w, h, z, k=1., c=0., lean=0.):
        o = np.array([(-.60, -1), (.30, -1), (1, -.62), (1, .55), (.55, 1), (-.45, 1), (-1, .60), (-1, -.55)]) * [w, h]; o[:, 0] *= ins; r = mesh.even(fillet(mesh.ccw(o), np.minimum(w, h) * .62 * k, 5), q(72, 24)); r = np.roll(r, -np.argmax(r[:, 0] * .3 + r[:, 1]), 0); y = r[:, 1] + c; return np.c_[r[:, 0], y, z + (y - c) * lean]
    seam, mouth = -.36, -.63                                                                         # how the joint and the mouth lean
    p.loft('Steel', [ring(.0425, .0755, .046, 1, 0, seam), ring(.0425, .0755, .050, 1, 0, seam), ring(.0425, .0770, .120), ring(.0425, .0775, .200), ring(.0415, .0765, Lg - .058), ring(.0390, .0700, Lg - .040), ring(.0300, .0420, Lg - .010), ring(.0235, .0245, Lg), ring(.0225, .0225, Lg + .006)])
    p.loft('Carbon', [ring(.0405, .0735, .052, 1, 0, seam), ring(.0440, .0775, .0520, 1, 0, seam), ring(.0452, .0790, .049, 1, 0, seam), ring(.0452, .0770, -.012, .9, -.002, -.24), ring(.0405, .0480, -.050, .8, -.010, mouth), ring(.0385, .0455, -.054, .8, -.010, mouth), ring(.0350, .0430, -.054, .8, -.010, mouth), ring(.0340, .0420, -.048, .8, -.010, mouth), ring(.0335, .0420, -.010, .8, -.008, mouth)], '', 40)
    r = ring(.0338, .0424, -.012, .8, -.008, mouth); v, f = mesh.fill([r[:, :2]]); p.add('Deep', np.c_[v, -.012 + (v[:, 1] + .008) * mouth], f[:, ::-1])
    T = lambda y: (y + .010) * mouth - .0500
    o = fillet(mesh.ccw(np.array([(-.60, -1), (.60, -1), (.98, -.66), (.98, -.16), (.62, -.04), (.62, .10), (.98, .22), (.98, .72), (.60, 1), (-.60, 1), (-.98, .72), (-.98, .22), (-.62, .10), (-.62, -.04), (-.98, -.16), (-.98, -.66)]) * [.0345, .0425]), .003, 3) - [0, .010]; hs = []
    if not mesh.FAR:
        s = .0048; keep = mesh.inset(o, .0018)
        for i in range(-9, 10):
            for j in range(-14, 15):
                c = np.array([(i + (j % 2) / 2) * s * 1.93, j * s * 1.40 - .010]); h = circle(s * .93, 6, (0, 0), np.pi / 6) * [1, .84] + c
                if mesh.inside(h, keep).all(): hs.append(h)
    k0 = len(p.items); p.slab('RackSilver', o, -.0010, .0010, .0003, hs, 30); base = p.o, p.M
    for i in range(k0, len(p.items)):                                                            # laid into the slant of the mouth
        m, V, F, uv, c = p.items[i]; X = (V - base[0]) @ base[1]; X[:, 2] += T(X[:, 1]); p.items[i] = (m, X @ base[1].T + base[0], F, uv, c)
    for x in (-.0285, .0285): p.bolt((x, -.0088, T(-.0088) - .001), (0, 0, -1), .005, 'button')
    # outer guard of carbon over the upper outside: long above, reaching down at its front end
    rows = []; ang = lambda v: np.arctan2(v, 1 if v < .55 else 1 - (v - .55)); w, h = .0425 + .0085, .0775 + .0095
    for z, lo in ((.036, .064), (.050, .0540), (.076, .0430), (.120, .0370), (.172, .0290), (.205, .0190), (.233, .0060), (.262, -.0110), (.310, -.0110), (.334, -.0060), (.342, .0200)):
        g = ring(w, h, z)[:, :2]; an = np.arctan2(g[:, 1] / h, g[:, 0] * ins / w); o_ = np.argsort(an); rows.append([(np.interp(t, an[o_], g[o_, 0]), np.interp(t, an[o_], g[o_, 1]), z) for t in np.linspace(1.60, ang(lo / h), 12)])
    k0 = len(p.items); p.sheet('Carbon', np.array(rows) if ins > 0 else np.array(rows)[:, ::-1], .0034, nu=2, nv=2, smooth=False, crease=35); fix(p, k0)
    p.bolt((ins * .0512, .0300, .2850), (ins, 0, 0), .008, 'washer'); p.tube('Carbon', [(ins * .0506, .0560, .2160), (ins * .0506, .0340, .2440)], .0022, 6); p.tube('Carbon', [(ins * .0506, .0500, .2120), (ins * .0506, .0280, .2400)], .0016, 6)
    p.turned('Zinc', [(.0235, Lg - .002), (.0262, Lg - .001), (.0262, Lg + .012), (.0220, Lg + .013)], 28); p.box('Frame', (0, .0860, .2200), (.014, .034, .044), .004); p.bolt((ins * .007, .0960, .220), (ins, 0, 0), .008); p.at()


def fix(p, k):
    """Turns a sheet the other way if it was laid inside out (its outside must lie farther from the middle of the silencer)."""
    m, V, F, uv, c = p.items[k]; n = len(V) // 2; mid = (SIL['a'] + SIL['b']) / 2; d = unit(SIL['b'] - SIL['a']); r = lambda X: np.linalg.norm((X - mid) - ((X - mid) @ d)[:, None] * d, axis=1).mean()
    if r(V[:n]) < r(V[n:]):
        A, B = V[:n], V[n:]; V = np.vstack([A * 2 - B, A]); 
    a = V[F[:, 1]] - V[F[:, 0]]; b = V[F[:, 2]] - V[F[:, 0]]; vol = (np.cross(a, b) * V[F[:, 0]]).sum()
    p.items[k] = (m, V, F if vol > 0 else F[:, ::-1], uv, c)
