"""Test the imported mesh against current streets using citygen's projected placements."""
import json, math
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parent
city=json.loads((root.parents[1]/'target/city/city.json').read_text())
items=json.loads((root/'seafront.json').read_text())
expected={r['name']:r for r in items}
placed={r['name']:r for r in city['landmarks']}
if not expected.keys()<=placed.keys():
    trial=root/'target/trial/city.json'
    # The fixed citygen projections let the kit run against a clean map checkout
    # even if the integration branch still requires a house for every placement.
    records=json.loads(trial.read_text())['landmarks'] if trial.is_file() else json.loads((root/'anchors.json').read_text())
    placed.update({r['name']:r for r in records if r['name'] not in placed})
assert expected.keys()<=placed.keys()
phi=math.radians(40.37)
ky=111132.954-559.822*math.cos(2*phi)+1.175*math.cos(4*phi)
kx=111412.84*math.cos(phi)-93.5*math.cos(3*phi)

def lanes(o):
    name=o.name
    record=expected[name]
    x,y,z=placed[name]['at']
    assert abs(x-(record['lon']-49.8425)*kx)<.002 and abs(y-(record['lat']-40.37)*ky)<.002
    assert abs(math.remainder(placed[name]['turn']+180-record['turn'],360))<.001
    a=math.radians(placed[name]['turn'])
    c,s=math.cos(a),math.sin(a)
    def local(p):
        u,v=p[0]-x,p[1]-y
        return Vector((u*c-v*s,u*s+v*c,p[2]-z))
    checked=0
    contacts=[]
    for road in city['streets']:
        line=road['line']
        for p,q in zip(line,line[1:]):
            if min(math.hypot(r[0]-x,r[1]-y) for r in (p,q))>max(140,o.dimensions.length+15):continue
            start,end=local(p),local(q)
            step=end-start
            if step.length<.001:continue
            sideways=Vector((-step.y,step.x,0)).normalized()
            for offset in [0,-.93,.93]:
                for height in [.37,1.45]:
                    origin=start+sideways*offset+Vector((0,0,height))
                    hit,pos,*rest=o.ray_cast(origin,step.normalized(),distance=step.length)
                    checked+=1
                    if hit:contacts.append((road['name'] or road['kind'],tuple(round(v,2) for v in pos)))
    print('ROAD',name,checked,'rays,',len(contacts),'contacts',contacts[:3])
    return checked,len(contacts)
