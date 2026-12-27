"""How wood and leaves grow, in metres. Everything is numpy, so half a million leaves take seconds.

Wood:   branches grow towards points of free air (space colonisation), thickness follows what each branch
        carries: the cross-sections of the children add up to that of the parent.
Leaves: a small drawing of points and triangles per kind, set on the shoots many times, each one bent, folded,
        stretched and coloured by its own chance.
"""
import numpy as np
from math import tau

GOLDEN = 2.39996323
UP = np.array([0,0,1.])


def unit(a):
    a = np.asarray(a,float)
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)


def across(a):
    """Two directions square to each a, right-handed: x cross y = a."""
    ref = np.where(np.abs(a[...,2:3])<.9,np.array([0,0,1.]),np.array([1.,0,0]))
    x = unit(np.cross(ref,a))
    return x,np.cross(a,x)


def ease(x,a,b):
    t = np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)


class Mesh:
    """Lists of triangles with a normal, a colour and a place on the picture for every corner point."""
    def __init__(self):
        self.p,self.n,self.c,self.t,self.f,self.count = [],[],[],[],[],0

    def add(self,p,n,c,t,f):
        p = np.asarray(p,float).reshape(-1,3)
        assert np.isfinite(p).all(),'a point without a place'
        self.p.append(p); self.n.append(np.asarray(n,float).reshape(-1,3))
        c = np.asarray(c,float)
        self.c.append(c.reshape(-1,3) if c.size==p.size else np.broadcast_to(c,p.shape)); self.t.append(np.asarray(t,float).reshape(-1,2))
        self.f.append(np.asarray(f,int).reshape(-1,3)+self.count)
        self.count += len(p)

    def join(self):
        if len(self.p)!=1:
            if not self.p:
                return None
            for k in 'pnctf':
                setattr(self,k,[np.concatenate(getattr(self,k))])
        return self.p[0],self.n[0],self.c[0],self.t[0],self.f[0]


# ------------------------------------------------------------------ wood

