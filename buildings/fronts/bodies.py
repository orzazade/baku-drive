"""Closed bodies for the rich Stalin fronts: turned posts, extruded profiles, arches, carved plates."""
from contextlib import contextmanager
from math import sin,cos,pi,atan2,sqrt,radians
import mesh
from mesh import box,face,finish

@contextmanager
def moved(turn=0,x=0,y=0,z=0,flip=None):
    """Everything made inside is turned about the upright axis, then shifted.
    flip=a mirrors on the diagonal through (a,0): the front of a corner becomes its side."""
    p0,i0=len(mesh.verts),len(mesh.indices)
    yield
    c,s=round(cos(radians(turn)),12),round(sin(radians(turn)),12)
    for i in range(p0,len(mesh.verts)):
        a,b,d=mesh.verts[i]
        if flip is not None: a,d=flip+d,a-flip
        mesh.verts[i]=(a*c+d*s+x,b+y,d*c-a*s+z)
    if flip is not None:
        for i in range(i0,len(mesh.indices)):
            mesh.indices[i]=mesh.indices[i][::-1]

def turned(k,x,z,levels,n=8,phase=0.):
    """Turned stone. levels: (height, radius) from below."""
    def p(j,l):
        y,r=l
        a=2*pi*(j+phase)/n
        return (x+r*cos(a),y,z+r*sin(a))
    for a,b in zip(levels,levels[1:]):
        for j in range(n):
            face(k,[p(j,a),p(j,b),p(j+1,b),p(j+1,a)])
    for j in range(1,n-1):
        lo,hi=levels[0],levels[-1]
        face(k,[p(0,lo),p(j,lo),p(j+1,lo)])
        face(k,[p(0,hi),p(j+1,hi),p(j,hi)])

