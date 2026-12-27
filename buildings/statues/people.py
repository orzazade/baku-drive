"""Taghiyev and Ashig Alasgar on the pavement, and the two girls of Fountains Square."""
import numpy as np
from posed import *
from figure import hand
import stone as st
from pack import Piece
from poets2 import papakha
from suits import fist_of, combed

GOLD = (1.45, 1.05, .62)


def dressed(cloth, skin=(2.0, 1.42, .74), dark=(.72, .60, .47)):
    """Hands of passers-by keep the skin bright; the clothes and the hair stay dark. cloth(x, y, z): where the dark parts are."""
    return lambda V: np.where(cloth(*V.T)[:, None], dark, skin)


def star(b, c, n, s):
    """An order: eight rays and a knob, lying on the chest. n: the way out of the chest."""
    c, n = V3(*c), unit(n); u = unit(np.cross(n, (0, 0, 1))); v = np.cross(u, n); [b.add(limb(c, c + (u*cos(a) + v*sin(a))*s*(1 if i % 2 == 0 else .72), s*.26, s*.09), .002) for i, a in enumerate(np.arange(8)*tau/8)]; b.add(egg(c + n*s*.12, (s*.30,)*3), .003)


def taghiyev():
    p = Piece('TaghiyevStatue', 'Haji Zeynalabdin Taghiyev with a cane, bronze, 2022', 120000); k = 2.35/1.98
    st.box(p, .95, 1.25, st.FOOT, .04, 'Bronze', (.8, .8, .8), y=-.05, edge=.008)
    b = Block((-.48, -.36, -.01), (.46, .46, 1.62), .0060); r = b.gather; trouser(b, (-.090, .0, .92), (-.10, .0, .50), (-.105, -.02, .09), (.115, .100, .080), .012, seed=1, toe=(-.12, 1), crease=False); trouser(b, (.090, .0, .92), (.115, .06, .50), (.125, .10, .09), (.115, .100, .080), .012, seed=2, toe=(.28, 1), crease=False)
    b.add(loft([((0, -.01, .55), .240, .185), ((0, -.005, .72), .232, .185), ((0, .015, .92), .222, .195), ((0, .035, 1.08), .215, .195), ((0, .03, 1.24), .212, .172), ((0, .0, 1.38), .212, .135), ((0, -.01, 1.46), .175, .110), ((0, -.01, 1.55), .080, .078)], n=2.3), .012); b.cut(loft([((0, -.01, .50), .222, .167), ((0, -.005, .575), .215, .160)], n=2.3, spots=6), .006)
    b.fold([(.012, .2, 1.46), (.014, .25, 1.05), (.016, .22, .555)], .010, .012, ends=(.02, 0), skew=.6); b.fold([(-.02, .22, .95), (-.03, .22, .75), (-.05, .2, .56)], .03, .014, ends=(.4, 0)); r([(-.14, .16, .95), (-.21, -.06, .95)], [(-.15, .18, .56), (-.25, -.06, .56)], 3, (.004, .016), seed=91, wild=.5, ends=(.4, 0)); r([(.14, .16, .95), (.21, -.06, .95)], [(.15, .18, .56), (.25, -.06, .56)], 3, (.004, .016), seed=92, wild=.5, ends=(.4, 0)); r([(-.12, -.14, .95), (.12, -.14, .95)], [(-.17, -.2, .56), (.17, -.2, .56)], 4, (.004, .020), seed=93, wild=.4, ends=(.3, 0))
    for z in np.linspace(1.36, .98, 6): b.add(egg(b.snap([(-.014, .25, z)], out=.09)[0], (.010, .007, .010)), .002)
    # broad ribbon from one shoulder to the other hip, orders on both sides
    L = b.snap(spline([(.135, .10, 1.475), (.06, .17, 1.33), (-.06, .23, 1.16), (-.20, .15, .99)], 14), out=.06); b.add(loft([(q, .050, .006) for q in L], front=(0, 1, .25), n=4), .003); b.add(loft([(L[-1] + V3(0, 0, .02), .045, .01), (L[-1] + V3(-.005, .0, -.12), .042, .008)], front=(-.5, 1, 0), n=4), .004)
    for x, z, s in ((-.105, 1.345, .034), (-.045, 1.405, .026), (.10, 1.27, .026), (.075, 1.19, .030), (.13, 1.19, .026), (.10, 1.12, .024), (.12, 1.34, .020)): c = b.snap([(x, .22, z)], out=.09)[0]; star(b, c + V3(0, .010, 0), (x*1.5, 1, .1), s*1.35)
    b.add(loft([((0, -.01, 1.475), .098, .096), ((0, -.005, 1.565), .080, .080)], n=2., spots=6), .008); q = np.random.default_rng(4)
    for i in range(70): a = q.random()*tau; z = 1.485 + .075*q.random(); t = (z - 1.475)/.09; b.add(egg(((.100 - .018*t)*cos(a), -.008 + (.098 - .016*t)*sin(a), z), (.013, .013, .010)), .004)
    B = Block((-.50, -.36, .86), (.46, .32, 1.52), .0062); s1, e1, w1 = V3(-.205, -.01, 1.385), V3(-.335, -.03, 1.13), V3(-.330, .10, .94); s2, e2, w2 = V3(.205, -.01, 1.385), V3(.325, -.07, 1.13), V3(.17, -.23, 1.00)
    sleeve(B, s1, e1, w1, (.076, .075, .064), .008, cuff=False, seed=3); sleeve(B, s2, e2, w2, (.076, .075, .064), .008, cuff=False, seed=4)
    for e, w in ((e1, w1), (e2, w2)):
        u = unit(w - e); B.add(loft([(w - u*.075, .079, .079), (w - u*.0, .080, .080)], front=(0, .4, 1), n=2., spots=5), .005); f, g = unit(np.cross(u, (0, 0, 1.))), None; g = np.cross(u, f)
        for i in range(60): a = q.random()*tau; B.add(egg(w - u*(.004 + .068*q.random()) + (f*cos(a) + g*sin(a))*.078, (.013,)*3), .004)
    h = fist_of(w1 + V3(.0, .022, -.035), (.10, .55, -.75), (.35, -.45, -1), .185, 1., 1); c = w1 + V3(.012, .085, -.105); a = Block((-.44, .0, -.01), (-.12, .36, .92), .0055); a.add(limb(c + V3(0, 0, .02), (-.245, .20, .0), .0135, .010), .002); a.add(limb(c + V3(-.005, -.06, .03), c + V3(.0, .035, .025), .017), .004)
    d = Block((-.19, -.19, 1.46), (.19, .24, 2.02), .0044); features((0, .035, 1.555), .235, d, (.05, .03, 0), hair=papakha(.42, .375), beard=beard(.10, .17, seed=5, thick=.08), moustache=1.3, brow=1.05, neck=1.15, cheek=1.05, age=.6); p.clay([b.skin(40000), B.skin(18000), h.skin(6000), a.skin(1500), d.skin(36000)], k, (0, -.03, .04), tone=GOLD); return p


