"""A Voge 525DSX. blender -b --factory-startup --python-exit-code 1 -P build.py -- out=/path/Voge525DSX.glb
Beside it: Voge525DSXFar.glb (parked and distant) and Voge525DSXHit.glb (hull); parts.json in this folder is written anew. fast=1: only the near one; far=1: only the other two, small pictures."""
import json, sys, time
from pathlib import Path
import numpy as np
root = Path(__file__).resolve().parent; sys.path.insert(0, str(root))
import mesh, photo, paint, wheels, front, engine, chassis, body
from mesh import Part, export, unit

args = dict(a.split('=', 1) for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if '=' in a)


def assemble():
    F, R_ = np.array([0, wheels.FRONT['y'], wheels.FRONT['R']]), np.array([0, wheels.REAR['y'], wheels.REAR['R']]); parts = {}
    def new(name, parent, pivot, make):
        p = Part(name, parent, pivot); parts[name] = p; t = time.time(); make(p); p.at(); return p
    def frame_all(p): chassis.main(p); chassis.centre_stand(p); chassis.stand_mount(p); engine.engine(p); engine.radiator(p); engine.exhaust(p); body.everything(p)
    new('Body', None, (0, 0, 0), frame_all); new('Bars', 'Body', front.PIVOT, front.bars); new('Throttle', 'Bars', front.along(.312)[0] * [-1, 1, 1], lambda p: front.grip(p, -1))
    new('FrontLever', 'Bars', front.LEVER_PIVOT['front'], lambda p: front.lever(p, -1, False)); new('ClutchLever', 'Bars', front.LEVER_PIVOT['clutch'], lambda p: front.lever(p, 1, True))
    new('ForkLower', 'Bars', F, front.lower); new('FrontWheel', 'ForkLower', F, wheels.front); new('Swingarm', 'Body', chassis.ARM, chassis.swingarm); new('RearWheel', 'Swingarm', R_, wheels.rear)
    run = Part('ChainRun', 'Swingarm', chassis.ARM); n = [0]; new('Chain', 'Swingarm', chassis.ARM, lambda p: n.__setitem__(0, wheels.chain(p, run))); parts['ChainRun'] = run
    new('ShockBody', 'Body', chassis.SHOCK, chassis.shock_body); new('ShockSpring', 'Body', chassis.SHOCK, chassis.shock_spring); new('ShockRod', 'Swingarm', chassis.EYE, chassis.shock_rod)
    new('SideStand', 'Body', chassis.STAND['pivot'], chassis.side_stand); new('BrakePedal', 'Body', chassis.PEDAL, chassis.brake_pedal); new('GearPedal', 'Body', chassis.GEAR, chassis.gear_pedal)
    return list(parts.values()), n[0]


