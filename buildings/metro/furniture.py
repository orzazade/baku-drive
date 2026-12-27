"""Things that stand or hang in every station. The pivot is the middle of the foot (of the back edge for what hangs on a wall: y = 0 is the wall); the front looks to -y."""
import numpy as np
from math import cos, sin, tau, pi
from core import Part, lin, turn, circle, rounded
from posters import uv

STEEL, GREYBOX, BLACK = 'c4c7c9', 'd4d7d8', '1c1d1f'
ONE = (0, 0, 1, 1)


def pic(p, k, x0, x1, z0, z1, y, mat='Print'): u = uv(k); p.poly(mat, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])])
def framed(p, k, w, h, z, deep=.05, rim=.035, metal=STEEL):
    """A picture in a metal frame on a wall."""
    x, d = w/2, deep; p.box('Metal', (-x - rim, -d, z), (x + rim, 0, z + rim), metal); p.box('Metal', (-x - rim, -d, z + h + rim), (x + rim, 0, z + h + 2*rim), metal); [p.box('Metal', (min(s*x, s*(x + rim)), -d, z + rim), (max(s*x, s*(x + rim)), 0, z + h + rim), metal, skip='zZ') for s in (-1, 1)]; pic(p, k, -x, x, z + rim, z + h + rim, -d + .015)


def turnstile(name='Turnstile', way='', other=''):
    go = -1 if name == 'Turnstile' else 1
    p = Part(name, 'One gate of the row' + way + ': grey case 1.4 m long, card reader, two glass leaves that slide into it. The way through runs along y, right of the case; the next one stands 0.90 m on' + other, seed=51, limit=3000); w = .13
    p.prism('Paint', [(-.70, .10), (.70, .10), (.70, .86), (.62, .98), (-.62, .98), (-.70, .86)], -w, w, 'x', 'dfe2e4'); p.box('Metal', (-w - .006, -.66, 0), (w + .006, .66, .10), '6d7073', skip='z'); p.box('Metal', (-w - .004, -.60, .975), (w + .004, .60, .990), STEEL)
    for s in (-1, 1): p.box('Paint', (-.085, s*.46 - .09, .985), (.085, s*.46 + .09, 1.005), BLACK); p.box('Print', (-.05, s*.46 - .05, 1.004), (.05, s*.46 + .05, 1.010), faces={'Z': (uv('arrow'), None, None)}); y = sorted((s*.700, s*.712)); u = uv('arrow' if s == go else 'cross'); p.box('Print', (-.055, y[0], .66), (.055, y[1], .77), faces={'y' if s < 0 else 'Y': (u, None, None)})
    for k in (0, 1): x = w if k == 0 else .90 - w; q = sorted((x - .01, x + (1 if k == 0 else -1)*.30)); p.box('Glass', (q[0], -.006, .30), (q[1], .006, 1.18)); p.box('Paint', (q[0] - .002, -.0072, 1.14), (q[1] + .002, .0072, 1.182), 'c8302c')
    p.box('Metal', (-.02, -.03, .985), (.02, .03, 1.20), STEEL); p.hits_box((-w, -.7, 0), (w, .7, 1.)); p.hits_box((w, -.05, .3), (.90 - w, .05, 1.18)); p.more.update(step=.90, leaf='closed; the game may hide the second box while the gate is open'); return p


def turnstile_back(): return turnstile('TurnstileBack', ' for those who come the other way', '. The same case as Turnstile, green arrow on the far side')


def turnstile_end():
    p = Part('TurnstileEnd', 'The last case of a row, without leaves, and a glass fence of 1.2 m to its right', seed=52, limit=3000); w = .13; p.prism('Paint', [(-.70, .10), (.70, .10), (.70, .86), (.62, .98), (-.62, .98), (-.70, .86)], -w, w, 'x', 'dfe2e4'); p.box('Metal', (-w - .006, -.66, 0), (w + .006, .66, .10), '6d7073', skip='z'); p.box('Metal', (-w - .004, -.60, .975), (w + .004, .60, .990), STEEL)
    for x in (.16, 1.30): p.rod('Metal', [(x, 0, 0), (x, 0, 1.15)], .021, 10, STEEL)
    p.rod('Metal', [(.13, 0, 1.13), (1.33, 0, 1.13)], .021, 10, STEEL); p.box('Glass', (.19, -.005, .12), (1.27, .005, 1.08)); [p.box('Metal', (x - .02, -.014, z), (x + .02, .014, z + .05), STEEL) for x in (.19, 1.27) for z in (.2, .9)]; p.hits_box((-w, -.7, 0), (w, .7, 1.)); p.hits_box((w, -.05, 0), (1.33, .05, 1.15)); return p