def saz(b, c, u, n):
    """A long-necked saz: a pear-shaped body at c, its neck along u, its face looking to n."""
    c, u, n = V3(*c), unit(u), unit(n); w = np.cross(u, n); b.add(loft([(c - u*.20, .03, .03), (c - u*.13, .115, .085), (c - u*.02, .135, .10), (c + u*.10, .095, .075), (c + u*.21, .035, .035), (c + u*.27, .020, .022)], front=n, n=2.), .01); b.cut(block(c + n*.14, (.3, .3, .085), np.stack([w, u, n], 1), .005), .006); b.add(limb(c + u*.2 + n*.03, c + u*.86 + n*.015, .017, .015), .006); b.add(loft([(c + u*.84, .020, .016), (c + u*1.0 - n*.02, .024, .013)], front=n, n=4, spots=5), .004)
    for j in range(6): q = c + u*(.86 + .024*j); b.add(limb(q - w*.045*(1 if j % 2 else 0), q + w*.045*(0 if j % 2 else 1), .006), .002)
    for j in range(3): b.add(limb(c - u*.12 + w*(.018*(j - 1)) + n*.066, c + u*.86 + w*(.008*(j - 1)) + n*.034, .0035), .001)
    b.add(limb(c - u*.10 - w*.035 + n*.06, c - u*.10 + w*.035 + n*.06, .008), .003); [b.fold([c + w*.10*e + u*.12, c + w*.12*e - u*.02 + n*.0, c + w*.09*e - u*.14], .008, .006, out=0) for e in (-1, 1)]