def moves(links):
    """What the game must know of every part that moves. Blender's axes, metres and degrees; turning is right-handed about the axis."""
    r = lambda v: [round(float(x), 5) + 0. for x in v]; st = chassis.STAND; ax = unit(np.cross(st['up'], st['down'])); down = np.degrees(np.arccos(st['up'] @ st['down'])); d = unit(chassis.EYE - chassis.SHOCK); g = unit(front.along(.312)[1] * [-1, 1, 1])
    P = {
        'Body': dict(parent=None, what='frame, engine, fairing, lamps, instrument, windscreen, seat, rack, exhaust, folded centre stand'),
        'Bars': dict(parent='Body', pivot=r(front.PIVOT), axis=r(front.AXIS), turn=[-34, 34], turnForkIn=[-22, 22], what='bar, clamps, upper fork, mirrors, hand guards, switches; plus is to the left; the axis leans back 26.3 degrees from upright'),
        'Throttle': dict(parent='Bars', pivot=r(front.along(.312)[0] * [-1, 1, 1]), axis=r(g), turn=[0, 70], what='right grip; plus opens'),
        'FrontLever': dict(parent='Bars', pivot=r(front.LEVER_PIVOT['front']), axis=[0, 0, 1], turn=[-5.5, 0], what='brake lever, right hand; minus pulls'), 'ClutchLever': dict(parent='Bars', pivot=r(front.LEVER_PIVOT['clutch']), axis=[0, 0, 1], turn=[0, 5.5], what='clutch lever, left hand; plus pulls'),
        'ForkLower': dict(parent='Bars', pivot=[0, wheels.FRONT['y'], wheels.FRONT['R']], axis=r(front.AXIS), slide=[-.059, .115], what='lower fork, mudguard, calipers; plus is in'),
        'FrontWheel': dict(parent='ForkLower', pivot=[0, wheels.FRONT['y'], wheels.FRONT['R']], axis=[1, 0, 0], turn='free', what='wheel with both discs; plus rolls forwards'),
        'Swingarm': dict(parent='Body', pivot=r(chassis.ARM), axis=[1, 0, 0], turn=[-3.5, 9.5], what='arm, rear caliper, chain guard; plus lifts the wheel'), 'RearWheel': dict(parent='Swingarm', pivot=[0, wheels.REAR['y'], wheels.REAR['R']], axis=[1, 0, 0], turn='free', what='wheel with disc and chain wheel; plus rolls forwards'),
        'Chain': dict(parent='Swingarm', pivot=r(chassis.ARM), links=links, pitch=.015875, what='every link modelled; show it when the bike stands or crawls'),
        'ChainRun': dict(parent='Swingarm', pivot=r(chassis.ARM), run='u', uPerMetre=round(1 / .015875 / 2, 4), what='the same loop as a band with a picture; hide it when Chain is shown, else move its picture along u'),
        'ShockBody': dict(parent='Body', pivot=r(chassis.SHOCK), axis=r(d), aim='ShockRod', what='point it at ShockRod'), 'ShockSpring': dict(parent='Body', pivot=r(chassis.SHOCK), axis=r(d), aim='ShockRod', length=.222, what='point it at ShockRod and squeeze it along the axis: (distance - 0.110) / 0.112 of the coils between 0.062 and 0.222'),
        'ShockRod': dict(parent='Swingarm', pivot=r(chassis.EYE), axis=r(-d), aim='ShockBody', what='point it at ShockBody'),
        'SideStand': dict(parent='Body', pivot=r(st['pivot']), axis=r(ax), turn=[0, round(float(down), 1)], what='drawn folded; the last angle is down, the bike then leans to the left by about 8 degrees'),
        'BrakePedal': dict(parent='Body', pivot=r(chassis.PEDAL), axis=[1, 0, 0], turn=[0, 9], what='right foot; plus presses'), 'GearPedal': dict(parent='Body', pivot=r(chassis.GEAR), axis=[1, 0, 0], turn=[-5, 5], what='left foot; plus is down'),
    }
    c = (wheels.REAR['R'] - chassis.ARM[2], wheels.REAR['y'] - chassis.ARM[1]); L_ = float(np.hypot(*c)); a0 = np.arctan2(c[0], c[1]); lift = lambda t: float(chassis.ARM[2] + L_ * np.sin(a0 + np.radians(t)) - wheels.REAR['R'])
    grip = front.along(.318)[0]
    who = dict(
        rider=dict(hands=[r(grip * [-1, 1, 1]), r(grip)], feet=[r(chassis.RIDER * [-1, 1, 1] + [-.05, 0, .012]), r(chassis.RIDER + [.05, 0, .012])], seat=[0, .33, .812], knees=[[-.205, .02, .77], [.205, .02, .77]], eyes=[0, .20, 1.50], foldedBars='right first, then left'),
        passenger=dict(hands=[[-.165, .66, .915], [.165, .66, .915]], feet=[[-.205, .505, .52], [.205, .505, .52]], seat=[0, .62, .905], knees=[[-.21, .22, .80], [.21, .22, .80]], pegs='drawn folded back'))
    return dict(axes='x to the left, y to the back, z up (in glTF: x, z, -y); zero on the ground in the middle between the wheels', wheelbase=1.45, tyreRadius=dict(front=wheels.FRONT['R'], rear=wheels.REAR['R']), rake=front.RAKE, trail=round(float(wheels.FRONT['R'] * np.tan(np.radians(26.3)) - (.031 - front.LEAD) / np.cos(np.radians(26.3))), 4),
                forkTravel=dict(out=.059, into=.115), rearWheelTravel=dict(down=round(-lift(-3.5), 3), up=round(lift(9.5), 3)), parts=P, people=who,
                lamps=dict(lowBeam='LowBeam', highBeam='HighBeam', dayLight='DayLight', fog='FogLight', tail='TailLight', brake='BrakeLight', plate='PlateLight', indicators=['IndicatorFrontLeft', 'IndicatorFrontRight', 'IndicatorRearLeft', 'IndicatorRearRight'], screen='InstrumentScreen'),
                lampPlaces=dict(lowBeam=[[.130, -.606, 1.004], [-.130, -.606, 1.004]], highBeam=[[.070, -.645, .991], [-.070, -.645, .991]], fog=[[.202, -.556, .835], [-.202, -.556, .835]], tail=[0, .93, .895]))


