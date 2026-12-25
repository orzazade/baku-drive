"""The pole of 2024 with its head, the marble foot with gold reliefs, the flag, the light masts."""
import bpy
import numpy as np
from math import cos, sin, pi, tau, radians, hypot
import shape as S
import mason, glb
import curtain as cw
from curtain import unit, strip, plate, lay
from square import rod, UP, WHITE, STEEL, DARK, STEP, truss, floor

quads = mason.quads; X0, Y0 = S.POLE; GOLD = (.83, .52, .13); MARBLE = (.98, .98, .97)
polar = lambda r, a, z: np.array([X0 + r*cos(a), Y0 + r*sin(a), z])


def turned(prof, mat, tone, n=48, size=6.):
    """A round body about the pole: (radius, height), upwards."""
    a = tau*np.arange(n + 1)/n; m = len(prof); r, z = np.array(prof, float).T; V = np.stack([np.stack([X0 + ri*np.cos(a), Y0 + ri*np.sin(a), np.full(n + 1, zi)], 1) for ri, zi in prof]); F, N, UV, C = [], [], [], []; Q = []
    for i in range(m - 1):
        dr, dz = r[i + 1] - r[i], z[i + 1] - z[i]; g = np.stack([dz*np.cos(a), dz*np.sin(a), np.full(n + 1, -dr)], 1)/max(hypot(dr, dz), 1e-9); q = np.stack([V[i, :-1], V[i, 1:], V[i + 1, 1:], V[i + 1, :-1]], 1); g = np.stack([g[:-1], g[1:], g[1:], g[:-1]], 1); Q.append(q); N.append(g); u = a*max(1, round(tau*r.max()/size))/tau; UV.append(np.stack([np.stack([u[:-1], u[1:], u[1:], u[:-1]], 1), np.broadcast_to(np.array([z[i], z[i], z[i + 1], z[i + 1]])/size, (n, 4))], 2))
    Q, N, UV = [np.concatenate(x) for x in (Q, N, UV)]; k = np.linalg.norm(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]), axis=1) > 1e-6; Q, N, UV = Q[k], N[k], UV[k]; F = quads(len(Q)); P = Q.reshape(-1, 3); w = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1); lay(mat, P, N.reshape(-1, 3), F[w > 1e-7], UV.reshape(-1, 2), tone)


def thick(h): return (S.FOOT_D + (S.TOP_D - S.FOOT_D)*h/191.)/2


