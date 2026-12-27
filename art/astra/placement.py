"""Generate private placements from the same dated extract as citygen. Metres, east/north."""
from pathlib import Path
from math import atan2, cos, degrees, radians
import gzip, json

root = Path(__file__).resolve().parent
out = root / 'target'
out.mkdir(exist_ok=True)
source = root.parents[1] / 'mapdata/source'
with gzip.open(sorted(source.glob('osm-central-baku-*.json.gz'))[-1]) as f:
    entries = json.load(f)['elements']
phi = radians(40.37)
ky = 111132.954 - 559.822*cos(2*phi) + 1.175*cos(4*phi)
kx = 111412.84*cos(phi) - 93.5*cos(3*phi)
nodes = {e['id']: ((e['lon']-49.8425)*kx, (e['lat']-40.37)*ky)
         for e in entries if e['type']=='node'}
ways = {e['id']: e for e in entries if e['type']=='way'}

def line(key):
    return [nodes[i] for i in ways[key]['nodes']]

def centre(points):
    return tuple(sum(values)/len(values) for values in zip(*points))

def record(name, point, turn, replaces, **extra):
    x,y = point
    return dict(name=name, lat=round(40.37+y/ky,8), lon=round(49.8425+x/kx,8),
                turn=round(turn%360,3), replaces=replaces, **extra)

# Circumcentre of three widely separated drum points. The base of the fin is off-centre.
ring = line(299418016)
assert len(ring)==17 and ring[0]==ring[-1]
x,y = ring[0]
u,v = ring[5]
w,t = ring[11]
a,b,c,d = u-x,v-y,w-x,t-y
e,f = (a*a+b*b)/2,(c*c+d*d)/2
cx,cy = x+(e*d-b*f)/(a*d-b*c),y+(a*f-e*c)/(a*d-b*c)
fx,fy = centre(ring[8:10])
# Local fin is +X. Seen from the south, the fin appears to the right.
tower = record('MaidenTower',(cx,cy),degrees(atan2(fx-cx,fy-cy))+90,[299418016])
roads = [1070396092,1070396089]
assert all(ways[k]['tags']['tunnel']=='building_passage' for k in roads)
left,right = [centre(line(k)) for k in roads]
assert abs(right[0]-left[0]-9.64)<.1 and abs(left[1]-right[1])<.3
origin = centre([left,right])
assert min(abs(p[0]-origin[0])+abs(p[1]-origin[1]) for p in line(1502989778))<4
gate = record('DoubleGates',origin,0,[],partial_way=1502989778,cut_width_m=33,
              passage_ways=roads,arch_centres_m=[-4.82,4.82],clear_width_m=4.10)
# The list of the Old City (tools/oldcity.py) names the tower too, then it is not here.
city = root.parent/'oldcity/places.json'
twice = any(x['name']=='MaidenTower' for x in json.loads(city.read_text()))
data = json.dumps([gate] if twice else [tower,gate],ensure_ascii=False,indent=2)+'\n'
(out/'landmarks.json').write_text(data)
print(data)