def alasgar():
    p = Piece('AlasgarStatue', 'Ashig Alasgar playing the saz, bronze on a rock of bronze, 2024'); k = 3.0/1.94; G = np.array((.26, .25, .25)); st.box(p, 3.2, 3.0, st.FOOT, .22, 'Granite', G, edge=.015); st.box(p, 2.9, 2.7, .21, .38, 'Granite', G*1.1, edge=.015); st.words(p, 'Aşıq Ələsgər', .115, (0, -1.36, .295), 0, tone=(1, .9, .7), wide=.95, out=.012, gap=1.15)
    R = Block((-1.05, -.85, -.05), (1.05, .95, 1.35), .022); [R.add(boulder(c, r, 120 + i, 15, .92), .05) for i, (c, r) in enumerate((((0, 0, .2), (.88, .74, .52)), ((.44, .22, .62), (.42, .46, .62)), ((-.35, .1, .25), (.5, .5, .40))))]; chiselled(R, .03, .26, 3); R.cut(block((-.30, .05, .92), (.34, .5, .30), None, .05), .06); R.cut(block((.48, .2, 1.20), (.45, .6, .22), None, .05), .06); p.clay([R.skin(26000)], 1., (0, 0, .36), tone=GOLD)
    b = Block((-.50, -.42, -.01), (.52, .52, 1.62), .0062); r = b.gather; trouser(b, (-.085, .0, .92), (-.085, .03, .50), (-.065, .0, .09), (.105, .078, .070), .016, seed=1, toe=(-.2, 1), crease=False); trouser(b, (.090, .0, .92), (.29, .22, .76), (.26, .16, .34), (.105, .086, .068), .016, seed=2, toe=(.25, 1), crease=False, shoe=False)
    for a, t in ((V3(-.065, .0, .0), V3(-.2, 1, 0)), (V3(.26, .16, .25), V3(.25, 1, 0))): t = unit(t); b.add(limb(a + V3(0, 0, .40), a + V3(0, 0, .10), .080, .062), .02); b.add(limb(a + V3(0, 0, .055), a + t*.17 + V3(0, 0, .038), .054, .040), .02); [b.fold([a + V3(.07, .0, z), a + t*.08 + V3(0, 0, z - .03), a + V3(-.07, .0, z)], .014, .012, out=0) for z in (.13, .20)]
    b.add(loft([((0, .0, .95), .160, .125), ((0, .0, 1.12), .145, .115), ((0, .01, 1.30), .185, .135), ((0, -.01, 1.43), .170, .102), ((0, -.01, 1.54), .068, .068)]), .02)
    b.add(loft([((0, -.02, 1.46), .175, .112), ((0, -.01, 1.34), .205, .148), ((0, .0, 1.14), .176, .142), ((0, .0, 1.02), .195, .165), ((.01, .02, .80), .275, .225), ((.02, .03, .54), .345, .285)], shell=.026, n=2.1, gap=lambda t: (np.interp(t, [0, .35, .5, 1], [84, 88, 86, 70]), np.interp(t, [0, .35, .5, 1], [96, 92, 94, 104]))), .008)
    r([(-.14, .04, 1.08), (-.03, .13, 1.08)], [(-.33, .02, .54), (-.05, .30, .54)], 4, (.010, .036), seed=94, wild=.8, ends=(.25, 0)); r([(.14, .04, 1.08), (.03, .13, 1.08)], [(.36, .02, .54), (.09, .30, .54)], 4, (.010, .036), seed=95, wild=.8, ends=(.25, 0)); r([(-.13, -.06, 1.08), (.13, -.06, 1.08)], [(-.30, -.20, .54), (.32, -.20, .54)], 6, (.010, .036), seed=96, wild=.8, ends=(.25, 0))
    for z in (1.085, 1.115): b.add(loft([((0, .0, z), .168, .136), ((0, .0, z + .026), .168, .136)], n=2.1, spots=4), .005)
    for e in (-1, 1): [b.add(limb((e*(.055 + .021*j), .165 - .010*j, 1.36), (e*(.055 + .021*j), .165 - .012*j, 1.30), .0085), .004) for j in range(5)]      # cartridge pockets
    b.add(loft([((0, -.005, 1.47), .080, .078), ((0, .0, 1.55), .072, .072)], n=2., spots=5), .008); r([(-.10, .12, 1.44), (.10, .12, 1.44)], [(-.09, .13, 1.15), (.09, .13, 1.15)], 4, .010, seed=97, wild=.4, ends=(.3, .2))
    c, u = V3(-.52, .20, 1.44), unit((.20, -.05, 1.)); B = Block((-.78, -.14, 1.10), (.42, .52, 2.02), .0068); g = c + u*.56 + V3(.0, -.035, 0)
    sleeve(B, (.185, -.01, 1.42), (.09, .27, 1.33), (-.30, .315, 1.455), (.084, .080, .064), .016, cuff=False, seed=5); B.add(loft([((-.13, .295, 1.405), .070, .070), ((-.31, .315, 1.455), .100, .082)], front=(0, .2, 1), n=2., spots=6, shell=.02), .015); B.fold([(-.02, .28, 1.32), (-.2, .31, 1.35), (-.31, .32, 1.37)], .022, .03, out=0); sleeve(B, (-.185, -.01, 1.42), (-.40, .04, 1.55), g + V3(.04, -.04, -.07), (.084, .074, .058), .016, cuff=False, seed=6, inner=(0, 1, 0))
    S = Block(c + V3(-.24, -.16, -.24), c + V3(.36, .20, 1.10), .0060); saz(S, c, u, (.1, 1, 0)); o = [b.skin(110000), B.skin(34000), S.skin(26000), fist_of((-.335, .315, 1.47), (-1, -.05, .05), (.0, -1, -.1), .185, .35, -1).skin(9000), fist_of(g + V3(.045, -.035, -.045), (-.35, .5, 1), (-.5, .9, .1), .175, .9, -1).skin(9000)]
    def hat(at_, b, s, R): papakha(.50, .365)(at_, b, s, R); [b.gather([at_(e*.34, .0, .68), at_(e*.12, -.46, .68)], [at_(e*.34, -.10, .2), at_(e*.12, -.44, .12)], 5, .03*s, seed=8 + e) for e in (-1, 1)]
    d = Block((-.20, -.20, 1.44), (.20, .24, 2.04), .0044); features((.01, .04, 1.55), .24, d, (.12, -.16, -.10), hair=hat, moustache=1.7, brow=1.2, nose=1.12, age=1., cheek=.9); o.append(d.skin(55000)); p.clay(o, k, (-.02, .0, .92), tone=GOLD); return p