def fence():
    p = Part('GlassFence', 'Glass fence between a row of gates and a wall, 1.86 m along x', seed=69, limit=600); p.length = 1.86; X = (.03, .93, 1.83)
    for x in X: p.rod('Metal', [(x, 0, 0), (x, 0, 1.15)], .021, 10, STEEL)
    p.rod('Metal', [(.0, 0, 1.13), (1.86, 0, 1.13)], .021, 10, STEEL)
    for a, b in zip(X[:-1], X[1:]): p.box('Glass', (a + .03, -.005, .12), (b - .03, .005, 1.08)); [p.box('Metal', (x - .02, -.014, z), (x + .02, .014, z + .05), STEEL) for x in (a + .03, b - .03) for z in (.2, .9)]
    p.hits_box((0, -.04, 0), (1.86, .04, 1.15)); return p


def cash_desk():
    p = Part('CashDesk', 'Cash desk with two windows, lit inside, 3.4 m wide and 1.3 m deep; its back stands against a wall', seed=53, limit=6000); W, D, H = 1.7, 1.3, 2.75
    p.box('Marble', (-W, -D, 0), (W, -D + .12, 1.02), 'f1e9de'); p.box('Granite', (-W - .03, -D - .16, 1.02), (W + .03, -D + .25, 1.06), '3d4144'); p.box('Granite', (-W - .012, -D - .012, 0), (W + .012, -D + .10, .14), '3d4144', skip='z')
    for s in (-1, 1): q = sorted((s*W, s*(W - .10))); p.box('Marble', (q[0], -D + .12, 0), (q[1], 0, H), 'f1e9de'); 
    p.box('Paint', (-W - .004, -D - .004, 2.25), (W + .004, -.001, H + .004), 'eef0f1'); p.box('Paint', (-W + .1, -.02, 0), (W - .1, 0, 2.25), 'cfd6d8'); p.box('Lamp', (-1.2, -.80, 2.225), (1.2, -.55, 2.251), skip='Z'); p.light((0, -.67, 2.20), (2.3, .22), 1800, 4500); p.box('Paint', (-W + .1, -D + .12, 0), (W - .1, -.02, .05), '6a6460')
    for x in (-W + .03, 0, W - .03): p.box('Metal', (x - .03, -D + .03, 1.06), (x + .03, -D + .09, 2.25), STEEL)
    for a, b in ((-W + .06, -.03), (.03, W - .06)): m = (a + b)/2; p.box('Glass', (a, -D + .054, 1.20), (b, -D + .066, 2.25)); p.box('Metal', (a, -D + .045, 1.17), (b, -D + .075, 1.20), STEEL); p.box('Metal', (m - .22, -D - .10, 1.058), (m + .22, -D + .20, 1.068), 'a9acae'); p.box('Paint', (m + .26, -D + .30, 1.06), (m + .58, -D + .34, 1.34), BLACK); p.box('Paint', (m - .5, -.55, .40), (m, -.10, .48), '2f4a6a'); p.box('Paint', (m - .5, -.14, .48), (m, -.08, .98), '2f4a6a'); p.rod('Metal', [(m - .25, -.32, .05), (m - .25, -.32, .40)], .025, 8, '55585b')
    p.box('Paint', (-W + .1, -D + .25, .74), (W - .1, -D + .75, .78), '9a7a55'); u = uv('cash'); p.box('Print', (-.36, -D - .02, 2.36), (.36, -D + .021, 2.64), faces={'y': (u, None, None)}); p.hits_box((-W, -D, 0), (W, 0, H)); return p