def pole():
    """Nine cones of steel, a ring where two meet, three thin fins that wind round the upper half against the wind, the turning head with its rail and aerial."""
    b = S.PLINTH; H = np.linspace(0, 191., 10); prof = []
    for i in range(9): prof += [(thick(h) + .012*(1 - (h - H[i])/(H[i + 1] - H[i])) if i else thick(h), b + h - (.6 if h == 0 else 0)) for h in (H[i], H[i] + .35, *np.linspace(H[i] + 2.5, H[i + 1] - 2.5, 5), H[i + 1] - .35, H[i + 1])]          # rows close to the rings, so that their shade stays there
    turned(prof, 'Paint', WHITE, 48)
    for h in H[1:-1]: r = thick(h); turned([(r - .05, b + h - .16), (r + .05, b + h - .13), (r + .05, b + h + .13), (r - .05, b + h + .16)], 'Paint', np.array(WHITE)*.93, 48)
    turned([(thick(0) - .1, b - .05), (thick(0) + .55, b + .02), (thick(0) + .55, b + .22), (thick(0) - .05, b + .30)], 'Paint', np.array(WHITE)*.8, 48)
    for i in range(24): a = tau*(i + .5)/24; p = polar(thick(0) + .32, a, 0); strip([p + UP*(b + .2), p + UP*(b + .42)], [[cos(a), sin(a), 0]]*2, [[-sin(a), cos(a), 0]]*2, ((-.07, .07), (-.07, .07)), mat='Steel', tone=STEEL)
    h0, h1, pitch = 86., 145.5, 17.5; n = 200; h = np.linspace(h0, h1, n)
    for k in range(3):
        a = tau*(k/3 + (h - h0)/pitch); r = thick(h); c, s = np.cos(a), np.sin(a); P = np.stack([X0 + r*c, Y0 + r*s, b + h], 1); d = unit(np.gradient(P, axis=0)); o = np.stack([c, s, 0*c], 1); e = np.cross(d, o); strip(P, o, e, ((-.05, .30), (-.035, .035)), mat='Paint', tone=np.array(WHITE)*.95)
    r = thick(191.); t = b + 191.
    turned([(r - .05, t - .7), (r + .28, t - .5), (r + .28, t - .1), (r - .05, t + .05)], 'Steel', STEEL, 32); turned([(.002, t - .05), (r + .34, t - .05), (r + .34, t + 1.55), (r + .10, t + 1.72), (.002, t + 1.80)], 'Paint', np.array(WHITE)*.97, 32)
    for i in range(10): a = tau*i/10; rod(polar(r + .25, a, t + 1.5), polar(r + .25, a, t + 2.55), .05, 'Paint', WHITE)
    for z in (2.05, 2.55): turned([(r + .22, t + z - .03), (r + .28, t + z - .03), (r + .28, t + z + .03), (r + .22, t + z + .03), (r + .22, t + z - .03)], 'Paint', WHITE, 32)
    rod(polar(0, 0, t + 1.7), polar(0, 0, b + S.MAST), .10, 'Steel', STEEL); strip([polar(.55, 0, t + 1.75), polar(.55, 0, t + 2.3)], [[1, 0, 0]]*2, [[0, 1, 0]]*2, ((-.18, .18), (-.18, .18)), mat='Light', tone=(.7, .12, .08))


# --- the marble foot -----------------------------------------------------------------------------------------------------------------------------
WIDE, TOP = 23., 10.2          # from the middle to the middle of a side: at the foot, on top


def face_frame(deg):
    """A leaning face: (u, w, d) -> place; u level to the right for the viewer, w up along the face from its foot, d out of it."""
    a = radians(deg); o, e = np.array([cos(a), sin(a), 0]), np.array([-sin(a), cos(a), 0]); f, t = np.array([X0, Y0, 0]) + o*WIDE + UP*S.DECK, np.array([X0, Y0, 0]) + o*TOP + UP*S.PLINTH; L = np.linalg.norm(t - f); w = (t - f)/L; n = np.cross(e, w); return (lambda u_, w_, d_=0.: f + np.multiply.outer(u_, e) + np.multiply.outer(w_, w) + np.multiply.outer(d_, n)), e, w, n, L


def relief(outline, fr, d0, d1, mat='Gold', tone=GOLD, top_scale=1., mid=None):
    """A flat raised shape on a face: any outline (u, w)."""
    at, e, w, n, _ = fr; q = np.array(outline, float); A = np.sum(q[:, 0]*np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1)*q[:, 1]); q = q if A > 0 else q[::-1]; m = q.mean(0) if mid is None else np.array(mid); s = m + (q - m)*top_scale; low = at(q[:, 0], q[:, 1], np.full(len(q), d0)); up = at(s[:, 0], s[:, 1], np.full(len(q), d1))
    from mathutils.geometry import tessellate_polygon
    F = np.array(tessellate_polygon([[(x, y, 0.) for x, y in s]])); a, b, c = s[F[:, 0]], s[F[:, 1]], s[F[:, 2]]; k = (b[:, 0] - a[:, 0])*(c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1])*(c[:, 0] - a[:, 0]); F[k < 0] = F[k < 0][:, ::-1]; F = F[np.abs(k) > 1e-7]; lay(mat, up, np.tile(n, (len(q), 1)), F, np.zeros((len(q), 2)), tone)
    j = np.roll(np.arange(len(q)), -1); Q = np.stack([low, low[j], up[j], up], 1); g = unit(np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0])); lay(mat, Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(len(Q)), np.zeros((len(Q)*4, 2)), np.array(tone)*.92)


