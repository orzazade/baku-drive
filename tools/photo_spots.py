"""Where to take photos of the big houses nobody photographed: the fewest spots on streets from which each shows one long wall freely, within 80 m.
python3 tools/photo_spots.py  (after tools/citygen/check.zsh, it reads target/city) writes mapdata/shots/: spots.csv (panoramas), shots.csv (one ordinary photo per house), spots.kml.
python3 tools/photo_spots.py more  leaves that list and its numbers alone and writes the big houses it does not have to spots-more.csv and shots-more.csv, with numbers that go on."""
import csv,glob,json,math,collections,heapq,os,sys
from multiprocessing import Pool
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
H=json.load(open('target/city/houses.json')); R=json.load(open('target/city/roads.json')); C=20.0
import os
# Houses that somebody can read soon, or has read, need no new photo: near sheets, and far ones where the wall was really seen.
sheet={}; seen_=set(); read=set()
for l in open('mapdata/fronts/sheets.jsonl'): x=json.loads(l); sheet[x['sheet']]=x
for f in glob.glob('mapdata/fronts/read/*.jsonl'):
    for l in open(f):
        if l.strip():
            r=json.loads(l); read.add(r['wall'])
            if r.get('see') in('good','part') and r['wall'] in sheet: seen_.add(sheet[r['wall']]['house'])