def machine():
    p = Part('TicketMachine', 'Machine that loads the travel card: grey case, screen, slots', seed=54, limit=800); p.box('Paint', (-.40, -.55, .06), (.40, 0, 1.86), GREYBOX, .02); p.box('Paint', (-.38, -.50, 0), (.38, 0, .06), BLACK, skip='zZ'); pic(p, 'machine', -.33, .33, .80, 1.72, -.5535); p.box('Metal', (-.36, -.62, .74), (.36, -.55, .78), STEEL, skip='Y'); p.box('Lamp', (-.36, -.56, 1.80), (.36, -.548, 1.83), skip='Y'); p.light((0, -.60, 1.80), (.7, .04), 250, 5000, look=[0., -.6, -.8]); p.hits_box((-.4, -.55, 0), (.4, 0, 1.86)); return p


def clock():
    p = Part('TunnelClock', 'Clock over the tunnel: the time and how long ago the last train left. Hangs on the end wall; y = 0 is the wall, z = 0 its lower edge', seed=55, limit=400); p.box('Paint', (-.95, -.14, 0), (.95, -.02, .40), BLACK, .012); [p.box('Metal', (x - .04, -.02, .05), (x + .04, 0, .35), '55585b', skip='y') for x in (-.6, .6)]; pic(p, 'clock', -.90, .90, .03, .37, -.1425); p.more['shines'] = 'the figures are printed; the game may write its own over 1.80 x 0.34 m at y = -0.143'; return p


def bench():
    p = Part('Bench', 'Bench of dark boards on steel legs, 2.0 m', seed=56, limit=1500)
    for i in range(4): p.box('Paint', (-1., -.42 + i*.105, .43), (1., -.42 + i*.105 + .09, .465), '6d4a30', .006)
    for i in range(2): p.box('Paint', (-1., -.005 + i*.022, .56 + i*.13), (1., .022 + i*.022, .66 + i*.13), '6d4a30', .006)
    for x in (-.8, .8): p.rod('Metal', [(x, -.38, 0), (x, -.38, .42), (x, 0, .42), (x, .055, .84)], .018, 8, STEEL); p.rod('Metal', [(x, .0, .42), (x, .02, 0)], .018, 8, STEEL)
    p.hits_box((-1., -.42, 0), (1., .06, .47)); return p


def sign(name, k, w, h, what, hang=True):
    p = Part(name, what, seed=57, limit=400); d = .05; p.box('Metal', (-w/2, -d, 0), (w/2, d, h), STEEL); pic(p, k, -w/2 + .015, w/2 - .015, .015, h - .015, -d - .002); p.box('Paint', (-w/2 + .015, d, .015), (w/2 - .015, d + .002, h - .015), '3c4f63', skip='y')
    if hang: [p.rod('Metal', [(x, 0, h), (x, 0, h + .75)], .010, 6, STEEL) for x in (-w/2 + .2, w/2 - .2)]
    return p


def exit_sign(): return sign('SignExit', 'exit', 1.9, .36, 'Hanging sign: way out to the city, plain at the back. z = 0 is its lower edge')
def trains_sign(): return sign('SignTrains', 'trains', 2.3, .43, 'Hanging sign: which way the trains go, plain at the back. z = 0 is its lower edge')
def name_sign():
    p = Part('NizamiName', 'Name of the station for the wall behind the track, 1.7 m of standing letters', seed=58, limit=6000); p.writing('NİZAMİ', (0, 0, 0), .34, 'Metal', 'c9a25a', .035); return p
def line_map():
    p = Part('LineMap', 'Map of the lines in a frame, 2.0 m wide, for a wall. z = 0 is its lower edge', seed=59, limit=200); framed(p, 'map', 2.0, .647, 0); return p
def ad(k, w, h, name): 
    p = Part(name, 'Picture in a frame for a wall: advertises something that does not exist. z = 0 is its lower edge', seed=60, limit=200); framed(p, k, w, h, 0); return p