def text(words, fr, u, w, high, d=.06, align='CENTER', wide=None):
    """Raised gold letters on a face, from the letter shapes that come with Blender (Inter, Open Font Licence)."""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = words; cu.size = high/.727; cu.align_x = align; cu.resolution_u = 1; cu.extrude = d/2; cu.space_character = 1.08; ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob); me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
    V = np.array([v.co[:] for v in me.vertices]); F = np.array([t.vertices[:] for t in me.loop_triangles]); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); at, e, w_, n, _ = fr; g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); L = np.linalg.norm(g, axis=1); keep = (L > 1e-9) & (g[:, 2] > -.9*L); F, g = F[keep], unit(g[keep]); k = 1. if wide is None else wide/np.ptp(V[:, 0])
    P = V[F].reshape(-1, 3); G = np.repeat(g, 3, 0); Q = at(u + P[:, 0]*k, w + P[:, 1], P[:, 2] + d/2 + .004); lay('Gold', Q, unit(G[:, :1]*e + G[:, 1:2]*w_ + G[:, 2:]*n), np.arange(len(P)).reshape(-1, 3), np.zeros((len(P), 2)), GOLD)


def bar(pts, fr, wide, d, shut=False):
    """A raised gold line along points (u, w)."""
    at, e, w, n, _ = fr; q = np.array(pts, float); q = np.concatenate([q, q[:1]]) if shut else q; t = np.gradient(q, axis=0); t[[0, -1]] = q[1] - q[-2] if shut else t[[0, -1]]; t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); P = at(q[:, 0], q[:, 1], np.zeros(len(q))); s = np.multiply.outer(-t[:, 1], e) + np.multiply.outer(t[:, 0], w); strip(P, s, [n]*len(q), ((-wide/2, wide/2), (-.03, d)), mat='Gold', tone=GOLD, caps=not shut)


# the outline of the country, longitude and latitude, read off an atlas by eye; it is 11 m wide on the face
LAND = [(45.02, 41.03), (45.22, 41.20), (45.00, 41.30), (45.33, 41.45), (45.70, 41.34), (46.05, 41.28), (46.30, 41.18), (46.58, 41.08), (46.66, 41.14), (46.32, 41.50), (46.20, 41.72), (46.45, 41.89), (46.75, 41.83), (47.05, 41.55), (47.28, 41.31), (47.60, 41.21), (47.90, 41.22), (48.25, 41.50), (48.58, 41.84), (48.85, 41.60), (49.12, 41.25),
        (49.25, 41.00), (49.55, 40.72), (49.80, 40.62), (50.10, 40.58), (50.36, 40.40), (50.10, 40.32), (49.85, 40.28), (49.55, 40.18), (49.42, 39.95), (49.40, 39.65), (49.36, 39.38), (49.18, 39.10), (49.02, 39.20), (48.92, 38.92), (48.88, 38.44), (48.62, 38.40), (48.30, 38.62), (48.02, 38.84), (48.30, 39.02), (48.12, 39.27), (48.34, 39.40), (47.95, 39.70), (47.50, 39.48), (47.05, 39.20), (46.55, 38.88), (46.48, 39.15), (46.40, 39.38), (46.55, 39.55), (46.20, 39.62), (45.95, 39.78), (45.78, 39.95), (45.97, 40.22), (45.60, 40.38), (45.42, 40.52), (45.55, 40.78), (45.20, 40.98)]