class Frame:
    """The skeleton: points, each with the one it grew from."""
    def __init__(self,rng):
        self.rng = rng
        self.p,self.parent,self.free = [],[],[]

    def path(self,points,start=-1,free=True):
        """Hang a line of points on the point `start`. Returns the numbers of the new points."""
        ids = []
        for q in points:
            self.p.append(np.asarray(q,float)); self.parent.append(start); self.free.append(free)
            start = len(self.p)-1
            ids.append(start)
        return ids

    def limb(self,start,aim,length,step=.22,rise=0.,wander=.12,free=True):
        """A main limb: leaves in the direction aim, bends up (rise) and wanders a little."""
        q,a,out = self.p[start].copy(),unit(aim),[]
        drift = self.rng.normal(0,1,3)
        for _ in range(max(1,int(length/step))):
            drift = .75*drift+.66*self.rng.normal(0,1,3)
            a = unit(a+UP*rise*step+drift*wander*step)
            q = q+a*step
            out.append(q)
        return self.path(out,start,free)

    def side(self,limb,count,length,turn=.9,rise=.1,wander=.4,first=.35,flat=.6):
        """Side limbs along a limb, left and right in turn, shorter towards its end."""
        out = []
        for k in range(count):
            t = first+(1-first)*(k+self.rng.uniform(.1,.7))/count
            i = limb[min(len(limb)-1,int(t*len(limb)))]
            a = unit(self.p[i]-self.p[self.parent[i]])
            left = unit(np.cross(UP,a)+1e-6)*(1 if k%2 else -1)
            aim = a*np.cos(turn)+unit(left+np.array([0,0,self.rng.normal(0,flat)]))*np.sin(turn)
            out.append(self.limb(i,aim,length*(1.15-.6*t)*self.rng.uniform(.75,1.2),rise=rise,wander=wander))
        return out

    def reach(self,air,step=.16,sight=2.,near=.34,pull=(0,0,.1),jitter=.12,rounds=160,keep=.35):
        """Grow towards the points of free air until each has a twig close by. keep = how much a branch holds its own course."""
        air = np.asarray(air,float)
        p = np.array(self.p); parent = np.array(self.parent)
        free = np.array(self.free)
        course = np.zeros_like(p)
        ok = parent>=0
        course[ok] = unit(p[ok]-p[parent[ok]])
        pull = np.asarray(pull,float)
        best = np.full(len(air),1e9); who = np.zeros(len(air),int)
        def look(first):
            new = np.arange(first,len(p))[free[first:]]
            for part in np.array_split(new,max(1,len(new)//400)):
                if len(part)==0: continue
                d = np.linalg.norm(air[:,None]-p[part][None],axis=2)
                k = d.argmin(1); m = d[np.arange(len(air)),k]
                win = m<best
                best[win] = m[win]; who[win] = part[k[win]]
        look(0)
        kids = np.bincount(parent[parent>=0],minlength=len(p)).astype(int)
        for _ in range(rounds):
            alive = best>near
            air,best,who = air[alive],best[alive],who[alive]
            seen = best<sight
            if not seen.any():
                break
            want = np.zeros_like(p)
            np.add.at(want,who[seen],unit(air[seen]-p[who[seen]]))
            src = np.unique(who[seen])
            src = src[kids[src]<3]
            if not len(src): break
            w = unit(want[src])
            back = np.minimum(0,(w*course[src]).sum(1,keepdims=True))      # no branch turns back on itself
            a = unit(w-course[src]*back+course[src]*keep+pull+self.rng.normal(0,jitter,(len(src),3)))
            q = p[src]+a*step
            first = len(p)
            p = np.vstack((p,q)); parent = np.append(parent,src); free = np.append(free,np.ones(len(src),bool))
            course = np.vstack((course,a)); kids[src] += 1; kids = np.append(kids,np.zeros(len(src),int))
            look(first)
        self.p,self.parent,self.free = list(p),list(parent),list(free)

    def settle(self,girth,smooth=2,hold=0,tip=.0045):
        """Fix the thickness from the tips down and smooth the course. girth = radius of the trunk at the ground, tip = of a twig end.
        At a fork the cross-sections of the children add up to that of the parent. Along a branch every point adds a little
        wood for a side twig that was shed or is not drawn; that is what makes a branch thinner towards its end."""
        p,parent = np.array(self.p),np.array(self.parent)
        n = len(p)
        kids = np.bincount(parent[parent>=0],minlength=n)
        tips = np.zeros(n)
        tips[kids==0] = 1
        for i in range(n-1,0,-1):      # children always come after their parent
            if parent[i]>=0: tips[parent[i]] += tips[i]
        size = np.zeros(n); size[kids==0] = tip**2
        shed = max(0,girth**2-tips[0]*tip**2)/max(1,n-hold)
        size[hold:] += shed
        for i in range(n-1,0,-1):
            if parent[i]>=0: size[parent[i]] += size[i]
        self.r = girth*np.sqrt(size/size[0])
        self.tips,self.kids = tips,kids
        # The thickest child carries the line on.
        main = np.full(n,-1)
        for i in np.argsort(size,kind='stable'):
            if parent[i]>=0: main[parent[i]] = i
        main[:max(0,hold-1)] = np.arange(1,max(1,hold))          # the trunk stays the trunk, also past a thick limb
        for _ in range(smooth):
            m = np.flatnonzero((parent>=0)&(main>=0)&(np.arange(n)>=hold))
            p[m] = .5*p[m]+.25*(p[parent[m]]+p[main[m]])
        self.p,self.parent,self.main = p,parent,main
        self.course = np.zeros_like(p)
        ok = parent>=0
        self.course[ok] = unit(p[ok]-p[parent[ok]])
        lines = []
        for i in range(n):
            j = parent[i]
            if j>=0 and main[j]==i: continue
            line = [i]
            while main[line[-1]]>=0: line.append(main[line[-1]])
            lines.append((j,line))
        self.lines = lines
        return self


def loft(mesh,rings,colors,u0,u1,v,close=False):
    """Skin over rings of points (rows, around, 3). The seam is doubled for the picture. close = a lid on the end."""
    rows,k = rings.shape[:2]
    a = np.roll(rings,-1,1)-np.roll(rings,1,1)
    b = np.empty_like(rings)
    b[1:-1] = rings[2:]-rings[:-2]; b[0] = rings[1]-rings[0]; b[-1] = rings[-1]-rings[-2]
    n = unit(np.cross(a,b))
    wrap = np.arange(k+1)%k
    p,n,c = rings[:,wrap],n[:,wrap],colors[:,wrap]
    t = np.empty((rows,k+1,2))
    t[...,0] = u0+(u1-u0)*np.arange(k+1)/k; t[...,1] = np.asarray(v)[:,None]
    i = np.arange((rows-1)*(k+1)).reshape(rows-1,k+1)[:,:-1].ravel()
    f = np.concatenate((np.stack((i,i+1,i+k+2),1),np.stack((i,i+k+2,i+k+1),1)))
    mesh.add(p,n,c,t,f)
    if close:
        axis = unit(rings[-1].mean(0)-rings[-2].mean(0))
        m = np.vstack((rings[-1],rings[-1].mean(0)[None]))
        ang = tau*np.arange(k)/k
        um = (u0+u1)/2; w = min(.05,(u1-u0)*.4)
        t = np.vstack((np.stack((um+w*np.cos(ang),v[-1]+w*np.sin(ang)/4),1),[[um,v[-1]]]))
        j = np.arange(k)
        mesh.add(m,np.tile(axis,(k+1,1)),np.vstack((colors[-1],colors[-1].mean(0)[None])),t,np.stack((j,(j+1)%k,np.full(k,k)),1))


TALL = 6.       # metres of bark on the height of the picture
ROUND = 1.5     # metres of bark on one quarter of its width


def tube(mesh,path,radii,sides,tile,color,rng,rough=0.,close=False,shape=None,v0=None):
    """A round stem along a path. color(p) -> tint for each point. shape(angle, along, p) -> factor on the radius."""
    path,radii = np.asarray(path,float),np.asarray(radii,float)
    seg = np.diff(path,axis=0)
    d = unit(seg)
    axis = unit(np.vstack((d[:1],d[:-1]+d[1:],d[-1:])))
    x = np.empty_like(path)
    x[0] = across(axis[:1])[0][0]
    for i in range(1,len(path)):          # carried along, so nothing twists
        q = x[i-1]-axis[i]*(x[i-1]@axis[i])
        x[i] = q/np.linalg.norm(q)
    y = np.cross(axis,x)
    a = tau*np.arange(sides)/sides
    along = np.concatenate(([0],np.cumsum(np.linalg.norm(seg,axis=1))))
    f = np.ones((len(path),sides))
    if rough:
        f += rough*(np.sin(2*a+rng.uniform(0,6)+along[:,None]*1.3)*.5+np.sin(3*a+rng.uniform(0,6)-along[:,None]*2.1)*.35
                    +rng.normal(0,.35,(len(path),sides)))
    if shape is not None:
        f = f*shape(a,along,path)
    rings = path[:,None]+(radii[:,None]*f)[...,None]*(np.cos(a)[None,:,None]*x[:,None]+np.sin(a)[None,:,None]*y[:,None])
    c = color(rings)
    v = (rng.uniform(0,1) if v0 is None else v0)+along/TALL
    span = min(.244,tau*radii.max()/ROUND*.25)
    lo = tile*.25+.003+(rng.uniform(0,.244-span) if span<.24 else 0)
    loft(mesh,rings,c,lo,lo+span,v,close)
    return rings


def strands(mesh,base,aim,length,radius,bend,color,rng,rows=2,sides=3,tile=0):
    """Thin twigs, many at once: base, direction, length and thickness of each; bend = vector added at the tip."""
    base,aim = np.asarray(base,float),unit(aim)
    n = len(base)
    if n==0: return
    length,radius = np.broadcast_to(length,n),np.broadcast_to(radius,n)
    bend = np.broadcast_to(bend,(n,3))
    if rows==2 and sides==3:          # the usual thin shoot runs to a point: five points, three triangles
        x,y = across(aim); a = tau*np.arange(4)/4*4/3
        ring = np.cos(a)[None,:,None]*x[:,None]+np.sin(a)[None,:,None]*y[:,None]
        v = np.concatenate((base[:,None]+ring*radius[:,None,None],(base+aim*length[:,None]+bend)[:,None]),1)
        nn = np.concatenate((ring,aim[:,None]),1)
        t = np.empty((n,5,2)); u = tile*.25+.02+rng.uniform(0,.18,(n,1)); lo = rng.uniform(0,1,(n,1))
        t[:,:4,0] = u+.02*np.arange(4)/3; t[:,4,0] = u[:,0]+.01; t[:,:4,1] = lo; t[:,4,1] = lo[:,0]+length/TALL
        f = np.array([(0,1,4),(1,2,4),(2,3,4)])[None]+(np.arange(n)*5)[:,None,None]
        mesh.add(v,nn,np.broadcast_to(np.asarray(color,float).reshape(-1,1,3),(n,5,3)),t,f)
        return
    s = np.linspace(0,1,rows)
    p = base[:,None]+aim[:,None]*(length[:,None]*s)[...,None]+bend[:,None]*(s*s)[None,:,None]
    x,y = across(aim)
    a = tau*np.arange(sides+1)/sides
    ring = np.cos(a)[None,:,None]*x[:,None]+np.sin(a)[None,:,None]*y[:,None]
    r = radius[:,None]*(1-.62*s)
    v = p[:,:,None]+ring[:,None]*r[...,None,None]
    c = np.broadcast_to(np.asarray(color,float).reshape(-1,1,1,3),(n,rows,sides+1,3))
    t = np.empty((n,rows,sides+1,2))
    t[...,0] = tile*.25+.02+rng.uniform(0,.18,(n,1,1))+.02*a/tau
    t[...,1] = rng.uniform(0,1,(n,1,1))+(length[:,None]*s/TALL)[...,None]
    i = np.arange((rows-1)*(sides+1)).reshape(rows-1,sides+1)[:,:-1].ravel()
    k = sides+1
    f = np.concatenate((np.stack((i,i+1,i+k+1),1),np.stack((i,i+k+1,i+k),1)))
    f = (f[None]+(np.arange(n)*rows*k)[:,None,None])
    mesh.add(v,np.broadcast_to(ring[:,None],v.shape),c,t,f)


# ------------------------------------------------------------------ leaves

class Leaf:
    """A drawing: points (x to the side, y from stalk to tip, both in leaf lengths) and triangles, anticlockwise from above.
    tile = quarter of the leaf picture, half = how many leaf lengths the picture is wide on each side of the rib."""
    def __init__(self,points,tris,tile,half,veins=1.):
        self.q = np.array(points,float); self.f = np.array(tris)
        self.t = np.stack((tile*.25+.125+np.clip(self.q[:,0]/half,-1,1)*.119,.012+.976*np.clip(self.q[:,1]*veins,0,1)),1)


# Oriental plane: five long lobes, cut to the middle, the side ones pointing forward.
PLANE = Leaf([(0,.0),(-.50,.10),(-.25,.33),(-.46,.63),(-.175,.56),(0,1.),(.175,.56),(.46,.63),(.25,.33),(.50,.10)],
             [(0,2,1),(0,4,2),(2,4,3),(0,6,4),(4,6,5),(0,8,6),(6,8,7),(0,9,8)],0,.52)
PLANE.t[:,0] += .75; PLANE.t[:,1] = .5+PLANE.t[:,1]*.5
# Mulberry: a heart with a point.
HEART = Leaf([(0,.04),(-.29,.0),(-.42,.29),(-.27,.67),(0,1.),(.27,.67),(.42,.29),(.29,.0)],
             [(0,2,1),(0,3,2),(0,4,3),(0,5,4),(0,6,5),(0,7,6)],0,.45)
# Small plain leaves: one fold along the rib.
SLIM = Leaf([(0,0),(-.115,.46),(0,1.),(.115,.46)],[(0,2,1),(0,3,2)],0,.13)
OVAL = Leaf([(0,0),(-.27,.52),(0,1.),(.27,.52)],[(0,2,1),(0,3,2)],0,.30)
LONG = Leaf([(0,0),(-.085,.40),(0,1.),(.085,.40)],[(0,2,1),(0,3,2)],0,.10)
def feather(pairs,leaflet=.29,wide=.145):
    """A feathered leaf (robinia): pairs of leaflets along a stalk and one at the end. Each pair shares its foot."""
    q,f = [],[]
    for k in range(pairs):
        y = .16+.66*k/(pairs-1); b = len(q); q.append((0,y))
        l = leaflet*(.8+.4*np.sin(np.pi*(k+.6)/pairs))
        for s in (-1,1):
            d = np.array([s*.95,.31]); e = np.array([-d[1],d[0]])*s
            m = np.array([0,y])+d*l*.52
            c = len(q); q += [tuple(m+e*wide/2),tuple(np.array([0,y])+d*l),tuple(m-e*wide/2)]
            # e points to the leaf tip on both sides: right side runs the other way round
            f += [(b,c+1,c),(b,c+2,c+1)] if s>0 else [(b,c,c+1),(b,c+1,c+2)]
    b = len(q); q += [(0,.80),(-wide/2,.90),(0,1.02),(wide/2,.90)]
    f += [(b,b+2,b+1),(b,b+3,b+2)]
    k = Leaf(q,f,0,.40)
    a = k.q[k.f]; area = np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); k.f[area<0] = k.f[area<0][:,[0,2,1]]
    return k


FEATHER = feather(4)
PETAL = Leaf([(0,0),(-.36,.70),(0,1.),(.36,.70)],[(0,2,1),(0,3,2)],3,.40)
PETAL.t[:,1] *= .49


def leaves(mesh,kind,base,axis,face,size,color,rng,fold=(.05,.3),droop=(.05,.35),wide=(.85,1.15),wobble=.035,soft=None,weight=.8,rim=0.):
    """Set the drawing `kind` once per row of base. axis: stalk to tip. face: where the upper side looks.
    soft: the direction of the crown surface there, mixed into the normals so that light falls over a crown as over a cloud."""
    base = np.asarray(base,float); n = len(base)
    if n==0: return
    a = unit(axis)
    z = face-a*(face*a).sum(1,keepdims=True)
    z = unit(z+1e-6)
    x = np.cross(a,z)
    k = len(kind.q)
    u = lambda r: rng.uniform(r[0],r[1],(n,1))
    X = kind.q[None,:,0]*u(wide)+rng.normal(0,wobble,(n,k))*(kind.q[None,:,1]>.05)
    Y = kind.q[None,:,1]+rng.normal(0,wobble,(n,k))*(kind.q[None,:,1]>.05)
    F,D = u(fold),u(droop)
    twist = rng.normal(0,.12,(n,1))
    Z = np.abs(X)*F*(1-Y*.5)-D*Y*Y+twist*X*Y
    size = np.broadcast_to(size,n)[:,None,None]
    p = base[:,None]+size*(X[...,None]*x[:,None]+Y[...,None]*a[:,None]+Z[...,None]*z[:,None])
    # Slopes of the bent sheet give the normals.
    dx = np.sign(X)*F*(1-Y*.5)+twist*Y
    dy = -np.abs(X)*F*.5-2*D*Y+twist*X
    nn = unit(z[:,None]-x[:,None]*dx[...,None]-a[:,None]*dy[...,None])
    if soft is not None:
        s = unit(soft)
        w = weight*ease((s*z).sum(1),-.15,.35)
        nn = unit(nn+s[:,None]*w[:,None,None])
    c = np.asarray(color,float)
    c = np.repeat(c[:,None],k,1)*(1+rim*(kind.q[None,:,1:2]-.5))
    f = kind.f[None]+(np.arange(n)*k)[:,None,None]
    mesh.add(p,nn,np.clip(c,0,1),np.broadcast_to(kind.t[None],(n,k,2)),f)


def brush(mesh,base,aim,length,bend,needles,reach,width,color,rng,spread=(.55,1.15),soft=None,tile=1,weight=.7,curve=.12,split=.42,by=4,spot=None,root=.7):
    """Shoots with needles all round, closing to a tuft at the tip. The feet of the needles form one zigzag line up the
    shoot; `by` needles stand on each step of it and share its two points, which saves half of the file.
    spot = (u,v,size): take the colour from this spot of the picture only. A needle that runs over the whole height of the
    picture gets, from far, the mean of all of it, petals and palm leaves too. root = how dark the foot of a needle is."""
    base,aim = np.asarray(base,float),unit(aim)
    n = len(base)
    if n==0: return
    k = needles//by
    s = np.arange(k+1)/k
    length = np.broadcast_to(length,n)
    bend = np.asarray(bend,float)
    core = base[:,None]+aim[:,None]*(length[:,None]*s)[...,None]+bend[:,None]*(s*s)[None,:,None]
    way = unit(aim[:,None]*length[:,None,None]+2*bend[:,None]*s[None,:,None])
    x,y = across(way)
    ang = np.arange(k+1)*GOLDEN+rng.uniform(0,tau,(n,1))+rng.normal(0,.6,(n,k+1))
    out = np.cos(ang)[...,None]*x+np.sin(ang)[...,None]*y
    side = np.cross(way,out)
    flip = np.where(np.arange(k+1)%2,1.,-1.)[None,:,None]
    foot = core+side*np.broadcast_to(width,n)[:,None,None]*.5*flip
    mid = (foot[:,:-1]+foot[:,1:])*.5
    o,w,e = (q[:,:-1,None] for q in (out,way,side))
    shape = (n,k,by,1)
    turn = (np.arange(by)-(by-1)/2)[None,None,:,None]*split*2+rng.normal(0,split*.45,shape)      # round the shoot
    away = rng.uniform(spread[0],spread[1],shape)*(1.1-.85*s[None,:-1,None,None]**1.5)            # from the shoot, radians
    ring = o*np.cos(turn)+e*np.sin(turn)
    aimed = unit(w*np.cos(away)+ring*np.sin(away)-UP*curve+rng.normal(0,.10,(n,k,by,3)))
    tips = mid[:,:,None]+aimed*np.broadcast_to(reach,n)[:,None,None,None]*rng.uniform(.78,1.12,shape)
    p = np.concatenate((foot,tips.reshape(n,by*k,3)),1)
    nf,nt = out,ring.reshape(n,by*k,3)
    if soft is not None:
        ss = unit(soft)[:,None]
        nf,nt = unit(nf*.6+ss*weight),unit(nt*.6+ss*weight)
    normals = np.concatenate((nf,nt),1)
    shade = np.concatenate((np.full((n,k+1,1),root),rng.uniform(.8,1.2,(n,by*k,1))),1)
    cc = np.clip(np.asarray(color,float)[:,None]*shade,0,1)
    v = len(p[0])
    tt = np.empty((n,v,2))
    tt[...,0] = tile*.25+.01+.22*rng.uniform(.03,.9,(n,1))
    tt[:,:k+1,0] += .012*(np.arange(k+1)%2)
    tt[:,k+1:,0] += .006
    tt[:,:k+1,1] = .02; tt[:,k+1:,1] = .97
    if spot: tt = np.array(spot[:2])+(tt-[tile*.25,0])*spot[2]
    i = np.arange(k)
    lo,hi = np.where(i%2==0,i,i+1),np.where(i%2==0,i+1,i)
    f = np.concatenate([np.stack((lo,hi,k+1+by*i+m),1) for m in range(by)])
    f = (f[None]+(np.arange(n)*v)[:,None,None]).reshape(-1,3)
    # Turn each needle so that its front looks the way its normals do.
    P,N = p.reshape(-1,3),normals.reshape(-1,3)
    g = np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]])
    wrong = (g*N[f].sum(1)).sum(1)<0
    f[wrong] = f[wrong][:,[1,0,2]]
    mesh.add(p,normals,cc,tt,f)


