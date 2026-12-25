"""Survey in citygen metres. Angles are local +X counterclockwise from east."""
from math import cos, sin, radians, atan2, hypot
from pathlib import Path
import json, gzip

root = Path(__file__).resolve().parent
source = root.parents[1] / 'mapdata/source'
phi = radians(40.37)
kx = 111412.84*cos(phi) - 93.5*cos(3*phi)
ky = 111132.954 - 559.822*cos(2*phi) + 1.175*cos(4*phi)
# Bearing, OSM ids. The order of the palace elements is also their modelling order.
sites = {
    'Ismailiyya': (205.2, [153876715]),
    'CityHall': (-105.3, [153876698]),
    'Philharmonic': (-117.5, [152190848]),
    'NizamiMuseum': (-71.3, [2072749]),
    'OperaTheatre': (24, [179120734]),
    'DramaTheatre': (108, [174900796]),
    'ShirvanshahPalace': (0, [1311487140,299450764,299450765,1311487144,1311487151,1311487146]),
    'MuhammadMosque': (141, []),
    'JumaMosque': (76, [299418024]),
    'SabunchuStation': (18, [195589273]),
    'StationHall': (-67.1, [3983639]),
    'TazaPirMosque': (185.3, [174900792]),
    'GuliyevHouse': (15.2, []),
}
# Houses the map does not know, in metres: from the photo's place, the walls across the streets and the middle of the streets.
# Each gets a number of its own, so the city builder can treat it like any other house.
outlines = {
    'GuliyevHouse': [(-987.6,187.4),(-975.1,190.8),(-979.3,212.9),(-991.35,209.0)],
}

def centre(points):
    return tuple((min(p)+max(p))/2 for p in zip(*points))

def survey():
    with gzip.open(source/'osm-central-baku-2026-12-23.json.gz') as f:
        elements = json.load(f)['elements']
    nodes = {e['id']: ((e['lon']-49.8425)*kx,(e['lat']-40.37)*ky)
             for e in elements if e['type']=='node'}
    ways = {e['id']: e['nodes'] for e in elements if e['type']=='way'}
    relations = {e['id']: e['members'] for e in elements if e['type']=='relation'}
    result = {}
    for name,(angle,ids) in sites.items():
        c,s = cos(radians(angle)),sin(radians(angle))
        def rotate(x,y): return x*c+y*s,y*c-x*s
        def ring(key):
            ids = ways[key]
            assert ids[0]==ids[-1]
            return [rotate(*nodes[i]) for i in ids[:-1]]
        outer,holes = [],[]
        for key in ids:
            if key in relations:
                for member in relations[key]:
                    (outer if member['role']=='outer' else holes).append(ring(member['ref']))
            else:
                outer.append(ring(key))
        if name in outlines: outer = [[rotate(*q) for q in outlines[name]]]
        if outer:
            x,y = centre(sum(outer,[]))
        else:
            # Sinig Gala has a POI only (OSM node 5004580825). Clear the supplemental shed.
            x,y = rotate((49.83467-49.8425)*kx,(40.36539-40.37)*ky)
        item = dict(name=name,lat=round(40.37+(x*s+y*c)/ky,8),
                    lon=round(49.8425+(x*c-y*s)/kx,8),turn=round((180-angle)%360,4),
                    replaces=ids or [9000000001+i for i,n in enumerate(outlines) if n==name],clear_m=0 if outer else 12)
        if name in outlines: item['outline'] = [[round(40.37+b/ky,8),round(49.8425+a/kx,8)] for a,b in outlines[name]]
        assert 40.355<item['lat']<40.385 and 49.820<item['lon']<49.865
        def local(rings): return [[(a-x,b-y) for a,b in p] for p in rings]
        result[name] = item,local(outer),local(holes)
    return result

def manifest(trial=False):
    places = [data[0] for name,data in survey().items() if trial or (root/(name+'.glb')).exists()]
    dest = root/('target/landmarks.json' if trial else 'places.json')
    dest.parent.mkdir(exist_ok=True)
    tmp = dest.with_suffix('.tmp')
    tmp.write_text(json.dumps(places,indent=2)+'\n')
    tmp.replace(dest)
    print('Placed',len(places),'buildings in',dest)

if __name__=='__main__':
    import sys
    manifest('--trial' in sys.argv)