WEST = [(44.78, 39.70), (45.02, 39.74), (45.28, 39.60), (45.60, 39.56), (45.80, 39.55), (45.82, 39.40), (46.00, 39.20), (46.17, 38.92), (46.00, 38.85), (45.46, 38.88), (45.32, 39.05), (45.10, 39.25), (44.95, 39.50)]
TOWNS = {'Bakı': (49.75, 40.36), 'Gəncə': (46.36, 40.66), 'Şəki': (47.17, 41.16), 'Quba': (48.45, 41.34), 'Naxçıvan': (45.45, 39.28), 'Lənkəran': (48.72, 38.72), 'Şuşa': (46.75, 39.74), 'Ağdam': (47.0, 39.98), 'Şamaxı': (48.55, 40.62), 'Mingəçevir': (47.05, 40.76), 'Zaqatala': (46.62, 41.60), 'Qəbələ': (47.80, 40.96), 'Salyan': (48.95, 39.62), 'Kürdəmir': (48.15, 40.32), 'Bərdə': (47.15, 40.36),
         'Qazax': (45.45, 41.08), 'Astara': (48.72, 38.50), 'Füzuli': (47.25, 39.62), 'İmişli': (48.0, 39.88), 'Göyçay': (47.72, 40.62), 'Siyəzən': (49.0, 41.05), 'Tovuz': (45.70, 40.96)}
HYMN = ['Azərbaycan, Azərbaycan!', 'Ey qəhrəman övladın şanlı Vətəni!', 'Səndən ötrü can verməyə cümlə hazırız!', 'Səndən ötrü qan tökməyə cümlə qadiriz!', 'Üçrəngli bayrağınla məsud yaşa!', '', 'Minlərlə can qurban oldu,', 'Sinən hərbə meydan oldu!', 'Hüququndan keçən əsgər,', 'Hərə bir qəhrəman oldu!', '', 'Sən olasan gülüstan,', 'Sənə hər an can qurban!',
        'Sənə min bir məhəbbət', 'Sinəmdə tutmuş məkan!', '', 'Namusunu hifz etməyə,', 'Bayrağını yüksəltməyə', 'Cümlə gənclər müştaqdır!', 'Şanlı Vətən! Şanlı Vətən!', 'Azərbaycan! Azərbaycan!']


def arms(fr):
    """The coat of arms: a round shield, the eight-pointed star, the flame, oak leaves on the left and wheat on the right."""
    c = np.array([0, fr[4]*.53]); disc = lambda r, n=64: c + r*np.stack([np.cos(tau*np.arange(n)/n), np.sin(tau*np.arange(n)/n)], 1); relief(disc(4.6), fr, -.05, .30, top_scale=.99); r = disc(4.36)
    q = disc(1.); ring = lambda r_, w, d: bar(disc(r_), fr, w, d, True); ring(4.36, .42, .46); ring(3.2, .16, .38); ring(2.55, .14, .38); star = lambda R, k: [c + (R if i % 2 == 0 else R*k)*np.array([sin(tau*i/16), cos(tau*i/16)]) for i in range(16)]; relief(star(4.02, .72), fr, .25, .46, tone=np.array(GOLD)*.9, top_scale=.98, mid=c); relief(star(3.35, .70), fr, .40, .66, top_scale=.96, mid=c)
    flame = [(0, -1.0), (.55, -.92), (.95, -.55), (.98, -.05), (.72, .42), (.70, .02), (.52, -.12), (.52, .45), (.28, 1.02), (.02, 1.45), (.04, .8), (-.12, .42), (-.30, .72), (-.46, 1.02), (-.52, .5), (-.70, .05), (-.80, .35), (-.98, -.05), (-.90, -.6), (-.5, -.93)]; relief([c + np.array(p)*1.05 for p in flame], fr, .60, .92, top_scale=.90, mid=c)
    for i in range(8): a = tau*(i + .5)/8; p = c + 3.62*np.array([cos(a), sin(a)]); relief([p + .20*np.array([cos(b), sin(b)]) for b in tau*np.arange(10)/10], fr, .25, .52, top_scale=.7)
    for k in range(13):                                        # the wreath
        f = k/12; a = -pi/2 - .10 - 1.32*f; p = c + 5.15*np.array([cos(a), sin(a)]); t = np.array([sin(a), -cos(a)]); o = np.array([cos(a), sin(a)]); s = .78*(1 - .35*f)
        for side in (-1, 1): m = p + o*side*.24; g = t*.75 + o*side*.65; g /= np.hypot(*g); h = np.array([-g[1], g[0]]); relief([m + g*x*s + h*y*s for x, y in ((-.1, 0), (.15, -.26), (.38, -.20), (.55, -.34), (.80, -.22), (1.15, 0), (.80, .22), (.55, .34), (.38, .20), (.15, .26))], fr, -.04, .30 + .05*(k % 2) + .02*side, top_scale=.72)
        a = -pi/2 + .10 + 1.32*f; p = c + 5.12*np.array([cos(a), sin(a)]); t = np.array([-sin(a), cos(a)]); o = np.array([cos(a), sin(a)])
        for side in (-1, 0, 1): m = p + o*side*.27; g = t + o*side*.42; g /= np.hypot(*g); h = np.array([-g[1], g[0]]); relief([m + g*x*s + h*y*s for x, y in ((-.1, 0), (.25, -.17), (.75, -.15), (1.25, 0), (.75, .15), (.25, .17))], fr, -.04, .28 + .04*(k % 2) + .03*side, top_scale=.70)