# --- the girls --------------------------------------------------------------------------------------------------------------------------------------
def bare_arm(b, s, e, w, r=(.046, .038, .024)): s, e, w = V3(*s), V3(*e), V3(*w); b.add(limb(s, e, r[0], r[1]), .025); b.add(limb(e, e + (w - e)*.35, r[1], r[1]*.98), .02); b.add(limb(e + (w - e)*.3, w, r[1]*.98, r[2]), .02); b.add(egg(s, r[0]*1.12), .03)
def long_hair(front=True, long=.55, seed=0):
    def fn(at_, b, s, R):
        b.add(egg(at_(0, -.11, .72), V3(.365, .43, .335)*s, R), .03*s); b.add(loft([(at_(0, -.26, .75), .30*s, .20*s), (at_(0, -.33, .35), .33*s, .15*s), (at_(0, -.34, .35 - long), .27*s, .11*s)], front=R@V3(0, 1, 0), n=2.2), .05*s)
        for e in (-1, 1):
            b.gather([at_(e*.02, .27, .98), at_(e*.02, -.35, 1.05)], [at_(e*.37, .06, .30), at_(e*.12, -.48, .35 - long)], 7, .040*s, mid=[at_(e*.33, .20, .78), at_(e*.26, -.44, .72)], seed=seed + e, wild=.4, ends=(.05, .1))
            if front: [b.add(q, .05*s) for q in bend([at_(e*.05, .27, .99), at_(e*.29, .20, .80), at_(e*.375, .06, .45), at_(e*.36, -.03, .10), at_(e*.33, .00, .20 - long*.75)], (.045*s, .075*s, .085*s, .085*s, .035*s))]; [b.fold([at_(e*(.20 + .05*j), .30 - .06*j, .93), at_(e*.44, .12 - .09*j, .5), at_(e*.44, .02 - .06*j, .05)], .030*s, .045*s, ends=(.05, .2)) for j in range(3)]
    return fn