def screen():
    p = Part('InfoScreen', 'Screen that hangs from the ceiling, 1.5 m wide: next trains. z = 0 is its lower edge', seed=61, limit=400); p.box('Paint', (-.78, -.06, 0), (.78, .03, .90), BLACK, .01); pic(p, 'screen', -.75, .75, .03, .872, -.0625); [p.rod('Metal', [(x, 0, .85), (x, 0, 1.45)], .014, 8, '55585b') for x in (-.35, .35)]; p.light((0, -.10, .45), (1.4, .8), 350, 7000, look=[0., -1., 0.]); return p


def bin_():
    p = Part('Bin', 'Steel bin for paper, 80 cm', seed=62, limit=600); p.lathe('Metal', [(0, .02), (.16, .02), (.17, .05), (.17, .62), (.0, .62)], 18, 'b4b8ba'); p.lathe('Metal', [(0, .70), (.175, .70), (.18, .72), (.14, .79), (0, .81)], 18, '8f9396'); [p.rod('Metal', [(.15*cos(a), .15*sin(a), .60), (.15*cos(a), .15*sin(a), .72)], .010, 6, '8f9396') for a in np.arange(4)/4*tau + .4]; p.hits_box((-.17, -.17, 0), (.17, .17, .81)); return p


def staff_door():
    p = Part('StaffDoor', 'Door for staff, 0.80 by 2.05 m with its frame, set on a wall', seed=63, limit=800); w, h = .405, 2.08
    for s in (-1, 1): q = sorted((s*w, s*(w + .06))); p.box('Paint', (q[0], -.035, 0), (q[1], 0, h + .06), 'a9a89f', skip='zY')
    p.box('Paint', (-w, -.035, h), (w, 0, h + .06), 'a9a89f', skip='xXY'); p.box('Paint', (-w, -.018, .01), (w, 0, h), 'b5b4aa', skip='Y'); p.box('Paint', (-w, -.0185, 0), (w, 0, .012), '45474a', skip='zY'); p.box('Metal', (w - .11, -.026, .96), (w - .06, -.018, 1.14), STEEL, skip='Y'); p.rod('Metal', [(w - .085, -.02, 1.06), (w - .085, -.065, 1.06), (w - .20, -.065, 1.06)], .010, 8, STEEL); p.poly('Print', [(-.14, -.0195, 1.52), (.14, -.0195, 1.52), (.14, -.0195, 1.64), (-.14, -.0195, 1.64)], [(uv('staff')[a], uv('staff')[b]) for a, b in ((0, 1), (2, 1), (2, 3), (0, 3))]); [p.box('Metal', (-w - .012, -.040, z), (-w + .012, -.018, z + .10), STEEL, skip='Y') for z in (.25, 1.0, 1.75)]; p.hits_box((-w, -.04, 0), (w, 0, h)); return p


def booth():
    p = Part('EscalatorBooth', 'Glass booth of the attendant at the foot of the escalators', seed=64, limit=1500); w, d, h = .42, .55, 2.15
    for x in (-w, w):
        for y in (-d, d): p.box('Paint', (x - .035, y - .035, 0), (x + .035, y + .035, h), 'eceeef')
    for y in (-d, d): p.box('Paint', (-w + .035, y - .02, 0), (w - .035, y + .02, 1.02), 'dfe2e4'); p.box('Paint', (-w + .035, y - .03, h - .10), (w - .035, y + .03, h), 'eceeef'); p.box('Glass', (-w + .035, y - .004, 1.02), (w - .035, y + .004, h - .10))
    for x in (-w, w): p.box('Metal', (x - .02, -d + .035, 0), (x + .02, d - .035, 1.02), 'a9adb0'); p.box('Paint', (x - .03, -d + .035, h - .10), (x + .03, d - .035, h), 'eceeef'); p.box('Glass', (x - .004, -d + .035, 1.02), (x + .004, d - .035, h - .10))
    p.box('Paint', (-w - .03, -d - .03, h), (w + .03, d + .03, h + .03), 'eceeef'); p.box('Paint', (-w + .04, -d + .04, .80), (w - .04, -d + .34, .84), '9a7a55'); p.box('Paint', (-.2, .0, .44), (.2, .40, .50), '2b2c30'); p.box('Paint', (-.2, .36, .50), (.2, .42, .95), '2b2c30'); p.rod('Metal', [(0, .2, 0), (0, .2, .44)], .03, 8, '55585b'); p.box('Paint', (-.22, -d + .08, .84), (.10, -d + .12, 1.08), BLACK); p.hits_box((-w, -d, 0), (w, d, h)); return p


