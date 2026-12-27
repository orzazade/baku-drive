"""The lap of the story (STORY.md): python3 tools/film/lap.py <out.json>. The way by road through the seven marks, and where on it they lie."""
import sys, math, heapq, json
import roads
S=roads.STREETS; COST={'motorway':.7,'trunk':.7,'primary':.75,'secondary':.85,'tertiary':1.0}
N=[]; ID={}
for i,s in enumerate(S):
    for k in range(len(s['line'])): ID[(i,k)]=len(N); N.append((i,k))
P=[S[i]['line'][k] for i,k in N]
G=[[] for _ in N]
for i,s in enumerate(S):
    f=COST.get(s['kind'].replace('_link',''),1.5)
    for k in range(len(s['line'])-1):
        a,b=ID[(i,k)],ID[(i,k+1)]; d=math.dist(P[a][:2],P[b][:2])*f
        G[a].append((b,d))
        if not s.get('one_way'): G[b].append((a,d))
C={}
for n,p in enumerate(P): C.setdefault((int(p[0]//8),int(p[1]//8)),[]).append(n)
for n,p in enumerate(P):
    for dx in (-1,0,1):
        for dy in (-1,0,1):
            for m in C.get((int(p[0]//8)+dx,int(p[1]//8)+dy),[]):
                if N[m][0]!=N[n][0] and abs(P[m][2]-p[2])<1.5:
                    d=math.dist(P[m][:2],p[:2])
                    if d<6: G[n].append((m,d+.5))
def near(x,y,big=True): return min((n for n in range(len(P)) if not big or S[N[n][0]]['kind'].replace('_link','') in COST),key=lambda n:(P[n][0]-x)**2+(P[n][1]-y)**2)
def path(a,b):
    D={a:0};B={};Q=[(0,a)]
    while Q:
        d,n=heapq.heappop(Q)
        if n==b: break
        if d>D[n]: continue
        for m,w in G[n]:
            if d+w<D.get(m,1e18): D[m]=d+w; B[m]=n; heapq.heappush(Q,(d+w,m))
    if b not in D: return None
    o=[b]
    while o[-1]!=a: o.append(B[o[-1]])
    return [P[n] for n in o[::-1]]
M=[(-560,-770),(-449,-428),(863,421),(2113,2905),(6542,6661),(-1540,6582),(-1351,-1038),(-1050,-1377)]
out=[]; marks=[]
ids=[near(*m) for m in M]
for a,b in zip(ids,ids[1:]):
    w=path(a,b); print('leg', None if not w else round(sum(math.dist(p[:2],q[:2]) for p,q in zip(w,w[1:]))), [round(v) for v in P[a][:2]],'->',[round(v) for v in P[b][:2]])
    marks.append(P[b]); out+=[p for p in (w or [P[a],P[b]])]
# A detour round a block to come to a mark from the right side is no part of the line he drew: where the way comes back to itself it is cut short.
even=[out[0]]
for p in out[1:]:
    while math.dist(p[:2],even[-1][:2])>25:
        a=even[-1]; t=20/math.dist(p[:2],a[:2]); even.append([a[k]+(p[k]-a[k])*t for k in range(3)])
i=0; clean=[]
while i<len(even):
    clean.append(even[i]); back=[j for j in range(i+12,min(i+420,len(even))) if math.dist(even[j][:2],even[i][:2])<45]
    i=back[-1] if back else i+1
marks=[min(clean,key=lambda q:math.dist(q[:2],m)) for m in M[1:]]
print('lap %.1f km'%(sum(math.dist(p[:2],q[:2]) for p,q in zip(clean,clean[1:]))/1000))
json.dump(dict(way=clean,marks=marks),open(sys.argv[1],'w'))
