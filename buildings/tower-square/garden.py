"""Small things round the tower that stand on the game's own ground: kerbs of the lawns, floodlights, lamps, flower beds, the sitting stone figure, old carved stones, the board by the door, benches, bins, stands with carpets.
Lawns and trees themselves are ../maiden-tower/ground.json."""
from house import *
OX, OY = -450., -450.; q = lambda x, y: (x - OX, y - OY); G = lambda x, y: street(x, y) + 17.7
import tower_ground as ground
LAWNS = [a[4] for a in ground.AREAS if a[0] == 'lawn']
def kerb(P, skip=lambda x, y: False):
    """A low edge of pale stone round a lawn, stone by stone, down the slope of the ground."""
    P = P if m.area(P) > 0 else P[::-1]; r = np.random.default_rng(3)
    for a, b in zip(P, P[1:] + P[:1]):
        a, b = np.array(a), np.array(b); L_ = np.hypot(*(b - a)); n = max(1, round(L_/1.0)); t = (b - a)/L_
        for i in range(n):
            c = a + t*L_*(i + .5)/n
            if skip(*c): continue
            x, y = q(*c); z = G(*c); m.boxes([(x, -y, z - .06)], (L_/n - .012, .16, .36), 'HeroStone', PALE*r.uniform(.84, .98), .012, turn=-atan2(t[1], t[0]))
def flood(x, y, to):
    """A black floodlight on a short foot in the grass, looking up at the wall."""
    X, Y = q(x, y); z = G(x, y); a = atan2(to[1] - y, to[0] - x); m.boxes([(X, -Y, z + .05)], (.30, .30, .14), 'HeroIron', BLACK, .01, turn=-a); c, s = cos(a), sin(a)
    for k in (-1, 1): m.tube([(X - s*k*.20, -(Y + c*k*.20), z + .08), (X - s*k*.20, -(Y + c*k*.20), z + .34)], .012, 5, 'HeroIron', BLACK)
    V = lambda u, w, h: (X + c*u - s*w, -(Y + s*u + c*w), z + h); Q = [V(-.10, w, h) for w, h in ((-.19, .16), (.19, .16))] + [V(.02, .19, .44), V(.02, -.19, .44)]; F = [V(.06, w, h) for w, h in ((-.19, .08), (.19, .08))] + [V(.18, .19, .36), V(.18, -.19, .36)]
    quad(F, 'HeroLamp', (.85, .82, .70), (c, -s, .4)); quad(Q, 'HeroIron', BLACK, (-c, s, .2))
    for i in range(4): j = (i + 1) % 4; mid = (np.array(Q[i]) + Q[j] + F[i] + F[j])/4 - np.mean(Q + F, 0); quad([Q[i], Q[j], F[j], F[i]], 'HeroIron', BLACK, mid)
def quad(V, mat, tone, out):
    V = np.array(V, float); n = np.cross(V[1] - V[0], V[2] - V[0]); n /= np.linalg.norm(n); up_ = n@np.array(out, float) > 0; m.put(mat, V, np.tile(n if up_ else -n, (4, 1)), np.array([(0, 1, 2), (0, 2, 3)]) if up_ else np.array([(2, 1, 0), (3, 2, 0)]), np.array([(0, 0), (1, 0), (1, 1), (0, 1)])*.3, tone)
def mast(x, y, a):
    """The white pole with two floodlights on a cross bar (photograph from the garden)."""
    X, Y = q(x, y); z = G(x, y); m.turned(X, -Y, [(.10, z - .3), (.10, z + .02), (.055, z + .06), (.05, z + 4.5), (.002, z + 4.52)], 12, flat_sides=False, mat='HeroPlain', tone=WHITE*1.1); c, s = cos(a), sin(a); m.tube([(X - s*.7, -(Y + c*.7), z + 4.4), (X + s*.7, -(Y - c*.7), z + 4.4)], .03, 6, 'HeroPlain', WHITE)
    for k in (-1, 1): m.boxes([(X - s*k*.55 + c*.06, -(Y + c*k*.55 + s*.06), z + 4.58)], (.16, .42, .30), 'HeroIron', BLACK, .01, turn=-a); m.boxes([(X - s*k*.55 + c*.145, -(Y + c*k*.55 + s*.145), z + 4.58)], (.012, .36, .24), 'HeroLamp', (.85, .82, .7), 0, turn=-a)
