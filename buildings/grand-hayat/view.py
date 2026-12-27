"""Pictures of a tower of Grand Hayat. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]; sys.path.append(here)
import view
E = view.eye; GAME = ((-.62, -.70, 33.), 12, (1, .97, .93), -1.75); SIDE = ((-.80, -.20, 38.), 12, (1, .97, .93), -1.75)
V = {'avenue': E((-88., -62., 1.6), (-28., 0., 36.), 80., (1200, 1200), SIDE), 'corner': E((-76., -44., 1.6), (-20., 0., 30.), 92., (1500, 1000), GAME), 'far': E((-190., -170., 14.), (-10., 0., 40.), 40., (1000, 1000), GAME), 'near': E((-30., -34., 1.6), (-20., -14., 12.), 90., (1400, 1000), GAME),
     'up': E((-12., -52., 1.6), (0., -10., 40.), 84., (1000, 1400), GAME), 'balcony': E((-30., -46., 34.), (-2., -16., 32.), 50., (1400, 1000), GAME), 'back': E((60., 60., 1.6), (0., 0., 38.), 84., (1000, 1200), GAME), 'above': E((-90., -90., 130.), (-10., 0., 40.), 60., (1200, 1000), GAME)}


def ground(plain):
    import surround
    from places import P
    k = P[os.path.basename(sys.argv[sys.argv.index('--') + 1])[:-4]]; surround.show(plain, here, k['at'], k['turn'], level=0., under=(.10, .10, .10))


if __name__ == '__main__': view.main(V, ground)