def top(b, rows, folds, neck, seed=0):
    """A shirt without sleeves: thick cloth with an edge at the waist and at the arms, creases across the front and down the back."""
    b.add(loft([(m, a + .016, d + .016) for m, a, d in rows], n=2.2), .006); lo, hi = rows[0], rows[-1]; r = b.gather
    b.add(loft([(lo[0], lo[1] + .024, lo[2] + .024), (V3(*lo[0]) + V3(0, 0, .018), lo[1] + .022, lo[2] + .022)], n=2.2, spots=4), .003); r(folds[0], folds[1], 6, .013, seed=seed, wild=.7, ends=(.3, .05)); r([(-x, -y, z) for x, y, z in folds[0]], [(-x, -y, z) for x, y, z in folds[1]], 5, .012, seed=seed + 1, wild=.7, ends=(.3, .05)); 
    if neck is None: return
    c, w = neck; b.add(loft([(c, w, w*.95), (V3(*c) + V3(0, .004, .028), w*.86, w*.82)], n=2., shell=.010, spots=5), .003); [b.fold([(e*w*.9, .02, c[2] + .005), (0, .10, c[2] - .045), (-e*w*.3, .10, c[2] - .075)], .010, .010, ends=(0, .3)) for e in (-1, 1)]


def slim_leg(b, hip, kn, an, toe, r=(.082, .056, .034), cloth=0., seed=0):
    h, k, a = V3(*hip), V3(*kn), V3(*an); t = unit(V3(*toe)); b.add(limb(h, k, r[0], r[1]), .04); m = k + (a - k)*.30; c = unit(k - h) - unit(a - k)*(unit(k - h)@unit(a - k)); c = c if np.linalg.norm(c) > .2 else V3(0, 1, 0); b.add(limb(k, m - c*.010, r[1], r[1]*1.0), .03); b.add(limb(m - c*.010, a, r[1]*.98, r[2]), .03)
    b.add(limb(a, a + t*.13 - V3(0, 0, .02), .032, .024), .02); b.add(limb(a - V3(0, 0, .02), a - t*.02 - V3(0, 0, .035), .028, .024), .015)