def bed(x, y, r, tones, seed, n=2600):
    """A round bed, rings of flowers of one colour each."""
    X, Y = q(x, y); z = G(x, y); g = np.random.default_rng(seed); a, d = g.uniform(0, tau, n), r*np.sqrt(g.random(n)); N = np.stack([.5*cos_(a)*d/r, .5*sin_(a)*d/r, np.ones(n)], 1) + g.normal(0, .35, (n, 3)); N /= np.linalg.norm(N, axis=1)[:, None]; h = .26*(1 - (d/r)**2*.6)
    m.turned(X, -Y, [(r + .05, z - .3), (r + .05, z + .03), (r*.7, z + .12), (.002, z + .18)], 26, flat_sides=False, mat='HeroPlain', tone=lin('3a2c20')); P = np.stack([X + d*cos_(a), Y + d*sin_(a), z + h*g.uniform(.5, 1.1, n) + .03], 1); leaves(P, N, .055, g); k = np.minimum((d/r*len(tones)).astype(int), len(tones) - 1)
    for i, t in enumerate(tones): j = np.nonzero(k == i)[0]; leaves(P[j] + N[j]*.05, N[j], .05, g, np.array([t, t*.85]))
cos_, sin_ = np.cos, np.sin
def sitting(x, y, turn):
    """A man of stone, sitting on a rock with a hand on his knee, about 1.2 m high. A likeness, not a copy."""
    X, Y = q(x, y); z = G(x, y); c, s = cos(turn), sin(turn); V = lambda u, w, h: (X + c*u - s*w, -(Y + s*u + c*w), z + h); t = SAND*.92; m.turned(*V(-.05, 0, 0)[:2], [(.44, z - .2), (.46, z + .1), (.38, z + .34), (.30, z + .42), (.002, z + .43)], 11, flat_sides=False, mat='HeroStone', tone=GREY)
    m.turned(*V(-.05, 0, 0)[:2], [(.002, z + .36), (.21, z + .40), (.22, z + .55), (.19, z + .75), (.21, z + .92), (.12, z + 1.02), (.07, z + 1.05), (.07, z + 1.10), (.002, z + 1.11)], 14, flat_sides=False, mat='HeroStone', tone=t); h = V(.0, 0, 0); m.turned(*h[:2], [(.002, z + 1.06), (.085, z + 1.10), (.115, z + 1.20), (.105, z + 1.29), (.06, z + 1.36), (.002, z + 1.37)], 12, flat_sides=False, mat='HeroStone', tone=t)
    for k in (-1, 1): m.tube([V(-.02, k*.12, .50), V(.36, k*.17, .52), V(.40, k*.17, .30), V(.36, k*.16, .02)], .085, 8, 'HeroStone', t); m.tube([V(-.05, k*.20, .92), V(.06, k*.27, .72), V(.28, k*.19, .62)], .058, 8, 'HeroStone', t); m.boxes([V(.42, k*.16, .05)], (.24, .11, .10), 'HeroStone', t, .02, turn=-turn)
def board(x, y, turn):
    """The board in a steel frame right of the door, with a star of our own drawing."""
    X, Y = q(x, y); z = G(x, y); c, s = cos(turn), sin(turn); V = lambda u, w, h: (X + c*u - s*w, -(Y + s*u + c*w), z + h); m.boxes([V(0, 0, .10)], (.42, 1.25, .30), 'HeroIron', STEEL*2 if isinstance(STEEL, np.ndarray) else tuple(2*v for v in STEEL), .01, turn=-turn); m.boxes([V(0, 0, 1.22)], (.14, 1.16, 1.95), 'HeroIron', BLACK, .01, turn=-turn); m.boxes([V(.074, 0, 1.24)], (.008, 1.04, 1.80), 'HeroPlain', lin('3f6e8c'), 0, turn=-turn)
    for k in range(8): a = tau*k/8; m.tube([V(.082, .12*cos(a), 1.35 + .12*sin(a)), V(.082, .40*cos(a + .39), 1.35 + .40*sin(a + .39)), V(.082, .12*cos(a + tau/8), 1.35 + .12*sin(a + tau/8))], .012, 4, 'HeroPlain', WHITE)
