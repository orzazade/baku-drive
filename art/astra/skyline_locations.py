"""Fit the original models to OSM in the same local projection as citygen.

Run with --stage for a private trial, then without it to activate the central pack.
--east reads three extra footprints obtained from Overpass and writes a separate manifest.
"""
from pathlib import Path
from math import radians,cos,sin
import gzip,json,sys
from catalogue import models,outer

root=Path(__file__).resolve().parent
target=root/'target'
target.mkdir(exist_ok=True)
extract=sorted((root.parents[1]/'mapdata/source').glob('osm-central-baku-*.json.gz'))[-1]
with gzip.open(extract) as f:
    entries=json.load(f)['elements']
phi=radians(40.37)
ky=111132.954-559.822*cos(2*phi)+1.175*cos(4*phi)
kx=111412.84*cos(phi)-93.5*cos(3*phi)
nodes={e['id']:e for e in entries if e['type']=='node'}
ways={e['id']:e for e in entries if e['type']=='way'}
relations={e['id']:e for e in entries if e['type']=='relation'}
east='--east' in sys.argv
if east:
    for feature in json.loads((target/'east-osm.json').read_text())['elements']:
        ways[feature['id']]=feature

def fit(key,angle):
    # Use the midpoint of the rotated bounds. Vertex density varies between corners and arcs.
    if key in relations:
        key,=[m['ref'] for m in relations[key]['members'] if m['role']=='outer']
    way=ways[key]
    points=way.get('geometry') or [nodes[n] for n in way['nodes']]
    assert points[0]==points[-1] and len(points)>=4
    c,s=cos(radians(angle)),sin(radians(angle))
    def rotate(point):
        x,y=(point['lon']-49.8425)*kx,(point['lat']-40.37)*ky
        return x*c+y*s,y*c-x*s
    a,b=[(min(v)+max(v))/2 for v in zip(*(rotate(p) for p in points))]
    return 40.37+(a*s+b*c)/ky,49.8425+(a*c-b*s)/kx

def save(file,items):
    dest=target/file
    temp=dest.with_suffix('.tmp')
    temp.write_text(json.dumps(items,indent=2)+'\n')
    temp.replace(dest)
    print(file,len(items),'placements')

central=[]
future=[]
for name,(key,angle,_,_) in models.items():
    if name in outer and not east: continue
    assert (root/(name+'.glb')).is_file(),name
    lat,lon=fit(key,angle)
    inside=40.355<lat<40.385 and 49.820<lon<49.865
    assert inside==(name not in outer),name
    item=dict(name=name,lat=round(lat,8),lon=round(lon,8),turn=round((180-angle)%360,3),replaces=[key])
    (central if inside else future).append(item)
if east:save('east.json',future)
save('trial.json' if '--stage' in sys.argv else 'skyline.json',central)
