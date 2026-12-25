"""Is ShirvanshahPalace.glb good enough for the game? The checks are in kit/check.py, the numbers of the palace here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <ShirvanshahPalace.glb> [hit=<ShirvanshahPalaceHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, levels
# (low x, high x, low y, high y) in metres between two heights; y runs to the back
HEIGHTS = {'all heights': (-1e9, 1e9)}
LINES = {'all heights': (-65.312, 54.853, -44.904, 41.717)}
G = lambda x, y, up=1.6: (x, y, float(levels.height([x], [y])[0]) + up)
LANES = [G(*p) for p in [(75, -17), (62, -14), (60, -28), (50, -38), (34, -50), (10, -54), (-4, -34), (-14, -30), (-30, -30), (-48, -32), (-66, -22), (-72, 0), (-58, 16), (-42, 14), (-27, 15), (-19, 22), (-21, 40), (-6, 48), (14, 48), (30, 34), (46, 16), (60, 0)]]
COURTS = [(0., 10., 1.6), (-6., -3., 1.6), (9., 9., 1.6), (-10., 28., 1.0), (13.9, 30., 1.6), (-1., 20., 1.6), (-5., 37., 2.), (-31., -17., -5.4), (-20., 1., -5.4), (-30., 7., -5.4), (-12., -4., -4.2), (-5., -15., -4.4), (6., -21., -.8), (15., -28., -.8), (42., -28., -.8), (48., -17.5, .1), (40., 2., .1), (24., 24., 3.8), (-45.6, 0., -8.4)]
EYES = LANES + COURTS + [G(*p[:2]) for p in check.ring(95, 0, 12)] + check.ring(110, 40., 8, .2) + check.ring(62, 38., 10, .5)

# Outlines from OpenStreetMap: name -> (height to look at, least share of the outline that must lie within 5 cm of a wall, corners). The rest is known: README.md
MAP = {'residence': (8.6, .60, [(12.07, -13.29), (11.99, -20.61), (24.24, -20.73), (24.28, -16.55), (29.57, -16.61), (29.62, -11.0), (34.8, -11.05), (34.87, -4.5), (39.15, -4.54), (39.24, 3.77), (35.9, 3.81), (36.02, 16.24), (12.15, 16.46), (11.94, -5.43)]),
       'Divankhana': (.9, .60, [(12.83, 27.1), (9.25, 30.61), (4.5, 30.66), (1.0, 27.16), (1.0, 18.8), (9.14, 18.8), (12.81, 22.37)]),
       'tomb': (-2.2, .60, [(-39.24, 3.04), (-37.23, -6.97), (-23.83, -4.3), (-25.85, 5.72)]),
       'mosque': (-2.2, .60, [(-22.37, -8.34), (-22.36, -22.17), (-19.72, -22.09), (-18.0, -20.85), (-11.86, -20.8), (-11.48, -8.32)])}


def of_this_palace(say, P, F, M, names, N):
    """The houses on the lines of the map, the known height of the minaret, every outer wall three metres into the land."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    up = np.abs(N[:, 2]) < .3; tree = BVHTree.FromPolygons(P.tolist(), F[up].tolist(), all_triangles=True)
    for k, (z, least, C) in MAP.items():
        d = []
        for a, b in zip(np.array(C), np.roll(np.array(C), -1, 0)): L = np.linalg.norm(b - a); d += [tree.find_nearest(Vector((*(a + (b - a)*t), z)))[3] for t in (np.arange(.3, L - .2, .25)/L)]
        d = np.array(d); say((d <= .05).mean() >= least, f'{k}: {(d <= .05).mean()*100:.0f}% of its outline within 5 cm of the map (at least {least*100:.0f}%), the middle one of all {np.median(d)*100:.1f} cm')
    high = P[np.hypot(P[:, 0] + 13.12, P[:, 1] + 9.92) < 1.][:, 2].max() - levels.LOW; say(abs(high - 22.) <= .4, f'minaret {high:.2f} m over its court, known height 22')
    short = []; Q = np.array(levels.PALACE)
    for a, b in zip(Q, np.roll(Q, -1, 0)):
        for t in np.arange(1, np.linalg.norm(b - a), 2.)/np.linalg.norm(b - a):
            q = a + (b - a)*t; near = np.hypot(P[:, 0] - q[0], P[:, 1] - q[1]) < 2.6; low = P[near, 2].min() if near.any() else 99.; land = float(levels.height([q[0]], [q[1]])[0])
            if low > land - 2.9: short.append(f'at {q[0]:.1f}, {q[1]:.1f}: land {land:.1f}, foot {low:.1f}')
    say(not short, f'{len(short)} places round the palace where the walls go less than 3 m into the land', short[:8])


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-64, -44, -10.), (54, 40, 14.)), solid=('HeroStone', 'HeroCarved', 'HeroScript', 'HeroPave'), hull_slack=.5, ground=levels.mesh(), more=of_this_palace)
