"""Rebuild the kit at the common placement origin."""
from pathlib import Path
import json,sys,bpy
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
import roads,lamps,fixtures
bpy.ops.wm.read_factory_settings(use_empty=True)
pieces=roads.pieces()+lamps.pieces()+fixtures.pieces()
data={p.name:p.finish() for p in pieces}
for name in ['FenceIron','RailTube','PlanterStone']:data[name]['repeat']=2
bpy.ops.export_scene.gltf(filepath=str(root/'Street.glb'),export_format='GLB',
    export_vertex_color='ACTIVE',export_image_format='AUTO',export_yup=True)
(root/'street.json').write_text(json.dumps(data,indent=2)+'\n')
print('Built',len(data),'street pieces')
