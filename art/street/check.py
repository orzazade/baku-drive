"""Inspect both the GLB contract and welded topology after a Blender round trip."""
from pathlib import Path
import bpy,json,struct,re
from collections import defaultdict
from mathutils import Vector
from mathutils.geometry import closest_point_on_tri

root=Path(__file__).resolve().parent
raw=(root/'Street.glb').read_bytes()
assert raw[:4]==b'glTF'
g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
data=json.loads((root/'street.json').read_text())
names='NoStopping NoEntry Directions Parking Crossing Stop StraightRight Yield Straight Priority StraightLeft OneWay NoParking Left PassEither KeepRight WarnCrossing BusStop'
spec={'Sign'+key:(.7,None,2.75) for key in names.split()}
for key in ['Parking','Crossing','OneWay']:spec['Sign'+key]=(.6,None,2.7)
for key in ['Yield','WarnCrossing']:spec['Sign'+key]=(.7,None,2.4+.175*3**.5)
spec.update(SignBusStop=(.6,None,3.7),SignDirections=(2.5,None,6),ManholeLid=(.916,.916,.01),StreetDrain=(.4,.6,.01))
spec.update(LightPost=(.4,None,4.4),LightArm=(5.8,None,6),LightWalkRed=(.4,None,2.82),LightWalkGreen=(.4,None,2.82))
spec.update(LampOne=(.75,None,7.5),LampTwin=(.75,None,9.5),LampWall=(None,None,4.513),
            LampBall=(.37,.37,3),PoleWood=(None,None,8),PoleConcrete=(None,None,8),JunctionBox=(.514,None,1.608))
spec.update(BusStop=(4,1.4,2.4),LightBox=(3.7,None,4.8),Billboard=(6,None,7.393),
            Kiosk=(2.299,2.7665,3.4),Bollard=(.202,.202,.85),FenceIron=(2,.1,1.1),
            RailTube=(2,.106,.377),PlanterStone=(1.999,.635,.6),BinOrange=(.49,.35,.65),
            BinYard=(1.2133,None,1.1),FlowerPot=(1.25,1.25,.75),MetroArch=(6.019,11.308,4.003),
            MetroSign=(1,.096,2.41))
# Wires hang between poles and an arm turns on its post: they are thin, and zero is where they are held.
loose=('Wire','Barrier')
spec.update(WireDrop=(10.0035,None,.0094),WireSpan=(10.0029,None,.0075),WireCable=(10.0073,None,.0196),BarrierPost=(.42,.38,.18),BarrierArm=(4.35,None,.17))
buried={'Bollard','BinOrange','FenceIron','LightBox','Billboard','BusStop','JunctionBox'}
assert set(data)==set(spec)=={n['name'] for n in g['nodes']}
assert len(g['nodes'])==len(g['meshes'])==len(spec)
for n in g['nodes']:
    assert set(n)=={'name','mesh'} and g['meshes'][n['mesh']]['name']==n['name'],n
    assert re.fullmatch('[A-Za-z]+',n['name'])
    for p in g['meshes'][n['mesh']]['primitives']:
        assert {'NORMAL','POSITION','COLOR_0','TEXCOORD_0'}<=p['attributes'].keys()
for m in g['materials']:
    assert re.fullmatch('[A-Za-z]+',m['name']) and m.get('alphaMode','OPAQUE')==('MASK' if m['name']=='Globe' else 'OPAQUE')
    assert m['pbrMetallicRoughness'].get('baseColorFactor',[1]*4)[3]==1
    assert not m.get('doubleSided',False)
    if m['name'].startswith('Glow'):assert max(m['emissiveFactor'])>0
assert 1<=len(g['images'])<=6 and all('bufferView' in im for im in g['images'])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root/'Street.glb'))
for im in bpy.data.images:
    assert tuple(im.size)==(2048,4096) if im.name.startswith('Ads') else im.size[0]==im.size[1] and im.size[0] in [1024,2048,4096],im.name

def winding(mesh):
    # UV, material and hard-normal seams split glTF vertices. Weld by position
    # just for this test, then require opposed edges and outward volume per shell.
    points=[tuple(v.co) for v in mesh.vertices]
    edges=defaultdict(list)
    volumes=[]
    used=set()
    for i,p in enumerate(mesh.polygons):
        used.update(p.vertices)
        a,b,c=[points[j] for j in p.vertices]
        assert p.area>1e-11,(mesh.name,i,a,b,c)
        for u,v in [(a,b),(b,c),(c,a)]:edges[u,v].append(i)
        volumes.append(Vector(a).dot(Vector(b).cross(Vector(c))))
    assert len(used)==len(points)
    graph=defaultdict(set)
    for (a,b),faces in edges.items():
        assert len(faces)==len(edges.get((b,a),[])),(mesh.name,a,b)
        for i in faces:graph[i].update(edges[b,a])
    unseen=set(range(len(volumes)))
    while unseen:
        group={unseen.pop()}
        stack=list(group)
        while stack:
            more=graph[stack.pop()] & unseen
            group.update(more)
            unseen.difference_update(more)
            stack.extend(more)
        assert sum(volumes[i] for i in group)>0,(mesh.name,min(group),'inverted')