def stand(x, y, turn, k):
    """A wooden rack with carpets, as the sellers put them out before their shops."""
    X, Y = q(x, y); z = G(x, y); c, s = cos(turn), sin(turn); V = lambda u, w, h: (X + c*u - s*w, -(Y + s*u + c*w), z + h)
    for w in (-1.3, 1.3): m.tube([V(-.35, w, 0), V(0, w, 1.75), V(.35, w, 0)], .03, 6, 'HeroWood', WOODS[0])
    m.tube([V(0, -1.4, 1.75), V(0, 1.4, 1.75)], .03, 6, 'HeroWood', WOODS[0])
    a, b = np.array([X - s*-1.2, Y + c*-1.2]), np.array([X - s*1.2, Y + c*1.2])
    with side(tuple(a), tuple(b)) as L_:
        for i in range(2): u = .62 + 1.18*i; carpet([(u - .5, .30, z + .22), (u + .5, .30, z + .22), (u + .5, .05, z + 1.74), (u - .5, .05, z + 1.74)], (k + i) % 8)
def lamp(x, y, heads=3, high=3.7): X, Y = q(x, y); lamp_post(X, Y, G(x, y), high, heads)
def build():
    paved = lambda x, y: False
    for P in LAWNS[:3]: kerb(P, lambda x, y: hypot(x + 449, y + 428) < 11 or (-436 < x < -418 and -437 < y < -431))
    T = (-449., -428.)
    for x, y in ((-458.5, -447.5), (-463.8, -452.), (-446.5, -444.6), (-436.8, -447.2), (-427.5, -438.8), (-421.5, -434.6), (-431.0, -439.2), (-441., -451.6)): flood(x, y, T)
    mast(-452.6, -452.4, 1.45); mast(-421., -443.6, 2.5)
    for x, y in ((-476.4, -449.6), (-466.8, -443.), (-486., -437.4), (-497.6, -452.2), (-455.4, -409.6), (-468.6, -399.6)): lamp(x, y)
    for x, y in ((-432.6, -416.), (-440.8, -410.2), (-419.6, -424.8), (-447.6, -376.8), (-425.6, -404.)): lamp(x, y, 1, 3.5)
    R, W_, Y_ = lin('b01f3a'), lin('d9d4c8'), lin('d6a72a'); bed(-411.2, -478.6, 4.2, [R, W_, R, lin('c2507a')], 1, 5200); bed(-458.6, -455.8, 1.3, [Y_, lin('5a3f8c'), W_], 2, 900); bed(-444.8, -449., 1.1, [W_, Y_, lin('5a3f8c')], 3, 700); bed(-423.4, -448.8, 1.2, [R, Y_], 4, 800)
    sitting(-453.2, -439.4, -1.75); board(-457.6, -437.6, -2.05)
    for x, y, r, h, k in ((-461.2, -434.2, .34, .55, 1), (-460.4, -436., .28, .4, 2), (-447.8, -438.6, .30, .5, 3)): X, Y = q(x, y); z = G(x, y); m.turned(X, -Y, [(r*1.1, z - .2), (r*1.1, z + h*.3), (r*.8, z + h*.36), (r*.75, z + h*.8), (r, z + h*.9), (r, z + h), (.002, z + h)], 12, flat_sides=False, mat='HeroCarved', tone=GREY*1.05)
    for x, y, a in ((-470.6, -444.8, .75), (-464.4, -448.6 + 5.4, -2.5), (-430.4, -449.2, -2.55), (-420.4, -455., -2.55)): bench(*q(x, y), G(x, y), a)
    for x, y in ((-472.2, -446.4), (-432., -447.8), (-462.8, -416.4)): bin_(*q(x, y), G(x, y))
    for i, (x, y, a) in enumerate(((-492.6, -455.4, 2.2), (-503.4, -457.4, -.6), (-486.6, -451.6, 2.1))): stand(x, y, a, 2*i)
def hull():
    H = m.hull_prism
    def post(x, y, r, h): X, Y = q(x, y); z = G(x, y); H([(X + r*cos(tau*i/6), Y + r*sin(tau*i/6)) for i in range(6)], z - 1., z + h)
    for x, y in ((-476.4, -449.6), (-466.8, -443.), (-486., -437.4), (-497.6, -452.2), (-455.4, -409.6), (-468.6, -399.6), (-432.6, -416.), (-440.8, -410.2), (-419.6, -424.8), (-447.6, -376.8), (-425.6, -404.), (-452.6, -452.4), (-421., -443.6)): post(x, y, .3, 3.6)
    post(-453.2, -439.4, .5, 1.3); post(-457.6, -437.6, .6, 2.2)
    for x, y in ((-492.6, -455.4), (-503.4, -457.4), (-486.6, -451.6)): post(x, y, 1.2, 1.8)
    for x, y in ((-411.2, -478.6),): post(x, y, 4.2, .2)