def bench_girl():
    p = Piece('GirlOnBench', 'Girl on a bench with lipstick and mirror, bronze, 2010', 60000); M = (1.75, 1.42, .90)
    def bar(a, b_, w, h): a, b_ = V3(*a), V3(*b_); d = unit(b_ - a); s = np.cross(d, (0, 0, 1.)); s = unit(s) if np.linalg.norm(s) > .1 else V3(1, 0, 0); u = np.cross(s, d); e = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; p.add(np.array([q + s*x*w/2 + u*y*h/2 for q in (a, b_) for x, y in e]), BARS, 'Bronze', M)
    for s in (-1, 1):      # the ends: six flat posts each, bent over into the seat
        for j in range(6): y = -.26 + .104*j; bar((s*.71, y, -.05), (s*.71, y, .455), .055, .022); [bar((s*.71, y + dy, .447), (s*.40, y + dy, .447), .012, .012) for dy in (-.018, .018)]
        bar((s*.70, .285, .44), (s*.76, .43, .92), .05, .022); [bar((s*(.60 - .035*i), .285, .44), (s*(.655 - .035*i), .42, .90), .010, .010) for i in (0, 1)]
    for j in range(7): bar((-.70, -.26 + .087*j, .43), (.70, -.26 + .087*j, .43), .045, .018)
    bar((-.77, .43, .92), (.77, .43, .92), .022, .045); bar((-.735, .36, .69), (.735, .36, .69), .018, .035); bar((-.71, -.285, .43), (.71, -.285, .43), .02, .05); bar((-.71, .285, .42), (.71, .285, .42), .02, .04)
    # she sits at the right end, turned to the left; own axes: y the way she looks
    b = Block((-.36, -.30, -.02), (.36, .80, 1.02), .0066); H = V3(0, 0, .52)
    b.add(loft([((0, -.04, .47), .145, .125), ((0, -.02, .60), .135, .110), ((0, .005, .70), .105, .085), ((0, .015, .82), .120, .095), ((0, .005, .91), .112, .072), ((0, .008, .95), .078, .056), ((0, .02, 1.00), .040, .042)]), .02); b.add(egg((0, .055, .845), (.095, .050, .055)), .05); top(b, [((0, -.01, .625), .128, .104), ((0, .005, .70), .112, .092), ((0, .015, .82), .130, .104), ((0, .008, .90), .124, .088), ((0, .008, .945), .100, .070)], ([(-.10, .08, .84), (.10, .08, .84)], [(-.11, .09, .64), (.11, .09, .64)]), ((0, .010, .955), .060), 5)
    slim_leg(b, (-.070, .0, .53), (-.050, .40, .545), (-.035, .60, .135), (-.1, .9, -.25)); slim_leg(b, (.070, .0, .53), (.055, .41, .540), (.020, .56, .10), (.05, .9, -.2))
    for e in (-1, 1): b.add(loft([((e*.066, -.04, .535), .098, .104), ((e*.064, .12, .545), .096, .094), ((e*.060, .285, .552), .088, .082)], front=(0, 0, 1), n=2.2, spots=10), .015); b.fold([(e*.13, .24, .52), (e*.06, .25, .64), (e*.0, .24, .58)], .008, .009, out=0, ends=(0, 0)); [b.fold([(e*.03, .06, .60), (e*.09, .10 + .03*j, .62), (e*.14, .09 + .05*j, .56)], .014, .012, out=0) for j in range(3)]
    b.add(loft([((0, -.015, .595), .143, .118), ((0, -.012, .622), .138, .113)], n=2.1, spots=4), .004)
    bare_arm(b, (-.136, .01, .912), (-.185, .17, .745), (-.055, .245, .935), (.042, .035, .022)); bare_arm(b, (.136, .01, .912), (.175, .22, .775), (.045, .345, .955), (.042, .035, .022))
    h1 = fist_of((-.055, .245, .938), (.45, -.35, .9), (.3, .8, .1), .135, .8, 1, most=0, step=.0038); h1.add(limb(V3(-.030, .235, 1.005), V3(.0, .175, 1.055), .0075), .002); h2 = fist_of((.045, .345, .957), (-.35, -.05, 1), (-.4, -1, .1), .135, .6, -1, step=.0038); h2.add(loft([((.005, .315, 1.03), .034, .034), ((.010, .328, 1.034), .034, .034)], front=(0, .3, 1), n=2., spots=4), .003)
    d = Block((-.15, -.19, .90), (.15, .20, 1.27), .0042); features((.0, .045, 1.005), .205, d, (.0, -.22, .0), hair=long_hair(True, .42, 6), woman=True, ears=False, age=0, brow=.7, nose=.85, lips=.95, neck=.9); at = dict(scale=1.06, at=(.33, .02, -.02), yaw=52); p.clay([b.skin(21000)], tone=dressed(lambda x, y, z: (z > .60) & (z < .962) & (abs(x) < .132 + .02*(z < .73)) & (y < .125 + .04*(abs(x) < .10)) | (z < .66) & (z > .40) & (y < .292)), **at); p.clay([h1.skin(3500), h2.skin(3500)], tone=dressed(lambda x, y, z: z > 9), **at)
    p.clay([d.skin(17000)], tone=dressed(lambda x, y, z: (z > 1.005 + .205*.86) | (z > .97) & (y < .045 + .205*.02 + .10*(abs(x) > .068))), **at); return p


