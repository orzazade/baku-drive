"""Verify a GLB after export, including the open lid and all four paper layers."""
from pathlib import Path
import json
import struct
import sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def check(path):
    data=path.read_bytes()
    assert data[:4]==b'glTF'
    n=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+n])
    assert len(doc['materials'])==1 and len(doc['images'])==2
    for image in doc['images']:
        offset=doc['bufferViews'][image['bufferView']].get('byteOffset',0)+28+n
        assert data[offset:offset+4]==b'\x89PNG'
        assert struct.unpack_from('>II',data,offset+16)==(1024,1024)
    pbr=doc['materials'][0]['pbrMetallicRoughness']
    assert pbr['baseColorTexture']['index']!=pbr['metallicRoughnessTexture']['index']
    assert {o['name'] for o in doc['nodes']}=={'TeaTin','TeaTinLid','TeaTinLetter'}
    bpy.ops.import_scene.gltf(filepath=str(path))
    objects={o.name:o for o in bpy.context.selected_objects}
    assert set(objects)=={'TeaTin','TeaTinLid','TeaTinLetter'}
    lid=objects['TeaTinLid']
    assert objects['TeaTin'].location.length<1e-6
    assert (lid.location-Vector((0,.0825,.108))).length<1e-6
    count=0
    points=[]
    for name,ob in objects.items():
        assert ob.type=='MESH' and ob.data.uv_layers.active
        ob.data.calc_loop_triangles()
        tris=ob.data.loop_triangles
        assert min(t.area for t in tris)>1e-12, name
        count+=len(tris)
        print(name,len(tris),'triangles')
        points.extend(ob.matrix_world@v.co for v in ob.data.vertices)
    assert count<6000
    for axis,(a,b) in enumerate(((-.125,.125),(-.085,.085),(0,.120))):
        assert abs(min(p[axis] for p in points)-a)<1e-5
        assert abs(max(p[axis] for p in points)-b)<1e-5
    paper=objects['TeaTinLetter']
    p=[paper.matrix_world@v.co for v in paper.data.vertices]
    assert all(abs(v.x)<.118 and abs(v.y)<.074 and .0022<v.z<.016 for v in p)
    tree=BVHTree.FromPolygons(p,[list(t.vertices) for t in paper.data.loop_triangles],all_triangles=True)
    heights=[]
    start=Vector((.014,.007,.03))
    while len(heights)<10:
        point,*_=tree.ray_cast(start,(0,0,-1))
        if point is None: break
        heights.append(point.z)
        start.z=point.z-.00001
    assert len(heights)==8,heights
    lid.rotation_mode='XYZ'
    lid.rotation_euler.x=-1.85
    bpy.context.view_layer.update()
    assert max((lid.matrix_world@v.co).z for v in lid.data.vertices)>.258
    lid.rotation_euler.x=0
    bpy.context.view_layer.update()
    print(count,'triangles, 250 x 170 x 120 mm, 1024 maps, hinge opens, 4 paper layers')
    print('TEA TIN OK')


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    check(Path(sys.argv[sys.argv.index('--')+1]).resolve())