# ------------------------------------------------------------------ the air a crown fills

def cloud(rng,profile,low,high,center,count,size,points,flat=.7,shell=.45,lobes=.18,squash=1.):
    """Points of free air in clumps. profile = [(height 0..1, radius in m)], center(z) = axis of the crown there.
    Clumps keep a distance from one another: the sky shows between them. Returns points, clump centres and radii."""
    t,r = np.array(profile,float).T
    ph = rng.uniform(0,tau,6)
    def edge(h,a):
        return np.interp(h,t,r)*(1+lobes*(np.sin(2*a+ph[0]+h*2)*.5+np.sin(3*a+ph[1]-h*5)*.5+np.sin(5*a+ph[2]+h*7)*.35))
    got = []
    sizes = []
    for attempt in range(count*60):
        h = rng.uniform(0,1); a = rng.uniform(0,tau)
        e = edge(h,a)
        if rng.uniform(0,1)>(e/(r.max()*(1+lobes)))**1.3: continue
        s = rng.uniform(*size)
        rad = max(0,e-s*.75)*np.sqrt(rng.uniform(shell**2,1))
        z = low+(high-low)*h
        z = min(max(z,low+s*flat*.5),high-s*flat*.8)
        q = np.array(center(z))+np.array([np.cos(a)*rad,np.sin(a)*rad*squash,0]); q[2] = z
        if got and (np.linalg.norm((np.array(got)-q)*[1,1,1/flat],axis=1)<(np.array(sizes)+s)*.62).any(): continue
        got.append(q); sizes.append(s)
        if len(got)>=count: break
    got,sizes = np.array(got),np.array(sizes)
    share = sizes**2/np.sum(sizes**2)
    which = rng.choice(len(got),points,p=share)
    v = unit(rng.normal(0,1,(points,3)))*rng.uniform(.12,1,(points,1))**(1/3)
    v[:,2] *= flat
    return got[which]+v*sizes[which,None],got,sizes