BARS = st.CUBE


def turned_y(V): return np.asarray(V, float)*[1.02, -1.02, 1.02] + [0, 0, .02]      # from the clay's axes to the game's, as p.clay does


def pack_rings(R):
    """Rings of points in the clay's axes as one closed skin."""
    m, n = len(R), len(R[0]); V = np.concatenate([np.array(r) for r in R] + [np.mean(R[0], 0)[None], np.mean(R[-1], 0)[None]]); F = [(j*n + i, (j + 1)*n + i, (j + 1)*n + (i + 1) % n) for j in range(m - 1) for i in range(n)] + [(j*n + i, (j + 1)*n + (i + 1) % n, j*n + (i + 1) % n) for j in range(m - 1) for i in range(n)] + [(m*n, i, (i + 1) % n) for i in range(n)] + [(m*n + 1, (m - 1)*n + (i + 1) % n, (m - 1)*n + i) for i in range(n)]
    V, F = turned_y(V), np.array(F); v = V[F]; return (V, F) if (v[:, 0]*np.cross(v[:, 1], v[:, 2])).sum() > 0 else (V, F[:, ::-1])


def bar3(p, a, b, w):
    a, b = turned_y([a, b]); d = unit(b - a); s = unit(np.cross(d, (0, .3, 1.))); u = np.cross(s, d); V = np.array([q + s*x*w/2 + u*y*w/2 for q in (a, b) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); v = V[BARS]; p.add(V, BARS if (v[:, 0]*np.cross(v[:, 1], v[:, 2])).sum() > (V.mean(0)*np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])).sum() else BARS[:, ::-1], 'Bronze', np.array(GOLD)*.6)