def door(fr, deg):
    """The way into the museum under the pole: a glass front that stands upright in the leaning face."""
    a = radians(deg); o, e = np.array([cos(a), sin(a), 0]), np.array([-sin(a), cos(a), 0]); f = np.array([X0, Y0, 0]) + o*WIDE + UP*S.DECK; k = (WIDE - TOP)/(S.PLINTH - S.DECK); H = 3.1; q = lambda x, d, z: f + e*x + o*d + UP*z; W = 2.7; rm = mason.rng
    for x0, x1, g in ((-W, -W/3, 0), (-W/3, W/3, 1), (W/3, W, 2)): plate([q(x0, -.35, -.2), q(x1, -.35, -.2), q(x1, -.35, H), q(x0, -.35, H)], o, 'Glass', np.ones(3)*rm.uniform(.9, 1.), uv=(np.array([(.02, .02), (.98, .02), (.98, .98), (.02, .98)]) + [g + 2, 1])/[8, 4])
    for s in (-1, 1): plate([q(s*W, -.35, -.2), q(s*W, -H*k - .5, H + .12), q(s*W, -.35, H)], e*s, 'Glass', (.9, .95, 1.), uv=[(.02, .02), (.1, .1), (.02, .1)])
    plate([q(-W, -.35, H), q(W, -.35, H), q(W, -H*k - .5, H + .12), q(-W, -H*k - .5, H + .12)], UP, 'Glass', (.9, .95, 1.), uv=[(.02, .02), (.1, .02), (.1, .1), (.02, .1)])
    for x in (-W, -W/3, W/3, W): rod(q(x, -.32, -.2), q(x, -.32, H), .12, 'Steel', (.5, .51, .52))
    for z in (H, 2.35): rod(q(-W, -.32, z), q(W, -.32, z), .10, 'Steel', (.5, .51, .52))
    rod(q(-W - .2, -.1, H + .32), q(W + .2, -.1, H + .32), .14, 'Steel', (.55, .56, .57)); text('DÖVLƏT BAYRAĞI MUZEYİ', fr, 0, 8.6, .42, .10)