def hull(path):
    """A few plain convex pieces."""
    from mathutils import Vector
    import bmesh
    L_ = {'Hull0': [(x, y, z) for x in (-.05, .05) for y, z in [(wheels.FRONT['y'] + .326 * np.cos(t), .3265 + .326 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 13)[:-1]]], 'Hull1': [(x, y, z) for x in (-.075, .075) for y, z in [(wheels.REAR['y'] + .318 * np.cos(t), .3185 + .318 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 13)[:-1]]],
          'Hull2': [(s * x, y, z) for s in (-1, 1) for x, y, z in ((.16, -.30, .24), (.20, .18, .24), (.25, -.30, .56), (.26, -.30, .92), (.19, -.56, .93), (.16, .30, .55), (.15, .10, 1.06), (.17, -.28, 1.08), (.20, .20, .30))], 'Hull3': [(s * x, y, z) for s in (-1, 1) for x, y, z in ((.15, .15, .50), (.15, .15, .86), (.16, .92, .97), (.12, 1.16, 1.00), (.12, 1.16, .96), (.20, .80, .55), (.20, .45, .50))],
          'Hull4': [(s * x, y, z) for s in (-1, 1) for x, y, z in ((.42, -.10, 1.10), (.42, -.16, 1.17), (.36, -.30, 1.10), (.36, -.30, 1.22), (.42, -.10, 1.15))], 'Hull5': [(s * x, y, z) for s in (-1, 1) for x, y, z in ((.20, -.42, 1.04), (.17, -.74, .90), (.03, -.83, .83), (.20, -.55, .82), (.20, -.52, 1.10), (.15, -.52, 1.365), (.14, -.40, 1.04))]}
    parts = []
    for n, P in L_.items():
        b = bmesh.new(); [b.verts.new(Vector(p)) for p in P]; g = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(b, faces=b.faces); bmesh.ops.triangulate(b, faces=b.faces); b.verts.index_update()
        p = Part(n); p.add('Hull', [v.co[:] for v in b.verts], [[v.index for v in f.verts] for f in b.faces], None, 1); parts.append(p); b.free()
    return export(path, parts, {'Hull': dict(rgb=(128, 128, 128))}, {}, {}, None)


def main():
    t = time.time(); out = Path(args.get('out', root / 'Voge525DSX.glb')).resolve(); out.parent.mkdir(parents=True, exist_ok=True); fast = 'fast' in args; near = 'far' not in args
    blue = [body.fillet(photo.trace([(x + (dx), y + dy) for (x, y), (dx, dy) in zip(body.BLUE, GROW)], body.SKIN, photo.CAM_R), .003, 2)] * 2
    pics = paint.images(*blue); print('pictures', round(time.time() - t), 's', flush=True)
    parts, links = assemble(); info = moves(links); mats = paint.materials(); n = {} if not near else export(out, parts, mats, pics, paint.TILES, dict(voge525dsx=1)); (root / 'parts.json').write_text(json.dumps(info, indent=1) + '\n')
    for k, v in n.items(): print(f'{k:14s}{v:8d}')
    if near: print('near', sum(n.values()), 'triangles', round(out.stat().st_size / 1e6, 1), 'MB', round(time.time() - t), 's', flush=True)
    if fast: return
    mesh.FAR = True; parts, _ = assemble(); parts = [p for p in parts if p.name != 'Chain']; mesh.thin(parts, 38500, keep=('NumberPlate', 'InstrumentScreen', 'ChainRun', 'LowBeam', 'HighBeam', 'DayLight', 'FogLight', 'TailLight', 'BrakeLight', 'IndicatorFrontLeft', 'IndicatorFrontRight', 'IndicatorRearLeft', 'IndicatorRearRight')); m2 = {k: {a: b for a, b in v.items() if a not in ('normal', 'orm')} for k, v in mats.items()}
    for k in ('PaintSide', 'Steel', 'DiscSteel'): m2[k].update(rough=.33 if k == 'PaintSide' else .36, metal=.3 if k == 'PaintSide' else 1)
    small = dict(pics); small['Side'] = paint.half(paint.LAST['Side'], 4); far = out.with_name(out.stem + 'Far.glb'); n = export(far, parts, m2, small, paint.TILES, None); print('far', sum(n.values()), 'triangles', round(far.stat().st_size / 1e6, 1), 'MB')
    n = hull(out.with_name(out.stem + 'Hit.glb')); print('hull', len(n), 'pieces', sum(n.values()), 'triangles', round(time.time() - t), 's')


# The painted blue reaches a little under the edge of the silver and beyond the panel.
GROW = [(-6, 2), (-4, -1.6), (0, -1.5), (0, -1.5), (0, -1.5), (2, -2), (3, -3), (4, -2), (6, 0), (5, 4), (4, 5), (4, 5), (3, 7), (-3, 6), (-6, 4), (-7, 0), (-7, 0), (-5, 5), (0, 6), (0, 6), (-5, 4)]
if __name__ == '__main__': main()
