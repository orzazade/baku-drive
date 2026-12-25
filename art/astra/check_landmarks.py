"""Inspect the files after glTF export, including line-of-sight through each passage."""
from pathlib import Path
import bpy, json, struct
from mathutils import Vector

root=Path(__file__).resolve().parent
for name in ('DoubleGates','MaidenTower'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path=root/(name+'.glb')
    with path.open('rb') as f:
        f.seek(12)
        size,kind=struct.unpack('<I4s',f.read(8))
        assert kind==b'JSON'
        data=json.loads(f.read(size))
    assert len(data['nodes'])==len(data['meshes'])==len(data['materials'])==1
    mat=data['materials'][0]
    assert 'normalTexture' in mat and mat.get('alphaMode','OPAQUE')=='OPAQUE'
    assert len(data['images'])==2 and all('bufferView' in i for i in data['images'])
    assert not {'rotation','translation','scale','matrix'} & data['nodes'][0].keys()
    bpy.ops.import_scene.gltf(filepath=str(path))
    obj,=bpy.context.selected_objects
    mesh=obj.data
    images=[node.image for node in mesh.materials[0].node_tree.nodes if node.type=='TEX_IMAGE']
    assert len(images)==2
    for image in images:
        dims=tuple(image.size)
        assert all(0<n<=4096 and n&(n-1)==0 for n in dims), (name,image.name,dims)
        print(name,image.name,dims)
    assert obj.location.length<.0001 and obj.scale==Vector((1,1,1))
    assert len(mesh.uv_layers)==1 and 100000<len(mesh.loop_triangles)<1000000
    assert min(poly.area for poly in mesh.polygons)>0
    print(name,len(mesh.loop_triangles),'triangles',tuple(round(v,3) for v in obj.dimensions),
          'metres, 1 material, 2 embedded images, identity transform')
    if name=='DoubleGates':
        for offset in [-4.82,4.82]:
            for i in range(-20,21):
                for z in [.05,1.42,2.4,3.40]:
                    assert not obj.ray_cast((offset+i*.1,-5,z),(0,1,0),distance=10)[0], (offset,i,z)
            assert obj.ray_cast((offset,-5,5.47),(0,1,0),distance=10)[0]
        for x in [-9,0,9]:
            assert obj.ray_cast((x,-5,1.4),(0,1,0),distance=10)[0]
        print('Passed all 328 passage rays and 5 solid pier / vault probes')
    else:
        assert 26<obj.dimensions.x<28 and 17.5<obj.dimensions.y<18  # includes stairs
        hits=[obj.ray_cast((0,25*s,.16),(0,-s,0),distance=24)[1].y for s in [-1,1]]
        assert abs(hits[1]-hits[0]-16.5)<.1, hits
        assert 31.7<obj.dimensions.z<32
        for h in [1.25,5.15,16.62,27.35]:
            assert obj.ray_cast((0,-25,h),(0,1,0),distance=24)[0]
        print('Passed tower base, drum, ribbed belt and crown probes')
print('Both landmark exports passed')

# Optional read-only integration test against the map team's generated scene.
import math, sys
if '--city' in sys.argv:
    city=json.loads((root.parents[1]/'target/city/city.json').read_text())
    marks={item['name']:item for item in city['landmarks']}
    for record in json.loads((root/'target/landmarks.json').read_text()):
        entry=marks[record['name']]
        x,y,z=entry['at']
        assert abs(math.remainder(entry['turn']-record['turn']+180,360))<.01
        assert math.isfinite(z)
        if 'passage_ways' not in record: continue
        # Map stores yaw in the game's mirrored Y frame. Sample each side of both arches.
        a=math.radians(entry['turn'])
        road=[p for street in city['streets'] for p in street['line']]
        for dx in record['arch_centres_m']:
            for dy in (-1.35,1.35):
                target=(x+dx*math.cos(a)-dy*math.sin(a),y-dx*math.sin(a)-dy*math.cos(a))
                dist,p=min((math.dist(point[:2],target),point) for point in road)
                print('Portal',dx,dy,'road offset',round(dist,3),'height difference',round(p[2]-z,3))
                assert dist<.25 and abs(p[2]-z)<.25
    print('Passed map rotations and four gate road alignments')
