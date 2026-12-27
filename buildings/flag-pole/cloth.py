"""The cloth of the flags, simulated: a sheet held at the pole in wind that swells and drops. bake.py makes the pictures for the game from it.
nice blender -b -t 4 --factory-startup --python-exit-code 1 -P cloth.py -- great|small out=<file.npz> [seed=] [loops=3] [name=value ...]

The solver is Blender's cloth. It works in a model of 8 x 4 units for both flags; WAVE says what a unit and a frame are for each.
- Wind: Blender pushes only square to the cloth, by the speed of the air past the cloth (`flow`). That makes waves run and grow towards the free end.
- What it leaves out is the pull of the air along the cloth. It is added as a second weight that points down the wind; with the real weight it gives the slope at
  which the flag hangs, and it drops when the wind drops, so then the flag sinks.
- `mass` stands for the air that has to move with the cloth. For a great flag that is far more than the cloth itself (README.md).
- The wind repeats after one loop (gusts, turns, and rough air that drifts with the wind). So the cloth nearly repeats too, and bake.py finds where it does best."""
import bpy, sys, time
import numpy as np

L, H = 8., 4.                       # the flag in the solver
WAVE = {                            # metres in a unit, seconds in a frame, frames in a loop, points along and up
    'great': dict(metre=10., second=.05, loop=240, nu=128, nv=64),
    'small': dict(metre=.5, second=1/96, loop=672, nu=64, nv=32)}
# wind: speed, how it swells, turns to the side and up, rough air; push: how hard it takes the cloth; pull, weight: along the cloth and down; then the cloth
CLOTH = {
    'great': dict(U=4., gust=.25, swing=.20, lift=.08, rough=.45, size=2., push=.008, pull=.0013, weight=.0010, shear=.0005, bend=.0006, steps=8, slow=.385, self=1),
    'small': dict(U=4., gust=.25, swing=.20, lift=.08, rough=.5, size=2., push=.008, pull=.0014, weight=.0008, shear=.0006, bend=.0006, steps=8, slow=5/6, self=1)}

SEED = {'great': 1, 'small': 2}      # the winds whose loops closed best


def options(argv):
    a = argv[argv.index('--') + 1:]; o = dict(x.split('=', 1) for x in a if '=' in x); return [x for x in a if '=' not in x][0], o


def gusts(rng, n, waves):
    """A swing between about -1 and 1 that repeats after n frames."""
    t = 2*np.pi*np.arange(n)/n; w = [(k, rng.uniform(0, 2*np.pi), rng.uniform(.5, 1)) for k in waves]; q = sum(a*np.sin(k*t + p) for k, p, a in w); return q/np.abs(q).max()