def shade_inside(points,normal_out,cell=.35,reach=1.6):
    """0..1 for every leaf: how deep it sits in the crown, from the number of leaves between it and the open air."""
    lo = points.min(0)-cell*2
    ij = ((points-lo)/cell).astype(int)
    dim = ij.max(0)+3
    grid = np.zeros(dim)
    np.add.at(grid,tuple(ij.T),1)
    grid /= max(1,np.percentile(grid[grid>0],80))
    deep = np.zeros(len(points))
    for d in (unit(normal_out),unit(normal_out*[1,1,.0]+UP*.9)):
        for s in np.arange(cell,reach+1e-6,cell):
            q = ((points+d*s-lo)/cell).astype(int)
            ok = ((q>=0)&(q<dim)).all(1)
            deep[ok] += grid[tuple(q[ok].T)]
    return np.clip(deep/(2*reach/cell*.62),0,1)


def body(mesh,center,half,rng,color,lumps=.10,rows=14,sides=22,square=2.,floor=None):
    """The dark inside of a dense plant: a closed lumpy body a little under the outer leaves, so no light shines through."""
    th = np.linspace(0,np.pi,rows); a = tau*np.arange(sides)/sides
    ph = rng.uniform(0,tau,(4,3))
    st,ct = np.sin(th)[:,None],np.cos(th)[:,None]*np.ones(sides)
    d = np.stack((st*np.cos(a),st*np.sin(a),-ct),2)
    e = (np.abs(d)**square).sum(2)**(-1/square)
    for f,p in zip((3,5,8,11),ph):
        e = e*(1+lumps*.5*np.sin(f*d[...,0]*1.7+p[0])*np.sin(f*d[...,1]*1.7+p[1])*np.cos(f*d[...,2]*1.3+p[2]))
    r = np.asarray(center)+d*e[...,None]*np.asarray(half)
    if floor is not None: r[...,2] = np.maximum(r[...,2],floor)
    r[0],r[-1] = r[0].mean(0)+(r[0]-r[0].mean(0))*.5+d[1]*1e-3,r[-1].mean(0)+d[-2]*1e-3
    c = np.asarray(color)*rng.uniform(.6,1.2,(rows,sides,1))
    loft(mesh,r,c,.01,.24,np.linspace(.05,.95,rows)*np.asarray(half)[2]/3)


