from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shore import *
bpy.ops.wm.read_factory_settings(use_empty=True)
mats=finishes()
chosen=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if not chosen or 'Shore' in chosen:
    models={}
    for name,fn in pieces.items():
        models[name]=Model()
        fn(models[name])
    export('Shore',models,mats)
from places import places
for name,fn in places.items():
    if chosen and name not in chosen:continue
    model=Model()
    fn(model)
    export(name,{name:model},mats)
if not chosen or set(chosen)&places.keys():
    import placement
    placement.save()