def triangles(q):
    """Ear clipping. q: (a,b) counter-clockwise, no holes."""
    idx=list(range(len(q)))
    out=[]
    def side(a,b,c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    while len(idx)>3:
        best=None
        for i in range(len(idx)):
            u,v,w=idx[i-1],idx[i],idx[(i+1)%len(idx)]
            a,b,c=q[u],q[v],q[w]
            s=side(a,b,c)
            if s<=1e-9: continue
            if any(min(side(a,b,q[t]),side(b,c,q[t]),side(c,a,q[t]))>=-1e-12 for t in idx if t not in (u,v,w)): continue
            long=max((a[0]-c[0])**2+(a[1]-c[1])**2,1e-9)
            if best is None or s/long>best[0]: best=(s/long,i,(u,v,w))
        assert best,q
        out.append(best[2])
        idx.pop(best[1])
    out.append(tuple(idx))
    return out

def outward(profile):
    """(height, depth) points as a loop that climbs at the front."""
    area=sum(p[1]*q[0]-q[1]*p[0] for p,q in zip(profile,profile[1:]+profile[:1]))
    return profile if area>0 else profile[::-1]

def prism(k,profile,a,b,ends='lr',back=True):
    """The profile (height, depth) pulled from x=a to x=b."""
    q=outward(profile)
    for p,r in zip(q,q[1:]+q[:1]):
        if not back and p[1]==r[1]==min(t[1] for t in q): continue
        face(k,[(a,*p),(b,*p),(b,*r),(a,*r)])
    if ends:
        for t in triangles([(d,h) for h,d in q]):
            if 'l' in ends: face(k,[(a,*q[i]) for i in t])
            if 'r' in ends: face(k,[(b,*q[i]) for i in t[::-1]])

def round_corner(k,profile,out):
    """The same profile taken round a right corner: from the plane x=0 to the plane z=-out."""
    q=outward(profile)
    def at(p,j):
        h,d=p
        return [(0,h,d),(out+d,h,d),(out+d,h,-out)][j]
    for p,r in zip(q,q[1:]+q[:1]):
        for j in (0,1):
            face(k,[at(p,j),at(p,j+1),at(r,j+1),at(r,j)])
    for t in triangles([(d,h) for h,d in q]):
        face(k,[at(q[i],0) for i in t])
        face(k,[at(q[i],2) for i in t[::-1]])

def curve(r,h,n=12):
    """An arch from left to right, centre at 0. h=r is round, more is pointed."""
    c=(h*h-r*r)/(2*r)
    end=atan2(h,-c)
    m=n//2
    left=[(c+(r+c)*cos(pi+(end-pi)*j/m),(r+c)*sin(pi+(end-pi)*j/m)) for j in range(m+1)]
    left[0],left[-1]=(-r,0.),(0.,h)
    return left+[(-x,y) for x,y in left[-2::-1]]

def arches(k,a,b,spring,top,front,back,holes,n=12,uv=None,ends='lr',lid=True):
    """A wall on arches. holes: (centre, half width, rise). Below the springing it is open."""
    line=[(a,spring)]
    for c,r,h in holes:
        line+=[(c+x,spring+y) for x,y in curve(r,h,n)]
    line.append((b,spring))
    line=[p for i,p in enumerate(line) if not i or abs(p[0]-line[i-1][0])>1e-6]
    def plate(pts):
        if uv: face(uv[0],pts,[uv[1](x,y) for x,y,_ in pts])
        else: face(k,pts)
    for (x,y),(u,v) in zip(line,line[1:]):
        plate([(x,y,front),(u,v,front),(u,top,front),(x,top,front)])
        face(k,[(u,v,back),(x,y,back),(x,top,back),(u,top,back)])
        face(k,[(x,y,back),(u,v,back),(u,v,front),(x,y,front)])
        if lid: face(k,[(x,top,front),(u,top,front),(u,top,back),(x,top,back)])
    if 'l' in ends: face(k,[(a,spring,back),(a,spring,front),(a,top,front),(a,top,back)])
    if 'r' in ends: face(k,[(b,spring,front),(b,spring,back),(b,top,back),(b,top,front)])

def ribbon(k,c,r,h,w,spring,foot,back,front,n=12,inner=0.):
    """A moulding that follows an arch and its jambs. inner: how far it starts from the edge."""
    def way(o):
        pts=[(c+x,spring+y) for x,y in curve(r+o,h+o*1.12,n)]
        return ([(c-r-o,foot)] if foot<spring else [])+pts+([(c+r+o,foot)] if foot<spring else [])
    i,o=way(inner),way(inner+w)
    P=lambda p,z:(*p,z)
    for a,b,d,e in zip(i,i[1:],o,o[1:]):
        face(k,[P(a,front),P(b,front),P(e,front),P(d,front)])
        face(k,[P(a,back),P(b,back),P(b,front),P(a,front)])
        face(k,[P(d,front),P(e,front),P(e,back),P(d,back)])
        if back: face(k,[P(b,back),P(a,back),P(d,back),P(e,back)])
    for l,m in ((o[0],i[0]),(i[-1],o[-1])):
        face(k,[P(l,back),P(m,back),P(m,front),P(l,front)])

def hole(tile,W,H,c,r,h,b,spring,depth,reveal,v0=0.,span=None,n=14):
    """The wall of a bay with one arched opening, flush at z=0, reveals going back."""
    A=W/2
    span=span or H
    T=lambda x,y:(x/W+.5,(y-v0)/span)
    def field(p):
        face(tile,[(x,y,0) for x,y in p],[T(x,y) for x,y in p])
    if c-r>-A+1e-6: field([(-A,0),(c-r,0),(c-r,H),(-A,H)])
    if c+r<A-1e-6: field([(c+r,0),(A,0),(A,H),(c+r,H)])
    if b>0: field([(c-r,0),(c+r,0),(c+r,b),(c-r,b)])
    pts=[(c+x,spring+y) for x,y in curve(r,h,n)]
    for (x,y),(u,v) in zip(pts,pts[1:]):
        field([(x,y),(u,v),(u,H),(x,H)])
    ring=[(c-r,b)]+pts+[(c+r,b)]
    for (x,y),(u,v) in zip(ring,ring[1:]):
        face(reveal,[(x,y,-depth),(u,v,-depth),(u,v,0),(x,y,0)])
    if b>0: face(reveal,[(c-r,b,0),(c+r,b,0),(c+r,b,-depth),(c-r,b,-depth)])

def rosette(k,x,y,z,r,d=.03,n=8,wide=1.,inner=.47):
    """A carved star, closed at the back."""
    p=[]
    for j in range(2*n):
        a=pi*j/n
        s=r*(1 if j%2==0 else inner)
        p.append((x+s*wide*cos(a),y+s*sin(a),z))
    for j in range(2*n):
        a,b=p[j],p[(j+1)%(2*n)]
        face(k,[a,b,(x,y,z+d)])
        face(k,[b,a,(x,y,z)])

def carving(x,y,z,w,h,ground,relief,deep=.022):
    """A carved plate: rosettes and leaves inside a raised frame. x,y: its middle."""
    s=.028
    box(ground,x,y-h/2,z+.006,w,h,.012)
    f=z+.006+deep
    for side in (-1,1):
        box(relief,x+side*(w-s)/2,y-h/2,f,s,h,deep)
        box(relief,x,y+side*(h-s)/2-s/2,f,w-2*s,s,deep)
    m=max(1,round((w-2*s)/(h-2*s)/1.15))
    c=(w-2*s)/m
    R=min(c,h-2*s)*.43
    for j in range(m):
        # A flower in a ring of eight leaves.
        u=x+(j+.5-m/2)*c
        rosette(relief,u,y,z+.006,R*.56,deep*1.5,6,1.,.62)
        for i in range(8):
            t=pi*(i+.5)/4
            rosette(relief,u+R*.84*cos(t),y+R*.84*sin(t),z+.006,R*.23,deep,2,1.,.62)
    for j in range(m+1):
        u=x+(j-m/2)*c
        q=u+(R*.3 if j==0 else -R*.3 if j==m else 0)
        for side in (-1,1):
            rosette(relief,q,y+side*(h/2-s-R*.32),z+.006,R*.31,deep,3)

def sound(points,index,free,repeat=0):
    """Closed bodies: every edge is used once each way, or lies where free() says it may be open.
    No two plates that look the same way share a plane and a place, unless both are buried in stone.
    repeat: the width at which the next copy follows, 0 for none. Returns three lists of bad spots,
    the last one for bodies turned inside out."""
    import numpy as np
    p=np.asarray(points,'f8')
    key=np.round(p*2e4).astype(np.int64)
    _,first,at=np.unique(key,axis=0,return_index=True,return_inverse=True)
    t=at.reshape(-1)[index]
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
    way=np.where(e[:,0]<e[:,1],1,-1)
    u,inv=np.unique(np.sort(e,axis=1),axis=0,return_inverse=True)
    total=np.bincount(inv.reshape(-1),weights=way)
    a,b=p[first[u[:,0]]],p[first[u[:,1]]]
    open_=[(x.round(3).tolist(),y.round(3).tolist()) for x,y in zip(a[total!=0],b[total!=0]) if not free(x,y)]
    v=p[index]
    # Which triangles belong together, and whether a closed body holds room or the lack of it.
    root=np.arange(len(first))
    while True:
        low=root[t].min(1)
        new=root.copy()
        for j in range(3): np.minimum.at(new,t[:,j],low)
        new=new[new]
        if (new==root).all(): break
        root=new
    room=np.bincount(root[t[:,0]],weights=(v[:,0]*np.cross(v[:,1],v[:,2])).sum(1)/6,minlength=len(first))
    broken=set(root[u[total!=0][:,0]].tolist())
    inside=[p[first[i]].round(3).tolist() for i in np.flatnonzero(room<-1e-9) if i not in broken]
    n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    size=np.linalg.norm(n,axis=1)
    n/=size[:,None]
    d=(n*v[:,0]).sum(1)
    twice=[]
    # Neighbouring rounding cells are searched too, so nothing slips through between two of them.
    plane={}
    for i,(q,o) in enumerate(zip(np.round(n*250).astype(int),d)):
        plane.setdefault((*q,int(round(o*500))),[]).append(i)
    for (*q,o),group in plane.items():
        group=group+plane.get((*q,o+1),[])
        if len(group)<2: continue
        g=np.array(group)
        axis=np.argmax(abs(n[g[0]]))
        w=np.delete(v[g],axis,2)
        spots=lambda w: np.concatenate([w.mean(1),w.mean(1)*.4+w[:,0]*.6,w.mean(1)*.4+w[:,1]*.6,w.mean(1)*.4+w[:,2]*.6])
        mid,mid3=spots(w),spots(v[g])
        for j,tri in enumerate(w):
            s=[(tri[(m+1)%3,0]-tri[m,0])*(mid[:,1]-tri[m,1])-(tri[(m+1)%3,1]-tri[m,1])*(mid[:,0]-tri[m,0]) for m in range(3)]
            s=np.array(s)*np.sign((tri[1,0]-tri[0,0])*(tri[2,1]-tri[0,1])-(tri[1,1]-tri[0,1])*(tri[2,0]-tri[0,0]))
            hit=(s>1e-6).all(0)
            hit[j::len(g)]=False
            for m in np.flatnonzero(hit):
                k=m%len(g)
                if abs(d[g[k]]-d[g[j]])<1e-3:
                    twice.append((mid3[m],n[g[k]]))
    # Buried or not: how often the bodies wrap round a point 1.5 mm in front of the plate.
    # The open skin of the wall is left out, it holds no room.
    seen=[]
    shut=~np.isin(root[t[:,0]],list(broken)) if not repeat else np.ones(len(v),bool)
    w=np.concatenate([v[shut]+[j*repeat,0,0] for j in ((-1,0,1) if repeat else (0,))])
    for q,m in twice:
        a,b,c=(w[:,i]-(q+m*.0015) for i in range(3))
        x,y,z=(np.linalg.norm(i,axis=1) for i in (a,b,c))
        top=(a*np.cross(b,c)).sum(1)
        low=x*y*z+(a*b).sum(1)*z+(b*c).sum(1)*x+(c*a).sum(1)*y
        if np.arctan2(top,low).sum()/(2*np.pi)<.75: seen.append(q.round(3).tolist())
    return open_,seen,inside