def plinth():
    """Eight sides: four of white marble with gold on them, four of steps between them. On top a platform with a rail."""
    half = pi/8; ang = [radians(S.FACES['himn'] + 45*i) for i in range(8)]; c = np.array([X0, Y0]); corner = lambda r, a: np.array([*(c + r/cos(half)*np.array([cos(a), sin(a)])), 0]); rr = mason.rng; rise = S.PLINTH - S.DECK
    for i, a in enumerate(ang):
        o = np.array([cos(a), sin(a), 0]); l, r = a - half, a + half
        if i % 2 == 0:                                        # marble, laid in slabs
            fr = face_frame(np.degrees(a)); L = fr[4]; A, B = np.tan(half)*WIDE, np.tan(half)*TOP; m = 8
            q = [fr[0](x, y, 0.) for x, y in ((-A, 0), (A, 0), (B, L), (-B, L))]; plate(q, fr[3], 'Marble', MARBLE, uv=np.array([(-A, 0), (A, 0), (B, L), (-B, L)])/[9.6, 9.6])
            plate([corner(WIDE, l) + UP*(S.DECK - .6), corner(WIDE, r) + UP*(S.DECK - .6), q[1], q[0]], o, 'Marble', MARBLE, size=9.6); at = fr[0]
            for s in (-1, 1): rod(at(s*(A - .05), .05, .03), at(s*(B - .02), L - .05, .03), .22, 'Paint', (.86, .86, .85), .20)
            for x in np.linspace(-A + 1, A - 1, 12):           # floodlights along the foot
                p = at(x, 0., 0.) + o*.55; strip([p + UP*.02, p + UP*.34], [fr[1]]*2, [o]*2, ((-.17, .17), (-.13, .13)), mat='Paint', tone=(.7, .7, .68)); p = p - o*.02; strip([p + UP*.34, p + UP*.40], [fr[1]]*2, [o]*2, ((-.13, .13), (-.09, .09)), mat='Light', tone=(.85, .85, .8))
        else:
            n = 42
            for k in range(n):
                r0, r1, z0, z1 = [WIDE + (TOP - WIDE)*x/n for x in (k, k + 1)] + [S.DECK + rise*x/n for x in (k, k + 1)]; low = z0 - (.6 if not k else 0); f = rr.uniform(.92, 1.05); P = [corner(r0, l), corner(r0, r), corner(r1, r), corner(r1, l)]
                plate([P[0] + UP*low, P[1] + UP*low, P[1] + UP*z1, P[0] + UP*z1], o, 'Pave', np.array(STEP)*.78*f, size=4.8); plate([P[0] + UP*z1, P[1] + UP*z1, P[2] + UP*z1, P[3] + UP*z1], UP, 'Pave', np.array(STEP)*1.08*f, size=4.8)
    # the cheeks between steps and marble are closed by the white kerbs; the platform on top
    top = np.array([corner(TOP, a - half)[:2] for a in ang]); floor(top, S.PLINTH, 'Pave', (.86, .86, .84), 4.8)
    for i, a in enumerate(ang):
        if i % 2: continue
        l, r = corner(TOP - .35, a - half + .06) + UP*S.PLINTH, corner(TOP - .35, a + half - .06) + UP*S.PLINTH; d = (r - l)/5; rod(l + UP*.98, r + UP*.98, .11, 'Paint', WHITE); rod(l + UP*.5, r + UP*.5, .05, 'Paint', WHITE); [rod(l + d*j - UP*.05, l + d*j + UP*1.0, .09, 'Paint', WHITE) for j in range(6)]
    for i in range(16): a = tau*(i + .5)/16; p = polar(4.9, a, S.PLINTH); o = np.array([cos(a), sin(a), 0]); e = np.array([-sin(a), cos(a), 0]); strip([p, p + UP*.5], [e]*2, [o]*2, ((-.24, .24), (-.15, .15)), mat='Steel', tone=STEEL); strip([p + UP*.12 - o*.15, p + UP*.46 - o*.15], [e]*2, [-o]*2, ((-.19, .19), (-.02, .04)), mat='Light', tone=(.85, .85, .8))
    fr = {k: face_frame(v) for k, v in S.FACES.items()}; arms(fr['arms']); door(fr['museum'], S.FACES['museum'])
    geo = lambda p, m=(47.55, 40.1): ((p[0] - m[0])*2.0, (p[1] - m[1])*2.6 + 5.3); f = fr['map']
    for L_ in (LAND, WEST): bar([geo(p) for p in L_], f, .20, .16, True)
    for k, p in TOWNS.items(): text(k, f, *geo(p), .22, .05)
    f = fr['himn']; text('AZƏRBAYCAN RESPUBLİKASININ', f, 0, 12.25, .30); text('DÖVLƏT HİMNİ', f, 0, 11.78, .30); y = 11.25
    for l in HYMN: 
        if l: text(l, f, 0, y, .28, .05)
        y -= .42 if l else .22
    for k in range(5): bar([(-7.4, 1.1 + .2*k), (7.4, 1.1 + .2*k)], f, .035, .05)
    for k in range(17): x, h = -6.8 + .85*k, 1.1 + .1*((k*5 + k//3) % 8); relief([(x + .16*cos(b), h + .10*sin(b)) for b in tau*np.arange(10)/10], f, -.02, .09); bar([(x + .14, h), (x + .14, h + .62)], f, .035, .055)


# --- the flag --------------------------------------------------------------------------------------------------------------------------------------
def flag(nu=220, nv=96):
    """80 x 40 m of cloth in a light wind: it sinks away from the pole and swings in soft folds that grow towards the free end. A closed sheet, 6 cm thick, a mesh of its own."""
    s, t = np.linspace(0, S.FLY, nu + 1), np.linspace(0, 1, nv + 1); s_, t_ = np.meshgrid(s, t); f = s_/S.FLY; low = 1 - t_                       # t: 0 at the lower edge, 1 at the upper
    swing = (.14 + .62*f**.7)*np.sin(tau*(s_/25. - .10 + .42*low*f + .10*np.sin(2.2*low))) + .34*f**.8*np.sin(tau*(s_/11.3 + .9*low + .12*np.sin(5*low))) + .15*np.sin(tau*(s_/5.1 + 1.7*low + .3))*np.clip(f*3, 0, 1)
    sink = .30 + .34*np.sin(np.pi*np.clip(f*1.05, 0, 1))*(.65 + .35*t_) + .10*np.sin(tau*(f*1.6 + .3*low)) + .07*np.sin(tau*(s_/9. - 1.3*low))*np.clip(f*2, 0, 1)
    ds = S.FLY/nu; d = np.stack([np.cos(swing)*np.cos(sink), np.sin(swing)*np.cos(sink), -np.sin(sink)], 2)*ds; d = (d + np.roll(d, 1, 1))/2; d[:, 0] = 0; X = np.cumsum(d, 1)
    # the upper edge hangs in a bow between its ropes; the cloth is a little narrower far out, where it folds over itself
    X[..., 2] += S.HOIST*(t_ - 1)*(1 - .16*f**1.5) + .0; X[..., 0] += .9*low*np.sin(np.pi*low)*.8*(1 - f); X[..., 1] += 1.1*np.sin(np.pi*low)*f*np.sin(tau*f*1.3) 
    turn = lambda: unit(np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0))); y_ = S.HOIST*t_; crease = lambda step, salt, k: glb.noise3(np.stack([s_*.8 + y_*k, y_ - s_*k*.8, 0*s_], 2).reshape(-1, 3), step, salt).reshape(s_.shape) - .5
    X = X + turn()*((2.3*crease(6.5, 31, .5) + 1.25*crease(3.1, 32, -.3) + .5*crease(1.6, 33, .7))*np.clip(f*9, 0, 1))[..., None]; g = turn()                        # small creases all over
    a = radians(S.WIND); R = np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]]); h = S.FLAG_TOP; o = np.array([X0, Y0, S.PLINTH + h]) + R@np.array([thick(h - 20.) + .55, 0, 0]); W = X@R.T + o; g = g@R.T; m = (nu + 1)*(nv + 1); F = mason.grid_faces(nu + 1, nv + 1); UV = np.stack([f, t_], 2).reshape(-1, 2); A, B = (W + g*.03).reshape(-1, 3), (W - g*.03).reshape(-1, 3); G = g.reshape(-1, 3)
    k = np.cross(A[F[:, 1]] - A[F[:, 0]], A[F[:, 2]] - A[F[:, 0]]); flip = (k*G[F[:, 0]]).sum(1) < 0; F[flip] = F[flip][:, ::-1]; lay('Flag', A, G, F, UV, (1., 1., 1.)); lay('Flag', B, -G, F[:, ::-1], UV, (1., 1., 1.)); I = np.arange(m).reshape(nv + 1, nu + 1); rim = np.concatenate([I[0, :-1], I[:-1, -1], I[-1, :0:-1], I[:0:-1, 0]]); j = np.roll(rim, -1); Q = np.stack([A[rim], A[j], B[j], B[rim]], 1); n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0]); mid = W.reshape(-1, 3)
    inner = np.concatenate([I[1, :-1], I[:-1, -2], I[-2, :0:-1], I[:0:-1, 1]]); s = (n*(mid[rim] - mid[inner])).sum(1) < 0; Q[s] = Q[s][:, ::-1]; n[s] *= -1; lay('Flag', Q.reshape(-1, 3), np.repeat(unit(n), 4, 0), quads(len(Q)), np.repeat(UV[rim], 4, 0), (1., 1., 1.))
    # the ropes on the pole that hold it: they belong to the pole
    e = R@np.array([1., 0, 0]); up = o + UP*2.2; dn = o - UP*(S.HOIST + 2.4)
    for z in np.linspace(0, S.HOIST, 9): H = S.FLAG_TOP - z; r = thick(H); p = np.array([X0, Y0, S.PLINTH + H]); turned([(r + .02, p[2] - .06), (r + .10, p[2] - .06), (r + .10, p[2] + .06), (r + .02, p[2] + .06), (r + .02, p[2] - .06)], 'Steel', STEEL, 32); rod(p + e*(r + .05), p + e*(thick(h - 20.) + .60), .05, 'Steel', STEEL)


