"""Use citygen's dated OSM frame. Angles below are local +X counterclockwise from east."""
from math import radians, degrees, atan2, cos, sin
from pathlib import Path
import gzip,json

root=Path(__file__).resolve().parent
with gzip.open(root.parents[1]/'mapdata/source/osm-central-baku-2026-12-23.json.gz') as f:
    entries=json.load(f)['elements']
phi=radians(40.37)
ky=111132.954-559.822*cos(2*phi)+1.175*cos(4*phi)
kx=111412.84*cos(phi)-93.5*cos(3*phi)
nodes={e['id']:((e['lon']-49.8425)*kx,(e['lat']-40.37)*ky) for e in entries if e['type']=='node'}
ways={e['id']:e for e in entries if e['type']=='way'}
def points(key):
    return [nodes[i] for i in ways[key]['nodes']]

def rotate(p,angle):
    a=radians(angle)
    x,y=p
    return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)

def centre(key,angle=0):
    p=[rotate(v,-angle) for v in points(key)]
    return rotate([(min(v)+max(v))/2 for v in zip(*p)],angle)

def direction(key,i=0):
    (x,y),(u,v)=points(key)[i:i+2]
    return degrees(atan2(v-y,u-x))

def record(name,p,angle,replace=()):
    x,y=p
    lat,lon=40.37+y/ky,49.8425+x/kx
    assert 40.355<=lat<=40.385 and 49.820<=lon<=49.865
    return dict(name=name,lat=round(lat,8),lon=round(lon,8),turn=round((180-angle)%360,5),replaces=list(replace))

# The extract omits standalone tourism nodes. Align the derrick to the adjacent path.
sites=[record('ParachuteTower',((49.844-49.8425)*kx,(40.36857-40.37)*ky),direction(360221005)),
       record('MughamCentre',centre(152191003),90,[152191003])]

sites.extend([record('Carousel',centre(451796958),7.5,[451796958]),
              record('LittleVenice',centre(356483868),0)])

axis=direction(1124802924)
sites.extend([record('YachtClub',centre(299177305),0,[299177305,299177306]),
              record('FunicularLower',centre(153134223),axis+90,[153134223])])

a,b=points(1124802924)
car_position=tuple((x+y)/2 for x,y in zip(a,b))
sites.extend([record('FunicularUpper',centre(153134123),axis+90,[153134123]),
              record('FunicularCar',car_position,axis-90)])

sites.extend([record('FunicularTrack',car_position,axis-90),
              record('SeaPort',centre(25402557),direction(25402557),[25402557])])

sites.append(record('BahramGur',centre(133160752),axis+90))

def save():
    for item in sites:assert (root/(item['name']+'.glb')).is_file(),item
    stage=root/'target/seafront.json'
    stage.write_text(json.dumps(sites,indent=2)+'\n')
    stage.replace(root/'seafront.json')
    houses=[item for item in sites if item['replaces']]
    (root/'target/buildings-landmarks.json').write_text(json.dumps(houses,indent=2)+'\n')

if __name__=='__main__':save()