def umbrella_girl():
    p = Piece('GirlWithUmbrella', 'Girl with umbrella and telephone, bronze, 2010', 60000); st.prism(p, st.circle(.42, 40), -.4, .025, 'Bronze', (.7, .7, .7), .006, soft=False)
    b = Block((-.34, -.26, -.01), (.34, .34, 1.52), .0068); trouser(b, (-.072, .0, .90), (-.085, .05, .50), (-.095, .10, .07), (.088, .060, .048), .010, seed=1, toe=(-.25, 1), crease=False, flare=1.15); trouser(b, (.072, .0, .90), (.075, .01, .50), (.070, -.04, .07), (.088, .060, .048), .010, seed=2, toe=(.2, 1), crease=False, flare=1.15)
    b.add(loft([((0, -.01, .82), .140, .108), ((0, -.005, .93), .140, .108), ((0, .0, 1.08), .108, .084), ((0, .01, 1.24), .124, .100), ((0, .0, 1.34), .114, .074), ((0, .0, 1.385), .078, .056), ((0, .0, 1.45), .042, .042)]), .02); b.add(egg((0, .050, 1.255), (.100, .052, .058)), .05); top(b, [((0, -.005, .955), .140, .110), ((0, .0, 1.08), .114, .090), ((0, .01, 1.24), .126, .106), ((0, .004, 1.295), .120, .092)], ([(-.10, .08, 1.24), (.10, .08, 1.24)], [(-.12, .1, .98), (.12, .1, .98)]), None, 7)
    b.add(loft([((0, -.005, .915), .150, .118), ((0, -.005, .945), .148, .116)], n=2.1, spots=4), .004); [b.fold([(e*.03, .11, .86), (e*.08, .11, .84 - .02*j), (e*.13, .07, .83 - .05*j)], .014, .010, out=0) for e in (-1, 1) for j in range(2)]; b.fold([(-.13, .06, 1.34), (.0, .14, 1.20), (.14, .08, 1.02)], .008, .010, ends=(0, 0))
    bare_arm(b, (-.138, .0, 1.340), (-.250, .07, 1.13), (-.135, .11, 1.36)); bare_arm(b, (.138, .0, 1.340), (.215, .08, 1.13), (.115, .20, 1.30))
    h1 = fist_of((-.132, .108, 1.368), (.25, -.35, 1), (.9, .1, 0), .155, .55, 1, step=.0040); h1.add(block((-.098, .075, 1.455), (.012, .024, .060), turn(.2, -.25, .12), .005), .003); h2 = fist_of((.112, .203, 1.305), (-.05, .15, 1), (-.7, -.7, 0), .155, 1., -1, step=.0040)
    U = Block((-.10, -.20, 1.02), (.40, .42, 2.16), .0075); g = V3(.085, .185, 1.375); ax = unit((-.04, -.72, 1.)); shaft = unit((-.02, -.44, 1.)); tip = g + shaft*.60; [U.add(q, .002) for q in bend([g - shaft*.26 + V3(-.07, .0, .045), g - shaft*.285 + V3(-.035, 0, .0), g - shaft*.24, g, tip, tip + ax*.09], (.013, .013, .013, .011, .009, .006))]
    f = unit(np.cross(ax, (0, 1, 0))); e = np.cross(ax, f); n = 48; R = []      # eight flat fields between the ribs, hollow edges, 8 mm thick
    for side in (1, -1):
        L = [(.012, .0), (.16, -.018), (.32, -.070), (.46, -.145), (.565, -.225)]; L = L if side > 0 else [(r - .004, z - .008) for r, z in L[::-1]]
        for r, z in L: R.append([tip + ax*(z + .02*(r/.56)**2*(1 - cos(8*a))*.0) + (f*cos(a) + e*sin(a))*r*(cos(pi/8)/cos((a % (tau/8)) - pi/8))/cos(pi/8)*(1 - .10*(r/.565)**3*np.sin(4*a)**2) for a in np.arange(n)*tau/n])
    q = pack_rings(R); p.add(*q, 'Bronze', np.array(GOLD)*.55)
    for i in range(8): a = i*tau/8; w = f*cos(a) + e*sin(a); bar3(p, tip - ax*.012, tip - ax*.236 + w*.560, .007); bar3(p, g + shaft*.36, tip - ax*.085 + w*.30, .006)
    d = Block((-.17, -.23, 1.32), (.17, .20, 1.74), .0044); features((0, .025, 1.455), .215, d, (-.12, -.04, -.06), hair=long_hair(True, .62, 9), woman=True, ears=False, age=0, brow=.7, nose=.88, lips=.95, neck=.9); at = dict(scale=1.02, at=(0, 0, .02)); p.clay([b.skin(20000)], tone=dressed(lambda x, y, z: (z < .97) | (z < 1.312) & (abs(x) < .134) & (y < .135)), **at); p.clay([h1.skin(3500), h2.skin(3500), U.skin(3500)], tone=dressed(lambda x, y, z: (x*0 + z) > 9), **at)
    p.clay([d.skin(19000)], tone=dressed(lambda x, y, z: (z > 1.455 + .215*.86) | (y < .025 + .215*.02 + .10*(abs(x) > .072))), **at); return p