want=seen_|{x['house'] for k,x in sheet.items() if k not in read and not x.get('far')}; far=set()
E=collections.defaultdict(list)
for h in H:
    for r in h['rings']:
        for a,b in zip(r,r[1:]+r[:1]):
            for i in range(int(min(a[0],b[0])//C),int(max(a[0],b[0])//C)+1):
                for j in range(int(min(a[1],b[1])//C),int(max(a[1],b[1])//C)+1): E[i,j].append((a[0],a[1],b[0],b[1],h['id']))
G=collections.defaultdict(list); P=[]; seen=set()
for r in R:
    if r.get('level',0)!=0: continue
    left=0.0
    for a,b in zip(r['line'],r['line'][1:]):
        d=math.dist(a[:2],b[:2]); t=left
        while t<d:
            p=(a[0]+(b[0]-a[0])*t/d,a[1]+(b[1]-a[1])*t/d); k=(int(p[0]//12),int(p[1]//12))
            if k not in seen: seen.add(k); G[int(p[0]//40),int(p[1]//40)].append(len(P)); P.append((p,r['kind'].split('_')[0]))
            t+=12
        left=t-d
def free(e,m,own):
    n=int(math.dist(e,m)//10)+1; cells={(int((e[0]+(m[0]-e[0])*k/n)//C),int((e[1]+(m[1]-e[1])*k/n)//C)) for k in range(n+1)}
    for c in cells:
        for x1,y1,x2,y2,i in E.get(c,()):
            if i==own: continue
            if ((m[0]-e[0])*(y1-e[1])-(m[1]-e[1])*(x1-e[0]))*((m[0]-e[0])*(y2-e[1])-(m[1]-e[1])*(x2-e[0]))<0 and ((x2-x1)*(e[1]-y1)-(y2-y1)*(e[0]-x1))*((x2-x1)*(m[1]-y1)-(y2-y1)*(m[0]-x1))<0: return False
    return True
def eyes(h):
    out={}
    for w in sorted(h['walls'],key=lambda w:-math.dist(w[:2],w[2:]))[:2]:
        l=math.dist(w[:2],w[2:]); f=((w[3]-w[1])/l,-(w[2]-w[0])/l); q=[(w[0]+(w[2]-w[0])*t+f[0]*.3,w[1]+(w[3]-w[1])*t+f[1]*.3) for t in(.2,.5,.8)]; c=(int(q[1][0]//40),int(q[1][1]//40))
        for i in(-2,-1,0,1,2):
            for j in(-2,-1,0,1,2):
                for k in G.get((c[0]+i,c[1]+j),()):
                    p=P[k][0]; d=math.dist(p,q[1])
                    if 6<d<80 and ((p[0]-q[1][0])*f[0]+(p[1]-q[1][1])*f[1])/d>.45 and k not in out and all(free(p,m,h['id']) for m in q): out[k]=(q[1],l)
    return out
MORE=sys.argv[1:]==['more']; old=list(csv.DictReader(open('mapdata/shots/shots.csv'))) if MORE else []; have={str(x['house']) for x in old}; last=max([int(x['spot']) for x in old],default=0)
B=[h for h in H if str(h['id']) not in have and not h.get('photo') and h['id'] not in want and h['id'] not in far and h['walls'] and h['top']-h['base']>=8.5]
AREAS={'Old City':(-680,-750),'Nizami, 28 May':(600,600),'Khatai':(2520,1450),'Ganjlik':(600,3200),'Narimanov':(2650,3450),'Nasimi':(50,2350),'Dernegul':(1900,5850),'Yasamal':(-2700,850),
    'Yeni Yasamal':(-4300,2500),'20 Yanvar':(-3100,4150),'North-west':(-3300,6400),'North':(500,6900),'Bayil':(-500,-2550),'Badamdar':(-2800,-2900),'Heydar Aliyev Avenue':(4600,4450),'Olympic Stadium':(6200,6000),
    'Neftchilar':(8700,4350),'Ahmadli':(9300,850),'White City':(4100,1500),'Zigh road':(7000,300)}
if __name__=='__main__':
    with Pool(5) as pool: V=pool.map(eyes,B,chunksize=50)
    by=collections.defaultdict(set)
    for n,v in enumerate(V):
        for k in v: by[k].add(n)
    done=set(); q=[(-len(v),k) for k,v in by.items()]; heapq.heapify(q); pick=[]
    while q:
        c,k=heapq.heappop(q); new=by[k]-done
        if not new: continue
        if len(new)<-c: heapq.heappush(q,(-len(new),k)); continue
        done|=new; pick.append((k,sorted(new)))
    deg=lambda p:(round(40.37+p[1]/111041.76,6),round(49.8425+p[0]/84931.25,6))
    area=lambda p:min(AREAS,key=lambda a:math.dist(AREAS[a],p))
    spots,shots=[],[]
    for i,(k,new) in enumerate(pick,last+1):
        p=P[k][0]; la,lo=deg(p); a=area(p); spots.append([i,a,la,lo,len(new)])
        for n in new:
            m,l=V[n][k]; h=B[n]; d=math.dist(p,m); tall=h['top']-h['base']
            half=lambda s:math.degrees(math.atan(s/2/d))
            shots.append([i,a,la,lo,round(math.degrees(math.atan2(m[0]-p[0],m[1]-p[1]))%360,1),round(90+math.degrees(math.atan((tall/2-2)/d)),1),round(min(100,max(35,2.4*max(half(l),half(tall))))),round(d),round(tall),h['id']])
    def save(name,head,rows):
        with open(f'mapdata/shots/{name}'.replace('.csv','-more.csv' if MORE else '.csv'),'w',newline='') as f: w=csv.writer(f); w.writerow(head); w.writerows(rows)
    save('spots.csv',['spot','area','lat','lon','houses'],spots)
    save('shots.csv',['spot','area','lat','lon','heading','tilt','field_of_view','metres_away','house_height','house'],shots)
    if MORE: print(len(spots),'more spots for',len(shots),'of',len(B),'houses'); print(len(have&{str(h['id']) for h in H if h.get('photo')}),'houses of the old list have photos now'); sys.exit()
    with open('mapdata/shots/spots.kml','w') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>Photo spots</name>\n')
        for a in AREAS:
            own=[s for s in spots if s[1]==a]
            if own: f.write(f'<Folder><name>{a}</name>'+''.join(f'<Placemark><name>{s[0]}</name><description>{s[4]} houses</description><Point><coordinates>{s[3]},{s[2]}</coordinates></Point></Placemark>\n' for s in own)+'</Folder>\n')
        f.write('</Document></kml>\n')
    half=0; n=0
    for s in spots:
        n+=1; half+=s[4]
        if half*2>=len(shots): break
    print(len(B),'big houses without a photo;',len(shots),'can be seen from',len(spots),'spots, half of them from the first',n)
    print(', '.join(f'{a} {c}' for a,c in collections.Counter(s[1] for s in spots).most_common()))