def barrier():
    p = Part('Barrier', 'Rail of steel tube in front of the escalators, 1.1 m', seed=65, limit=900); r = .022; p.rod('Metal', [(-.55, 0, 0), (-.55, 0, .94), (-.50, 0, 1.0), (.50, 0, 1.0), (.55, 0, .94), (.55, 0, 0)], r, 10, STEEL); p.rod('Metal', [(-.55, 0, .52), (.55, 0, .52)], r*.8, 8, STEEL)
    for x in (-.55, .55):
        with p.at(turn(at=(x, 0, 0))): p.lathe('Metal', [(.055, 0), (.055, .02), (.024, .035)], 12, STEEL)
    p.hits_box((-.57, -.03, 0), (.57, .03, 1.02)); return p


def post():
    p = Part('QueuePost', 'Single steel post with a round foot', seed=66, limit=400); p.lathe('Metal', [(.17, 0), (.17, .02), (.05, .05), (.024, .07), (.024, 1.0), (.034, 1.01), (.034, 1.05), (0, 1.055)], 16, STEEL); p.hits_box((-.05, -.05, 0), (.05, .05, 1.05)); return p


def camera():
    p = Part('Camera', 'Camera on a bracket for a wall, looks to -y. z = 0 is the middle of its plate', seed=67, limit=400); p.box('Paint', (-.05, -.015, -.06), (.05, 0, .06), 'e4e6e6', skip='Y'); p.rod('Paint', [(0, -.01, 0), (0, -.10, 0), (0, -.13, .06)], .016, 8, 'e4e6e6')
    with p.at(turn(x=12, at=(0, -.14, .10))): p.box('Paint', (-.045, -.20, -.035), (.045, .10, .045), 'e4e6e6', .008); p.box('Paint', (-.035, -.206, -.025), (.035, -.199, .035), BLACK)
    return p


def sos():
    p = Part('SosPost', 'Red and white post with a button for help, 1.9 m', seed=68, limit=400); p.box('Paint', (-.17, -.12, 0), (.17, .12, 1.45), 'e9ebeb', .012, skip='Z'); p.box('Paint', (-.17, -.12, 1.45), (.17, .12, 1.92), 'c02228', .012); pic(p, 'sos', -.14, .14, 1.50, 1.87, -.1225); p.box('Paint', (-.19, -.14, 0), (.19, .14, .10), 'c02228', skip='z'); p.box('Metal', (-.07, -.128, 1.05), (.07, -.119, 1.30), STEEL, skip='Y'); p.hits_box((-.17, -.12, 0), (.17, .12, 1.92)); return p


PIECES = {'Turnstile': turnstile, 'TurnstileBack': turnstile_back, 'TurnstileEnd': turnstile_end, 'GlassFence': fence, 'CashDesk': cash_desk, 'TicketMachine': machine, 'TunnelClock': clock, 'Bench': bench, 'SignExit': exit_sign, 'SignTrains': trains_sign, 'LineMap': line_map, 'AdTea': lambda: ad('ad1', 2.4, 1.2, 'AdTea'), 'AdSea': lambda: ad('ad2', 2.4, 1.2, 'AdSea'), 'AdBooks': lambda: ad('ad3', 2.4, 1.2, 'AdBooks'), 'AdCity': lambda: ad('ad4', 1.2, 1.71, 'AdCity'), 'AdFruit': lambda: ad('ad5', 1.2, 1.85, 'AdFruit'), 'InfoScreen': screen, 'Bin': bin_, 'StaffDoor': staff_door, 'EscalatorBooth': booth, 'Barrier': barrier, 'QueuePost': post, 'Camera': camera, 'SosPost': sos, 'NizamiName': name_sign}
