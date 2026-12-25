"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]
Views that begin with low- are for FunicularLower, up- for FunicularUpper, car- for FunicularCar, track- for FunicularTrack."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, NOON, SOFT, EVE = ((-.62, -.70, 33.), 12, (1, .97, .93), -1.75), ((-.55, -.60, 58.), 12., (1, .97, .92), -1.9), ((.5, .6, 40.), 3., (1, .97, .94), -.9), ((.8, .5, 25.), 8., (1, .93, .85), -1.5)
Z = lambda s: .066*s + .0002965*s*s          # height of the line
E = view.eye; F4 = ((1920, 1440), (0, 0, 1920, 1440)); K, Y = .9293, 12.7; S = lambda x, y, z, *a: ((x*K, y*K - Y, z*K, *a), *F4, NOON)
V = {
    'low-683': S(-12.78, -17.911, -1.239, .558, .297, -.034, 1880.856), 'low-684': S(-6.276, -18.009, -.116, .284, .316, -.008, 1789.908), 'low-327': S(2.867, -22.773, .771, -.183, .248, .021, 1594.508),
    'low-square': E((-16., -48., .0), (0., -8., 4.), 60., (1600, 1000), GAME), 'low-door': E((-1.5, -22.5, .1), (-3., -12.7, 2.2), 75., (1400, 1000), GAME), 'low-back': E((14., 32., 11.), (0., 5., 5.), 70., (1600, 1000), GAME), 'low-above': E((-34., -40., 34.), (0., 0., 3.), 45., (1600, 1000), GAME), 'low-rail': E((0., 30., 7.5), (0., 8., 5.), 60., (1400, 1000), SOFT),
    'up-186': ((-27.518, 26.612, 2.795, 2.298, .168, .021, 1589.7), (1920, 1280), (0, 0, 1920, 1280), NOON), 'up-765': ((.235, 38.423, 3.006, 3.1, .082, .022, 1006.3), *F4, SOFT), 'up-771': ((35.662, 24.649, 4.5, -2.218, .035, -.01, 1516.9), *F4, SOFT),
    'up-495': E((1.0, -42., -4.), (3.6, -26., 1.5), 62., (1920, 1440), GAME), 'up-door': E((2., 19., 1.7), (3.2, 7., 2.6), 75., (1400, 1000), GAME), 'up-above': E((-45., 48., 38.), (3., 0., 2.), 45., (1600, 1000), GAME), 'up-bay': E((-40., -60., 6.), (3., -6., 2.), 45., (1600, 1000), GAME), 'up-end': E((-12., -44., 2.), (3.2, -27., 3.), 50., (1400, 1000), GAME), 'up-under': E((-19., 9., 1.6), (-8., 9., 5.), 90., (1400, 1000), GAME),
    'car-side': E((-7.5, -7.5, 2.2), (0., 0., 1.5), 60., (1600, 1000), GAME), 'car-front': E((2.2, 9.5, 2.0), (0., 0., 1.4), 55., (1400, 1000), GAME), 'car-above': E((6., -9., 8.), (0., 0., 1.), 50., (1400, 1000), GAME),
    'line-loop': E((0., -234., Z(234) + 7.), (0., -196., Z(196)), 60., (1100, 1300), GAME), 'line-part': E((2.6, -170., Z(170) + 2.4), (.2, -183., Z(183)), 60., (1500, 1000), GAME), 'line-gate': E((1.4, -368., Z(368) + 3.2), (0., -342., Z(342) + 1.8), 40., (1200, 1100), GAME), 'line-down': E((-3., -212., Z(212) + 2.), (0., -236., Z(236) + 2.6), 55., (1400, 1000), GAME),
    'line-car1': E((9., -6., 3.5), (0., -14., 2.2), 60., (1500, 1000), GAME), 'line-car2': E((9., -380., Z(380) + 3.), (0., -388., Z(388) + 1.5), 60., (1500, 1000), GAME), 'line-walk': E((-2.6, -34., Z(34) + 2.), (1., -44., Z(44) + .3), 65., (1500, 1000), GAME), 'line-all': E((260., 60., 120.), (0., -200., 30.), 50., (1600, 900), GAME),
    'walk-side': E((3.4, 4.6, 2.2), (0., 0., .3), 62., (1500, 1000), GAME), 'track-side': E((-4.5, 4.5, 2.6), (0., 0., -.2), 62., (1500, 1000), GAME), 'track-low': E((-.3, 3.9, 1.1), (0., -2., -.2), 70., (1400, 1000), GAME)}
def ground(plain):
    """Paving round the lower station two metres below its floor, a terrace round the upper one with a cut where the track comes up."""
    import bpy
    name = os.path.basename([a for a in sys.argv[sys.argv.index('--') + 1:] if a.endswith('.glb')][0]); pave = plain('paving', (.36, .355, .33) if 'Lower' in name or 'Upper' in name else (.13, .12, .10), .8); grass = plain('grass', (.045, .070, .020), .9)
    def flat(x0, x1, y0, y1, z, m, z2=None): me = bpy.data.meshes.new('g'); z2 = z if z2 is None else z2; me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z2), (x0, y1, z2)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('g', me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    if 'Lower' in name: flat(-900, 900, -900, -13.4, -1.66, pave); flat(-900, -9.7, -13.4, 7.9, -1.6, grass, 5.); flat(9.7, 900, -13.4, 7.9, -1.6, grass, 5.); flat(-900, -5.2, 7.9, 60, 5.2, grass, 15.); flat(5.2, 900, 7.9, 60, 5.2, grass, 15.); flat(-5.2, 5.2, 7.9, 60, .8, pave, 10.5)
    elif 'Upper' in name: flat(-900, 900, -1., 900, -.012, pave); flat(-900, -1.3, -26, -1, -5.4, grass, -.02); flat(7.7, 900, -26, -1, -5.4, grass, -.02); flat(-900, 900, -90, -26, -17., grass, -5.4)
    elif 'Line' in name:
        for i in range(0, 403, 3): w = 4.4 if 172 < i < 238 else 3.; flat(-w, w, -i - 3., -i, Z(i + 3) - .4, pave, Z(i) - .4); flat(-150, -w, -i - 3., -i, Z(i + 3) - .1, grass, Z(i) - .1); flat(w, 150, -i - 3., -i, Z(i + 3) - .1, grass, Z(i) - .1)
    else: flat(-900, 900, -900, 900, -.42 if 'Car' not in name else -.2, pave)
if __name__ == '__main__': view.main(V, ground)