def sails():
    """Four light masts on the edge of the deck: a thin pointed bow of white lattice with rows of lamps, 11.5 m high."""
    for x, y in S.SAILS:
        c = np.array([x, y, S.DECK - .1]); o = np.array([X0 - x, Y0 - y, 0]); o /= np.linalg.norm(o); e = np.array([-o[1], o[0], 0]); H = 11.5; bow = lambda f: c + UP*H*f + o*(1.9*f*f); half = lambda f: 1.05*(1 - f)**.8 + .03; dep = lambda f: .55*(1 - f) + .02; n = 10; leg = lambda i, f: bow(f) + (e*half(f)*(-1 if i == 0 else 1) if i < 2 else -o*dep(f)*1.4)
        F = np.linspace(0, 1, n + 1)
        for i in range(3):
            P = np.array([leg(i, f) for f in F]); P[-1] += UP*.03*i; d = unit(np.gradient(P, axis=0)); a = np.tile(e, (n + 1, 1)); strip(P, a, unit(np.cross(d, a)), ((-.07, .07), (-.07, .07)), mat='Paint', tone=WHITE)
        for f in F[:-1]: [rod(leg(i, f) + UP*.006*i, leg(j, f) + UP*.006*i, .07, 'Paint', WHITE) for i, j in ((0, 1), (1, 2), (2, 0))]
        for f, g in zip(F[:-1], F[1:]): rod(leg(0, f), leg(2, g), .05, 'Paint', WHITE); rod(leg(1, f), leg(2, g), .05, 'Paint', WHITE)
        for f in F[1:-1]:
            k = max(1, int(half(f)*2/.62)); w = min(.27, half(f)*.8/k*1.6)
            for j in range(k): p = bow(f) + e*(j - (k - 1)/2)*.60 + o*.16 + UP*.28; strip([p - UP*.2, p + UP*.2], [e]*2, [o]*2, ((-w, w), (-.16, .12)), mat='Steel', tone=DARK); strip([p - UP*.15, p + UP*.15], [e]*2, [o]*2, ((-w*.8, w*.8), (.10, .14)), mat='Light', tone=(.8, .8, .76))


def build(): pole(); plinth(); flag(); sails()