def ball(edge):
    """A ball of radius 1 from the 20-sided solid, each side cut so often that no edge is longer than `edge`. Points, triangles."""
    g = (1+5**.5)/2
    q = unit(np.array([(-1,g,0),(1,g,0),(-1,-g,0),(1,-g,0),(0,-1,g),(0,1,g),(0,-1,-g),(0,1,-g),(g,0,-1),(g,0,1),(-g,0,-1),(-g,0,1)],float))
    sides = [(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),
             (3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    n = max(1,int(np.ceil(1.25/edge)))
    p,f,at = [],[],{}
    def point(v):
        v = unit(v); k = tuple(np.round(v,5)+0.)
        if k not in at: at[k] = len(p); p.append(v)
        return at[k]
    for a,b,c in sides:
        a,b,c = q[a],q[b],q[c]
        m = [[point(a*(n-i-j)+b*i+c*j) for j in range(n+1-i)] for i in range(n)]+[[point(b)]]
        for i in range(n):
            for j in range(n-i):
                f.append((m[i][j],m[i+1][j],m[i][j+1]))
                if j<n-i-1: f.append((m[i+1][j],m[i+1][j+1],m[i][j+1]))
    return np.array(p),np.array(f)


def swell(d,ph,lumps):
    """Bumps on a pad: factor on the radius in the directions d. ph = nine chances of this pad."""
    x,y,z = d[...,0],d[...,1],d[...,2]
    return 1+lumps*(np.sin(3.1*x+ph[...,0])*np.sin(2.9*y+ph[...,1])+.6*np.sin(5.3*x+ph[...,2])*np.sin(5.9*y+ph[...,3])*np.cos(3.7*z+ph[...,4])
                    +.4*np.sin(9.1*x+ph[...,5]+4*z)*np.sin(8.3*y+ph[...,6]))


def pad(mesh,center,half,ph,rng,low,high,spot,lumps=.2,edge=.225,rough=.9):
    """The dark inside of one cushion of needles: a closed lumpy body. low, high = colour of its under and upper side."""
    half = np.asarray(half,float)
    q,f = ball(edge/half.max()/(1+lumps))
    p = np.asarray(center)+q*half*(swell(q,ph,lumps)*rng.uniform(.74,1.0,len(q)))[:,None]      # crumpled, like twigs and shade
    c = np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]); n = np.zeros_like(p)
    for k in range(3): np.add.at(n,f[:,k],c)
    n = unit(n); t = ease(n[:,2:],-.2,.9)
    n = unit(n+rng.normal(0,rough,n.shape)*.6)          # light breaks up on it as on needles
    colour = (np.asarray(low)*(1-t)+np.asarray(high)*t)*rng.uniform(.5,1.35,(len(p),1))
    mesh.add(p,n,colour,np.array(spot[:2])+rng.uniform(0,.2,(len(p),2))*spot[2],f)
