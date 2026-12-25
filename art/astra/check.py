"""Reload exported GLBs. Verify transforms, seam spans, texture coverage and real triangle counts."""
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
root=Path(__file__).resolve().parent

def read(file,textured=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(root/file))
    objects=list(bpy.context.selected_objects)
    assert objects and all(o.type=='MESH' for o in objects)
    stats={}
    for mesh in {o.data for o in objects}:
        assert (not textured or len(mesh.uv_layers)==1) and mesh.materials
        assert min(p.area for p in mesh.polygons)>0,mesh.name
        stats[mesh.name]=(len(mesh.loop_triangles),len(mesh.materials))
    print(file,len(objects),'nodes',sum(stats[o.data.name][0] for o in objects),'triangles',
          len({m.name for o in objects for m in o.data.materials}),'materials')
    return objects,stats

kit,stats=read('Bays.glb')
assert len(kit)==len(stats)==21
assert {'Quoin','Lattice','Balcony','Frieze','Ivory','Portal','Blind'} <= stats.keys()
stone=bpy.data.materials['M_Nizami_Stone']
assert stone.node_tree.nodes['Principled BSDF'].inputs['Normal'].is_linked
glass=bpy.data.materials['M_Nizami_ShopGlass']
assert 0 < glass.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value < 1
for o in kit:
    assert o.location.length<1e-5
    if o.name in ['Window','Lace','French','Books','Tea','Cafe','Display','Crown','Roof','Frieze','Ivory','Blind','Portal']:
        assert abs(o.dimensions.x-2.8)<.0001,o.name
    print(o.name,*stats[o.data.name],tuple(round(x,3) for x in o.dimensions))
near,placed=read('House.glb')
assert stats==placed
assert len(near)==258
for o in near:
    if o.data.name=='Drain':
        assert abs(o.location.z-4.4)<.0001
    if o.data.name=='Quoin':
        # All block strips sit outside the glass opening.
        along=o.location.x if abs(o.location.y)<.001 or abs(o.location.y-14)<.001 else o.location.y
        assert abs(along%2.8-1.4)>.97
    if o.data.name=='Balcony': assert abs(o.location.z-4.4)<.0001
    if o.data.name=='Lattice': assert o.location.z>=8.24
for o in near:
    assert abs(o.scale.x-1)<.0001
    if o.data.name=='Crown':
        assert abs(o.location.z-15.95)<.0001
far,stats=read('House_Far.glb')
assert len(far)==1 and list(stats.values())==[(10,1)]
assert (far[0].dimensions-Vector((19.6,14,16.81))).length<.001
image=next(t.image for t in far[0].data.materials[0].node_tree.nodes if t.type=='TEX_IMAGE')
assert tuple(image.size)==(2048,1024)
pixels=np.empty(2048*1024*4,np.float32)
image.pixels.foreach_get(pixels)
for label,slice_ in [('front',slice(4,1098)),('side',slice(1265,2042))]:
    crop=pixels.reshape(1024,2048,4)[48:975,slice_,:3]
    white=np.mean(np.min(crop,axis=2)>.95)
    print(label,'blank fraction',round(white,5))
    assert white<.01, label+' missing from distant texture'
props,propstats=read('Promenade.glb',False)
assert set(propstats)=={'Bench','Bin','Cypress','Plane','Lyre'}
for prop in props:
    assert prop.location.length<.0001
    print(prop.name,*propstats[prop.data.name])
print('KIT CHECK OK — 21 house parts, near house, distant shell and 5 street props reloaded')

if '--street' in __import__('sys').argv:
    trial=root/'target'
    matches=(trial/'lookups.md').read_text().splitlines()
    links=[line for line in matches if 'map_action=pano' in line]
    assert links and all('[Map]' in l and 'heading=' in l for l in links)
    sheets,_=read(trial/'Nizami_Trial.glb')
    assert len(sheets)==1 and len(sheets[0].data.polygons)>=4*len(links)
    assert all(-.001<=v<=1.001 for uv in sheets[0].data.uv_layers[0].data for v in uv.uv)
    # The detail layer adds untextured plinth and shutter pieces.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(trial/'Detail_Trial.glb'))
    obs=bpy.context.selected_objects
    assert len(obs)>1 and all(o.type=='MESH' and o.data.materials for o in obs)
    print('STREET CHECK OK —',len(links),'lookups,',len(obs),'detail objects,',sum(len(o.data.loop_triangles) for o in obs),'triangles')