stats={}
for o in bpy.context.scene.objects:
    mesh=o.data
    name=o.name
    assert name==mesh.name and o.location.length<1e-6 and o.rotation_euler.to_matrix().is_identity
    assert (o.scale-Vector((1,1,1))).length<1e-6
    row=data[name]
    pts=[v.co for v in mesh.vertices]
    lo,hi=[list(map(f,zip(*pts))) for f in [min,max]]
    assert all(abs(a-b)<.00011 for actual,want in zip([lo,hi],row['bounds']) for a,b in zip(actual,want)),name
    dims=(hi[0]-lo[0],hi[1]-lo[1],hi[2])
    assert all(abs(a-b)<.001 for a,b in zip(dims,spec[name]) if b is not None),(name,dims)
    assert all(abs(a-row[b])<.0001 for a,b in zip(dims,['width','depth','height']))
    assert row['solid']==(name not in ('ManholeLid','StreetDrain','LampWall','MetroSign','WireDrop','WireSpan','WireCable')),name
    if name=='LampWall':assert abs(hi[1])<.001 and lo[2]>3
    elif name=='MetroSign':assert abs(hi[1])<.001 and lo[2]>1.8
    elif name=='MetroArch':
        assert abs(lo[2]+2.154)<.001
        for j in range(15):
            z=.1-.15*j
            assert any(abs(p.z-z)<.001 and abs(p.y-(-4.4+j*.346))<.001 for p in pts)
    elif name in buried or name.startswith(('Light','Sign','Lamp','Pole')):assert abs(lo[2]+.3)<.001,name
    elif not name.startswith(loose):assert abs(lo[2])<.001,name
    if name in ('FenceIron','RailTube','PlanterStone'):
        assert abs(lo[0]+1)<.001 and abs(hi[0]-1)<.001
        assert row['repeat']==2
    if name.startswith(('Lamp','Pole')):
        assert len(row['lamps'])==(2 if name=='LampTwin' else 1)
        if name!='LampBall':assert row['lamps'][0][1]<0
        if name=='LampTwin':assert row['lamps'][1][1]>0
    slots={m.name for m in mesh.materials}
    tris=len(mesh.loop_triangles)
    assert 1<=len(slots)<=(6 if name in ('LightPost','LightArm') else 4) and (0 if name.startswith(loose) else 500)<=tris<=(4500 if name=='MetroArch' else 3000),(name,slots,tris)
    if name.startswith('Sign'):
        face=[p for p in mesh.polygons if mesh.materials[p.material_index].name=='Print']
        assert face and all(p.normal.y<-.999 for p in face)
        zs=[pts[v].z for p in face for v in p.vertices]
        assert abs(min(zs)+max(zs)-{'SignDirections':9,'SignBusStop':6.5}.get(name,4.8))<.001
    glow=[p for p in mesh.polygons if mesh.materials[p.material_index].name.startswith('Glow')]
    # The small red lamp on the barrier's post lights nothing.
    assert bool(glow)==bool(row['lamps']) or name=='BarrierPost',name
    for lamp in row['lamps']:
        assert min((closest_point_on_tri(Vector(lamp),*(pts[i] for i in p.vertices))-Vector(lamp)).length for p in glow)<.16,name
    if name.startswith(('LightArm','LightWalk','LightPost')):
        colours=[c for c in ('Red','Amber','Green') if 'Glow'+c in slots]
        assert colours==(['Red','Amber','Green'] if 'Walk' not in name else [name[9:]]),name
        assert len(row['lamps'])=={'LightArm':6,'LightPost':3}.get(name,1)
        if name.startswith('LightArm'):
            assert abs(min(p.z for p in pts if p.x<-4)-5.3)<.001
        if name.endswith('Red'):
            other=bpy.data.objects[name[:-3]+'Green']
            assert sorted(map(tuple,pts))==sorted(tuple(v.co) for v in other.data.vertices)
    winding(mesh)
    stats[name]=(tris,len(slots))
(root/'target').mkdir(exist_ok=True)
(root/'target/stats.json').write_text(json.dumps(stats))
print('PASS',len(stats),'pieces,',sum(t for t,s in stats.values()),'triangles,',len(g['images']),'images. Placement, geometry, winding, materials and lights checked.')