def run(kind, out, seed, loops, **more):
    w = dict(WAVE[kind]); c = dict(CLOTH[kind]); [(w if k in w else c).update({k: type((w if k in w else c)[k])(float(v))}) for k, v in more.items()]
    nu, nv, n = w['nu'], w['nv'], w['loop']; N = n*loops + 1; rng = np.random.default_rng(seed); sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc.render.fps = 25; sc.frame_start, sc.frame_end = 1, N
    u, v = np.meshgrid(np.linspace(0, L, nu + 1), np.linspace(0, H, nv + 1)); V = np.stack([u, .02*np.sin(u*2)*u/L, v], 2).reshape(-1, 3); I = np.arange(len(V)).reshape(nv + 1, nu + 1)
    me = bpy.data.meshes.new('cloth'); me.from_pydata(V.tolist(), [], np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], 2).reshape(-1, 4).tolist()); ob = bpy.data.objects.new('cloth', me); sc.collection.objects.link(ob); ob.vertex_groups.new(name='pin').add([int(i) for i in I[:, 0]], 1., 'REPLACE')
    m = ob.modifiers.new('cloth', 'CLOTH'); m.point_cache.frame_end = N; s = m.settings; s.vertex_group_mass = 'pin'; s.quality = c['steps']; s.time_scale = c['slow']; s.air_damping = 0; flow = 5.; fine = 64/nu
    s.mass = .000066*c['U']*flow/10/c['push']*fine**2; s.tension_stiffness = s.compression_stiffness = 40.; s.shear_stiffness = c['shear']*fine; s.bending_stiffness = c['bend']*fine; s.tension_damping = s.compression_damping = s.shear_damping = .2; s.bending_damping = 0
    k = m.collision_settings; k.use_self_collision = bool(c['self']); k.self_distance_min = .02*fine
    speed = 1 + c['gust']*gusts(rng, n, (1, 2, 3)); side = c['swing']*gusts(rng, n, (1, 2, 3, 5)); up = c['lift']*gusts(rng, n, (1, 2, 3, 4)); at = lambda a, f: float(a[(f - 1) % n])
    bpy.ops.object.effector_add(type='WIND'); air = bpy.context.object; air.field.flow = flow; air.field.noise = 0
    for f in range(1, N + 1): air.field.strength = c['U']*flow*at(speed, f); air.field.keyframe_insert('strength', frame=f); air.rotation_euler = (0, np.pi/2 - at(up, f), at(side, f)); air.keyframe_insert('rotation_euler', frame=f)
    for j in (0, 1):                # rough air drifts by with the wind: two clouds of it, each begins again while it is still
        bpy.ops.object.effector_add(type='TURBULENCE'); q = bpy.context.object; q.field.size = c['size']; q.field.flow = 0; q.field.use_global_coords = False; q.field.seed = seed*7 + j
        for f in range(1, N + 1): p = ((f - 1)/n + j/2) % 1; q.field.strength = c['rough']*c['U']*flow*np.sin(np.pi*p)**2; q.field.keyframe_insert('strength', frame=f); q.location = (c['U']/25*c['slow']*n*(p - .5), 3.*j, 0); q.keyframe_insert('location', frame=f)
    X = np.empty((N - 1, len(V), 3), np.float32); t0 = time.time(); g = 9.81/.00981
    for f in range(1, N):
        a = c['pull']*g*at(speed, f)**2; sc.gravity = (a*np.cos(at(side, f)), a*np.sin(at(side, f)), a*np.sin(at(up, f)) - c['weight']*g); sc.frame_set(f)
        e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); b = np.empty(len(V)*3, np.float32); e.data.vertices.foreach_get('co', b); X[f - 1] = b.reshape(-1, 3)
        if f % 100 == 0: print('frame', f, f'{time.time() - t0:.0f} s', flush=True)
    X = X.reshape(N - 1, nv + 1, nu + 1, 3)*w['metre']; np.savez(out, X=X, second=w['second'], loop=n); Y = X[n//2:]; tip = Y[:, :, -1]; real = 1/w['second']
    e = lambda a, axis, l: (np.linalg.norm(np.diff(a, axis=axis), axis=3)/l).max(); gap = [np.sqrt(((X[i + n] - X[i])**2).sum(-1).mean((1, 2))).min() for i in [np.arange(n//2, len(X) - n)] if len(i)]
    print(f'DONE {kind} {out.split("/")[-1]} {time.time() - t0:.0f} s, longest thread {e(Y, 2, L*w["metre"]/nu):.3f} {e(Y, 1, H*w["metre"]/nv):.3f}, free end: {np.percentile(tip[..., 0].mean(1), [5, 50, 95]).round(2)} out, +-{tip[..., 1].mean(1).std():.2f} to the side, top corner {np.percentile(Y[:, -1, -1, 2] - H*w["metre"], [5, 50, 95]).round(2)}, {np.linalg.norm(np.diff(tip, axis=0), axis=2).mean()*real:.1f} m/s; best fit after a loop {gap} m', flush=True)


if __name__ == '__main__':
    kind, o = options(sys.argv); out = o.pop('out'); run(kind, out, int(o.pop('seed', SEED[kind])), int(o.pop('loops', 3)), **o)
