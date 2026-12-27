"""Grow the 20 street plants of Baku and write Trees.glb and trees.json. See README.md.

blender -b --factory-startup --python-exit-code 1 -P build.py -- [out=Trees.glb] [only=PlaneA,OliveB]
"""
import sys, json, time
from math import tau, pi
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import grow
from grow import (Mesh,Frame,unit,across,ease,tube,strands,leaves,brush,cloud,shade_inside,swell,pad,UP,GOLDEN,
                  PLANE,HEART,SLIM,OVAL,LONG,PETAL,FEATHER,body)
from pack import write

args = dict(a.split('=',1) for a in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []) if '=' in a)
OUT = Path(args.get('out',ROOT/'Trees.glb')).resolve()
ONLY = set(args['only'].split(',')) if 'only' in args else None
plants,sheet,weight = [],{},{}
V = lambda *a: np.array(a,float)
flat = lambda a: V(np.cos(a),np.sin(a),0)


def paint(*rows):
    """Colour table: position 0..1 -> linear colour."""
    s = np.array([r[0] for r in rows]); c = np.array([r[1] for r in rows],float)
    return lambda x: np.stack([np.interp(x,s,c[:,k]) for k in range(3)],-1)


def finish(name,wood,leaf,height,width,depth,site,girth=0.,bare=None,fixed=1.2,foot=-.4):
    """Bring the plant to its exact size (the last few per cent), measure it, and put it on the list."""
    W = [np.array(a) for a in wood.join()]
    L = [np.array(a) for a in leaf.join()] if leaf and leaf.count else None
    P = [W[0]]+([L[0]] if L else [])
    A = np.concatenate(P)
    # A few leaves that stick out far should not set the size of the whole crown: pull them in.
    for k in (0,1):
        want = (width,depth)[k]
        if want is None: continue
        lo,hi = np.percentile(A[:,k],[.02,99.98]) if len(A)>20000 else (A[:,k].min(),A[:,k].max())
        lo,hi = min(lo,W[0][:,k].min()),max(hi,W[0][:,k].max())
        mid = (hi+lo)/2; s = want/(hi-lo)
        if not .88<s<1.14: print('  ! stretch',name,'xy'[k],round(s,3))
        for q in P:
            up = ease(q[:,2],1.2,max(1.6,height*.6)) if height>1.8 else 1.
            # The foot and trunk stay where and as thick as they are; the crown takes the whole stretch.
            q[:,k] = np.clip(q[:,k],lo,hi)
            q[:,k] = q[:,k]*(1+(s-1)*up)
    A = np.concatenate(P)
    top = max(np.percentile(A[:,2],99.985),W[0][:,2].max()) if len(A)>20000 else A[:,2].max()
    s = (height-fixed)/(top-fixed)
    if not .9<s<1.12: print('  ! stretch',name,'z',round(s,3))
    for q in P:
        q[:,2] = np.minimum(q[:,2],top)
        m = q[:,2]>fixed
        q[m,2] = fixed+(q[m,2]-fixed)*s
    # The width comes out exact: a last even stretch of what is left (under one per cent).
    A = np.concatenate(P)
    for k in (0,1):
        want = (width,depth)[k]
        if want is None: continue
        s = want/np.ptp(A[:,k])
        for q in P: q[:,k] *= s
    for part in (W,L):
        if part:
            p,f = part[0],part[4]
            g = np.linalg.norm(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]),axis=1)*.5
            part[4] = f[g>2e-8]
    W,L = tuple(W),tuple(L) if L else None
    for label,parts,sit in [(name,(W,L),site)]+([(bare,(W,),site)] if bare else []):
        A = np.concatenate([q[0] for q in parts if q])
        tris = sum(len(q[4]) for q in parts if q)
        plants.append((label,*parts))
        sheet[label] = dict(height_m=round(float(A[:,2].max()),3),crown_width_m=round(float(np.ptp(A[:,0])),3),
            depth_m=round(float(np.ptp(A[:,1])),3),trunk_width_at_1m_m=round(float(girth),3),best=sit,triangles=tris)
        size = 0 if label==bare else sum(len(q[0])*(36 if i==0 else 32)+len(q[4])*(6 if len(q[0])<65536 else 12) for i,q in enumerate(parts) if q)
        weight[label] = size/1e6
        print(f'{label:14s} {tris:7d} triangles, wood {len(W[4]):6d}, {size/1e6:5.1f} MB, {time.time()-START:5.1f} s',flush=True)


def width_at(rings,z=1.):
    """Width along x of the level slice through a stem at height z, also of a leaning one."""
    x = [np.interp(z,rings[:,j,2],rings[:,j,0]) for j in range(rings.shape[1])]
    return max(x)-min(x)


def trunk_line(foot,lean,phase,wave,step=.12):
    """Axis of the trunk from 40 cm below ground to `foot`, leaning with the wind."""
    z = np.concatenate(([-.4,0.],np.arange(step,foot+1e-6,step)))
    t = np.maximum(0,z/foot)
    p = np.outer(z,UP)+np.outer(t**1.3,lean)+np.outer(wave*np.sin(t*4.4)+wave*.5*np.sin(t*9+1),flat(phase))
    p -= p[1]*V(1,1,0)
    return p


def skin(wood,sk,trunk_ids,rng,tile,color,sides=28,lime=False,flare=.32,knots=6,rough=.05,thin=.006,groove=0.,lobes=3,scars=()):
    """Put bark on the skeleton. Returns the rings of the trunk."""
    first = True
    trunk = None
    p,r,parent = sk.p,sk.r,sk.parent
    ph = rng.uniform(0,tau,4)
    knobs = [(rng.uniform(0,tau),rng.uniform(.5,1)*p[trunk_ids[-1]][2],rng.uniform(.05,.11)) for _ in range(knots)]
    for j,line in sk.lines:
        q,s = p[line],r[line].copy()
        if first:
            # The trunk: finer rings, a flared foot, knots where branches were cut.
            first = False
            n_low = len(trunk_ids)
            low = q[:n_low]; z = low[:,2]
            zz = np.concatenate(([-.4,-.1],np.arange(0,1.2,.06),[1.1999],np.arange(1.26,z[-1]-.03,.08)))
            pp = np.stack([np.interp(zz,z,low[:,k]) for k in range(3)],1)
            rr = np.interp(zz,z,s[:n_low])
            q = np.vstack((pp,q[n_low-1:])); s = np.concatenate((rr,s[n_low-1:]))
            def shape(a,along,path,s=s):
                h = path[:,2][:,None]; A = a[None]
                f = 1+flare*np.exp(-np.maximum(h,0)/.22)*(1+.55*np.sin(lobes*A+ph[0])+.3*np.sin((lobes+2)*A+ph[1]))
                f = f+.035*np.sin(2*A+ph[2]+h*.8)+.03*np.sin(3*A+ph[3]-h*1.7)
                if groove: f = f+groove*np.sin(lobes*2*A+ph[1]+2.2*np.sin(h*2.1+ph[2]))*np.minimum(1,.4+h*.5)
                for ka,kz,kr in knobs:
                    d2 = ((np.angle(np.exp(1j*(A-ka)))*s[:,None])**2+(h-kz)**2)/kr**2
                    f = f+.24*np.exp(-d2*1.6)-.16*np.exp(-d2*7)
                return f+rng.normal(0,.007,(len(path),len(a)))
            split = int(np.searchsorted(q[:,2],1.1999-1e-6)) if lime else 0
            full = tube(Mesh(),q,s,sides,tile,color,np.random.default_rng(1),shape=shape)
            # Thinner tops need fewer sides: trunk to the crown first, the rest as a branch.
            cut = len(pp)
            c = color(full); u = .003
            v = np.concatenate(([0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))))/grow.TALL
            span = min(.244,tau*s[2]/grow.ROUND*.25)
            trunk = full[:cut]
            if lime:
                rings = full[:split+1].copy(); rings[0,:,2] = full[0,:,2]
                rings[-1,:,2] = 1.2-np.abs(rng.normal(0,.018,sides)).clip(0,.05)*(np.arange(sides)%2==0)
                rings[-1,0,2] = 1.2
                h = rings[:,:,2:3]
                dirt = (.55+.45*ease(h,.0,.22))*(1-.10*ease(-h,-.45,-.1)*rng.uniform(0,1,rings.shape[:2]+(1,)))
                grow.loft(wood,rings,np.repeat(dirt,3,2)*V(1,.985,.95)*V(.95,.95,.95),.5+u,.5+u+span,v[:split+1])
                full = full.copy(); full[split] = rings[-1]
            grow.loft(wood,full[split:cut],c[split:cut],tile*.25+u,tile*.25+u+span,v[split:cut])
            rest = np.arange(cut-1,len(q))
            if len(rest)>1:
                tube(wood,q[rest],s[rest],max(8,sides//2),tile,color,rng,rough=rough,v0=v[cut-1])
            continue
        # A branch starts inside its parent and swells where it leaves it.
        base = p[j]; pr = r[j]
        if len(q)<1: continue
        a = unit(q[0]-base); step = np.linalg.norm(q[0]-base)
        start = base+a*min(pr*.25,step*.4); collar = base+a*min(pr*1.15,step*.75)
        q = np.vstack((start,collar,q)); s = np.concatenate(([s[0]*1.45],[s[0]*1.16],s))
        s = np.maximum(s,.0022)
        s[-1] *= .6
        big = s[1]
        k = 16 if big>.09 else 12 if big>.05 else 8 if big>.025 else 5 if big>.011 else 4 if big>.007 else 3
        if big<.012 and len(q)>4:          # thin wood can do with every second point
            keep = np.unique(np.concatenate(([0,1],np.arange(2,len(q),2),[len(q)-1])))
            q,s = q[keep],s[keep]
        tube(wood,q,s,k,tile,color,rng,rough=rough if big>.02 else 0)
    return trunk


def dead(wood,sk,rng,count,low,high,length,color,rmin=.008,rmax=.05,sub=3,droop=.25):
    """Bare grey twigs inside the crown, on branches of middle thickness."""
    ok = np.flatnonzero((sk.r>rmin)&(sk.r<rmax)&(sk.p[:,2]>low)&(sk.p[:,2]<high)&(sk.parent>=0))
    if not len(ok): return
    at = rng.choice(ok,count)
    side = rng.normal(0,1,(count,3)); c = sk.course[at]
    aim = unit(unit(side-c*(side*c).sum(1,keepdims=True))+c*.5-UP*.1)
    l = rng.uniform(*length,count)
    r = np.minimum(sk.r[at]*.55,.0035+l*.006)
    bend = rng.normal(0,.16,(count,3))*l[:,None]-UP*(droop*l)[:,None]
    tint = color*rng.uniform(.75,1.2,(count,1))
    strands(wood,sk.p[at],aim,l,r,bend,tint,rng,rows=4)
    for _ in range(sub):
        t = rng.uniform(.3,.9,(count,1))
        q = sk.p[at]+aim*l[:,None]*t+bend*t*t
        a2 = unit(aim+rng.normal(0,.6,(count,3)))
        strands(wood,q,a2,l*rng.uniform(.25,.5,count),r*.5,rng.normal(0,.08,(count,3))*l[:,None],tint,rng,rows=2)


def outward(p,sk_center,low,high,rise=.5):
    """Direction of the crown surface next to each point."""
    c = sk_center(p[:,2:3]) if callable(sk_center) else sk_center
    d = p-c
    d[:,2] = (p[:,2]-(low+(high-low)*.42))*1.1
    return unit(unit(d)+UP*rise*.5)


# ------------------------------------------------------------------ oriental plane

def plane_tree(name,seed,height,width,depth,girth,site,lean,foot,lime,bare=None,leaves_n=33000,scaffold=5,phase=0.):
    rng = np.random.default_rng(seed+SEED)
    sk = Frame(rng)
    lean = np.array(lean,float)
    line = trunk_line(foot,lean,phase,.05)
    ids = sk.path(line,free=False)
    axis = lambda z: line[-1]*V(1,1,0)+lean*.35*(z-foot)/foot
    # Cut back hard as a young tree, then five or six limbs went up side by side.
    limbs = []
    for i in range(scaffold):
        a = phase+i*tau/scaffold+rng.normal(0,.22)
        up = rng.uniform(1.15,2.1)
        start = ids[-1-int(rng.integers(0,4))]
        limbs.append(sk.limb(start,flat(a)+UP*up,(height-foot)*rng.uniform(.50,.72),rise=.12,wander=.42))
    limbs.append(sk.limb(ids[-1],UP+flat(phase+2)*.22,(height-foot)*.74,rise=.1,wander=.36))
    for l in limbs: sk.side(l,6,width*.24,turn=.95,rise=.12,wander=.5,first=.22)
    low = foot-.15
    air,clump,rad = cloud(rng,[(0,width*.30),(.12,width*.41),(.35,width*.475),(.6,width*.42),(.82,width*.28),(1,width*.09)],
                          low,height,axis,62,(.66,1.25),1500,flat=.72,shell=.40,squash=depth/width)
    sk.reach(air,step=.17,sight=2.,near=.36,pull=(0,0,.06),jitter=.2)
    sk.settle(girth,hold=len(ids))
    wood,leaf = Mesh(),Mesh()
    grey = V(.74,.72,.67)
    def bark(p):
        h = p[...,2:3]
        t = ease(h,foot*.8,foot+2.5)
        return np.clip((grey*(1-t)+V(.66,.66,.58)*t)*(.62+.38*ease(h,-.05,.35)),0,1)
    trunk = skin(wood,sk,ids,rng,1,bark,sides=32,lime=lime,flare=.26,knots=7)
    dead(wood,sk,rng,120,foot+.3,height*.75,(.25,.7),V(.62,.55,.47))
    # Leafy shoots of this year on the outer twigs: 25 to 50 cm, a leaf every 5 cm, left and right in turn.
    tip = np.flatnonzero(sk.kids==0)
    near = np.flatnonzero((sk.kids==1)&(sk.r<np.percentile(sk.r[tip],50)*2.1))
    spots = np.concatenate((tip,tip,tip,near,near))
    per = 9
    if len(spots)*per>leaves_n: spots = rng.choice(spots,leaves_n//per,replace=False)
    base = sk.p[spots]; m = len(spots)
    out = outward(base,line[-1],foot,height)
    aim = unit(sk.course[spots]*.55+out*.55+rng.normal(0,.42,(m,3))+UP*.12)
    length = rng.uniform(.24,.52,m)
    bend = -UP*(length*rng.uniform(.1,.42,m))[:,None]+rng.normal(0,.04,(m,3))
    strands(wood,base,aim,length,.0036,bend,V(.55,.50,.36),rng)
    s = (np.arange(per)+rng.uniform(.2,.9,(m,per)))/per; s = .12+.88*s
    p = base[:,None]+aim[:,None]*(length[:,None]*s)[...,None]+bend[:,None]*(s*s)[...,None]
    x,y = across(aim)
    a = np.where(np.arange(per)%2,0.,pi)+rng.uniform(0,tau,(m,1))+rng.normal(0,.5,(m,per))
    side = np.cos(a)[...,None]*x[:,None]+np.sin(a)[...,None]*y[:,None]
    p = p+side*rng.uniform(.025,.06,(m,per,1))
    p,side = p.reshape(-1,3),side.reshape(-1,3); n = len(p)
    o = np.repeat(out,per,0); fwd = np.repeat(aim,per,0)
    axis_ = unit(side*.75+fwd*.45+o*.25-UP*rng.uniform(.1,.95,(n,1))+rng.normal(0,.2,(n,3)))
    face = unit(UP*.75+o*.65+rng.normal(0,.42,(n,3)))
    size = rng.normal(.172,.026,n).clip(.10,.22)*np.tile(np.linspace(1.08,.72,per),m)
    deep = shade_inside(p,o)
    leaves(leaf,PLANE,p,axis_,face,size,plane_colour(rng,deep,n),rng,fold=(.02,.45),droop=(.05,.5),wobble=.03,soft=o,weight=.75,rim=.12)
    # Seed balls on long stalks, a few in summer, many on the bare tree.
    finish(name,wood,leaf,height,width,depth,site,girth=width_at(trunk),bare=bare)


def plane_colour(rng,deep,n):
    base = V(.305,.445,.105)
    c = base*np.exp(rng.normal(0,.17,(n,1)))*(1+rng.normal(0,.07,(n,3)))
    young = rng.uniform(0,1,(n,1))<.10*(1-deep[:,None])
    c = np.where(young,c*V(1.30,1.18,1.1),c)
    c = c*(1-.34*deep[:,None])*(1+deep[:,None]*V(.16,.0,-.12))
    old = rng.uniform(0,1,(n,1))<.015+.05*deep[:,None]
    return np.where(old,V(.42,.33,.085)*rng.uniform(.5,1.1,(n,1)),c)


# ------------------------------------------------------------------ Eldar pine

NEEDLE = (.36,.55,.03)      # where on the leaf picture pines take their colour, and how much of it

def pine_tree(name,seed,height,width,depth,girth,site,lean,foot,shape,tufts,needles=44,phase=0.,scaffold=5,clumps=30,size=(.8,1.4),
              flat=.5,wave=.16,low=None,side=(),core=.5,reach=(.13,.20),upright=.45,forks=(.30,.42),air=900,shell=.5,lobes=.2,flare=.24,bite=.20,dry=70,fringe=26,thick=.021):
    """A pine of heavy cushions. Each cushion has a closed dark body and carries its needles on the outside, so that no light comes through
    and the crown stays dark when the game thins out the needles far away.
    shape = [(height in the crown 0..1, radius / width)], low = where the crown begins, side = single cushions lower on the trunk:
    (height, way round, how far out, size), core = share of the crown that is closed in the middle, bite = how far needles stand out of a body, fringe = small cushions on the outside that break the outline."""
    rng = np.random.default_rng(seed+SEED)
    sk = Frame(rng)
    lean = np.array(lean,float); low = foot*.92 if low is None else low
    line = trunk_line(foot,lean,phase,wave)
    ids = sk.path(line,free=False)
    axis = lambda z: line[-1]*V(1,1,0)*np.minimum(1,np.interp(z,[0,foot],[0,1]))+lean*.55*max(0,z-foot)/foot
    limbs = []
    for i in range(scaffold):
        a = phase+i*tau/scaffold+rng.normal(0,.3)
        limbs.append(sk.limb(ids[-1-int(rng.integers(0,8))],flat_(a)+UP*rng.uniform(.5,1.1),width*rng.uniform(*forks),rise=.05,wander=.45))
    lead = sk.limb(ids[-1],UP+unit(lean+1e-3)*.3,(height-foot)*.42,rise=.05,wander=.3)
    prof = [(h,r*width) for h,r in shape]
    _,mid,rad = cloud(rng,[(h,max(.05,r-.12)) for h,r in prof],low,height-.15,axis,clumps,size,8,flat=flat,shell=shell,lobes=lobes,squash=depth/width)
    half = np.stack((rad*rng.uniform(.9,1.2,len(rad)),rad*rng.uniform(.9,1.2,len(rad)),rad*flat*rng.uniform(.85,1.15,len(rad))),1)
    for z,a,r,s in side:
        i = int(np.argmin(np.abs(line[:,2]-z))) if z<foot else len(ids)-1
        q = line[i]*V(1,1,0)+flat_(a)*r+UP*(z+r*.25); mid = np.vstack((mid,q)); half = np.vstack((half,V(s,s,s*flat))); rad = np.append(rad,s)
        sk.limb(ids[i],q-line[i],np.linalg.norm(q-line[i])*.8,rise=.04,wander=.3)
    if fringe:
        k = rng.choice(len(mid),fringe,p=rad/rad.sum()); a = unit(mid[k]-np.array([axis(z)*V(1,1,0)+UP*(low+(height-low)*.35) for z in mid[k][:,2]]))
        d = unit(a+rng.normal(0,.35,(fringe,3))+UP*(upright*.6-.17)); s = rng.uniform(.30,.52,fringe)
        q = mid[k]+d*half[k]*rng.uniform(.80,1.04,(fringe,1)); q[:,2] = np.clip(q[:,2],low,height-.3)
        mid = np.vstack((mid,q)); half = np.vstack((half,s[:,None]*V(1,1,.75))); rad = np.append(rad,s)
    # Twigs only need to reach every cushion; what they do inside nobody sees.
    k = rng.choice(len(mid),air,p=rad**2/np.sum(rad**2))
    sk.reach(mid[k]+unit(rng.normal(0,1,(air,3)))*rng.uniform(.1,.8,(air,1))*half[k],step=.2,sight=4.5,near=.42,pull=(0,0,.10),jitter=.2)
    sk.settle(girth,hold=len(ids))
    wood,leaf = Mesh(),Mesh()
    def bark(p):
        h = p[...,2:3]
        t = ease(h,foot*.75,foot+2.)
        return np.clip((V(.50,.455,.41)*(1-t)+V(.56,.44,.345)*t)*(.6+.4*ease(h,-.05,.3)),0,1)
    trunk = skin(wood,sk,ids,rng,0,bark,sides=36,flare=flare,knots=9,groove=.02,lobes=4,rough=.07)
    if dry: dead(wood,sk,rng,dry,foot*.8,foot+(height-foot)*.45,(.25,.8),V(.50,.46,.41),sub=3,droop=.12)
    # The closed insides: one per cushion, and a few big ones that shut the middle of the crown.
    ph = rng.uniform(0,tau,(len(mid)+3,9))
    inner = np.maximum(half-V(bite,bite,bite*.8),half*.55)
    for q,h,f in zip(mid,inner,ph): pad(leaf,q,h,f,rng,UNDER,OVER,NEEDLE)
    if core:
        t = np.linspace(.3,.72,3)
        big = np.array([axis(low+(height-low)*x)*V(1,1,0)+UP*(low+(height-low)*x) for x in t])
        r = np.interp(t,*np.array(prof).T)*core; w = np.stack((r,r*depth/width,np.full(3,(height-low)*.20)),1)
        for q,h,f in zip(big,w,ph[len(mid):]): pad(leaf,q,h,f,rng,UNDER,UNDER,NEEDLE)
        mid,inner = np.vstack((mid,big)),np.vstack((inner,w))
    # Shoots stand on the bodies wherever these look into the open air, fewer below.
    n = tufts*7
    area = (inner[:,0]*inner[:,1]+(inner[:,0]+inner[:,1])*inner[:,2])
    k = rng.choice(len(mid),n,p=area/area.sum()); d = unit(rng.normal(0,1,(n,3)))
    p = mid[k]+d*inner[k]*swell(d,ph[k],.2)[:,None]
    way = unit(d/inner[k])
    free = np.ones(n,bool)
    for j,(q,h) in enumerate(zip(mid,inner)):       # not where the body of another cushion covers the spot
        e = (p-q)/h; r = np.linalg.norm(e,axis=1); free &= (k==j)|(r>1.5)|(r>.90*swell(unit(e),np.broadcast_to(ph[j],(n,9)),.2))
    ok = free&(rng.uniform(0,1,n)<ease(way[:,2],-1.1,.1)*.4+.6)&(p[:,2]>low*.85)
    p,way = p[ok],way[ok]
    # An even coat: first one shoot in every little box of air, then a second one, until all are placed.
    _,box = np.unique((p/.095).astype(int),axis=0,return_inverse=True); box = box.ravel(); o = np.argsort(box,kind='stable'); turn = np.empty(len(p),int)
    turn[o] = np.arange(len(p))-np.searchsorted(box[o],box[o]); pick = np.sort(np.argsort(turn,kind='stable')[:tufts])
    p,way = p[pick],way[pick]; m = len(p)
    aim = unit(way*.9+UP*(upright*ease(way[:,2],-.6,.5))[:,None]+rng.normal(0,.42,(m,3)))
    length = rng.uniform(.08,.17,m)
    bend = UP*(length*rng.uniform(0,.25,m))[:,None]+rng.normal(0,.015,(m,3))
    out = unit(way+.5*unit(p-axis(foot)-UP*(low+(height-low)*.35))+UP*.15)
    deep = shade_inside(p+aim*.1,out,cell=.4)
    # Lighter and yellower only where the open sky is: on top and at the very outside. All the rest is nearly black-green.
    t = ease(way[:,2]*.7+.35-deep*.7+rng.normal(0,.16,m),0,1.)[:,None]
    c = (DARK*(1-t)+LIGHT*t)*np.exp(rng.normal(0,.15,(m,1)))*(1+rng.normal(0,.05,(m,3)))
    c = np.where(rng.uniform(0,1,(m,1))<.012,V(.20,.12,.05),c)
    brush(leaf,p-aim*.04,aim,length,bend,needles,rng.uniform(*reach,m),thick,c,rng,spread=(.35,1.5),soft=out,weight=.55,spot=NEEDLE,root=.45)
    if name!='EldarPineD': cones(wood,rng,sk,line,foot,height,40)
    finish(name,wood,leaf,height,width,depth,site,girth=width_at(trunk))
    print('  ',name,m,'shoots of',tufts,len(mid),'bodies')


# Colours of the needles in linear light, measured on photos (README). The bodies are as dark as the shade between needles.
DARK,LIGHT = V(.076,.093,.044),V(.196,.216,.074)
UNDER,OVER = V(.022,.027,.013),V(.036,.045,.021)
flat_ = flat


def cones(wood,rng,sk,line,foot,height,count):
    ok = np.flatnonzero((sk.r<.018)&(sk.r>.005)&(sk.p[:,2]>foot))
    prof = [(0,.004),(.12,.017),(.4,.024),(.75,.016),(1,.003)]
    for i in rng.choice(ok,min(count,len(ok)),replace=False):
        a = unit(rng.normal(0,1,3)-sk.course[i]*.4-UP*.3); l = rng.uniform(.055,.085)
        p = sk.p[i]+a*(sk.r[i]+.004)
        tint = V(.62,.42,.28)*rng.uniform(.6,1.1)
        tube(wood,[p+a*l*s for s,_ in prof],[r*l/.07 for _,r in prof],7,0,lambda q:np.broadcast_to(tint,q.shape),rng)


# ------------------------------------------------------------------ olive, mulberry, robinia

def shoots(wood,rng,base,aim,length,bend,radius,color,per,layout,off,start=.12):
    """Shoots with places for `per` leaves on each. layout: 'two' rows left and right, 'pairs' crosswise, 'spiral'.
    Returns for every leaf: foot, direction away from the shoot, direction along it, number of its shoot, place 0..1."""
    m = len(base)
    strands(wood,base,aim,length,radius,bend,color,rng)
    if layout=='pairs': s = np.repeat((np.arange(per//2)+.5)/(per//2),2)[None]+rng.uniform(-.2,.2,(m,per))/per
    else: s = (np.arange(per)+rng.uniform(.2,.9,(m,per)))/per
    s = np.clip(start+(1-start)*s,0,1)
    p = base[:,None]+aim[:,None]*(length[:,None]*s)[...,None]+bend[:,None]*(s*s)[...,None]
    x,y = across(aim); k = np.arange(per)
    a = {'two':(k%2)*pi,'pairs':(k%2)*pi+(k//2%2)*pi/2,'spiral':k*GOLDEN}[layout]+rng.uniform(0,tau,(m,1))+rng.normal(0,.35,(m,per))
    side = np.cos(a)[...,None]*x[:,None]+np.sin(a)[...,None]*y[:,None]
    p = p+side*off
    way = unit(aim*length[:,None]+bend*2)
    return p.reshape(-1,3),side.reshape(-1,3),np.repeat(way,per,0),np.repeat(np.arange(m),per),s.reshape(-1)


def pick_outside(rng,sk,spots,keep,first,out,cell=.3,noise=.5):
    """Of all places for a shoot keep the ones nearest to the light."""
    if len(spots)<=keep: return spots
    hid = shade_inside(sk.p[spots]+rng.normal(0,.08,(len(spots),3)),out(sk.p[spots]),cell=cell,reach=cell*4)+rng.uniform(0,noise,len(spots))
    hid[:first] = -1
    return spots[np.sort(np.argsort(hid,kind='stable')[:keep])]


def olive_tree(name,seed,height,width,depth,girth,site,lean,foot,leaves_n,phase=0.,scaffold=4):
    rng = np.random.default_rng(seed+SEED)
    sk = Frame(rng); lean = np.array(lean,float)
    line = trunk_line(foot,lean,phase,.05)
    ids = sk.path(line,free=False)
    axis = lambda z: line[-1]*V(1,1,0)+lean*.5*(z-foot)/foot
    limbs = []
    for i in range(scaffold):
        a = phase+i*tau/scaffold+rng.normal(0,.3)
        limbs.append(sk.limb(ids[-1-int(rng.integers(0,2))],flat(a)+UP*rng.uniform(.8,1.7),(height-foot)*rng.uniform(.5,.7),step=.13,rise=.08,wander=.6))
    for l in limbs: sk.side(l,4,width*.17,turn=.9,rise=.08,wander=.5,first=.3)
    air,_,_ = cloud(rng,[(0,width*.30),(.2,width*.44),(.5,width*.48),(.8,width*.36),(1,width*.15)],foot*.95,height,axis,34,(.36,.62),1900,
                    flat=.8,shell=.4,lobes=.2,squash=depth/width)
    sk.reach(air,step=.10,sight=1.8,near=.17,pull=(0,0,.05),jitter=.25)
    sk.settle(girth,hold=len(ids),tip=.0032)
    # An old trunk that was cut back carries limbs much thinner than itself.
    h = np.arange(len(sk.r))>=len(ids); sk.r[h] = np.maximum(sk.r[h]*.62,.003)
    wood,leaf = Mesh(),Mesh()
    def bark(p):
        h = p[...,2:3]; t = ease(h,foot,foot+1.2)
        return np.clip((V(.70,.72,.72)*(1-t)+V(.80,.86,.86)*t)*(.6+.4*ease(h,-.05,.3)),0,1)
    trunk = skin(wood,sk,ids,rng,0,bark,sides=40,flare=.42,knots=9,groove=.075,lobes=5,rough=.10)
    dead(wood,sk,rng,60,foot,height*.75,(.15,.45),V(.66,.64,.60),rmin=.005,rmax=.04)
    tip = np.flatnonzero(sk.kids==0); near = np.flatnonzero((sk.kids>0)&(sk.r<.010)&(sk.parent>=len(ids)))
    per = 16
    out_ = lambda q: outward(q,line[-1]+lean*.3,foot,height)
    spots = pick_outside(rng,sk,np.concatenate((tip,)*5+(near,)*4),leaves_n//per,len(tip),out_,cell=.2)
    m = len(spots); base = sk.p[spots]; out = out_(base)
    aim = unit(sk.course[spots]*.5+out*.5+UP*.25+unit(rng.normal(0,1,(m,3)))*.6)
    length = rng.uniform(.16,.34,m)
    bend = (-UP*rng.uniform(.0,.45,(m,1))+rng.normal(0,.12,(m,3)))*length[:,None]
    # From across the street the twigs stay when the leaves get few: pale ones make a full tree look bare.
    p,side,way,own,s = shoots(wood,rng,base,aim,length,bend,.0022,V(.44,.45,.36),per,'pairs',.004)
    n = len(p); o = out[own]
    ax = unit(side*.75+way*rng.uniform(.5,1.1,(n,1))+rng.normal(0,.16,(n,3))-UP*.08)
    face = unit(way*.6+o*.5+UP*.35+rng.normal(0,.35,(n,3)))
    deep = shade_inside(p,o,cell=.2,reach=1.)
    c = V(.265,.315,.150)*np.exp(rng.normal(0,.16,(n,1)))*(1+rng.normal(0,.05,(n,3)))
    under = rng.uniform(0,1,(n,1))<.26          # the side one sees is the silver underside
    c = np.where(under,V(.50,.545,.40)*rng.uniform(.8,1.15,(n,1)),c)
    c = c*(1-.34*deep[:,None])*(1+deep[:,None]*V(.10,0,-.10))
    c = np.where(rng.uniform(0,1,(n,1))<.012,V(.45,.36,.10),c)
    leaves(leaf,SLIM,p,ax,face,rng.normal(.100,.012,n).clip(.07,.13)*(1.1-.35*s),c,rng,fold=(.1,.6),droop=(-.1,.25),wide=(1.5,2.2),soft=o,weight=.6)
    finish(name,wood,leaf,height,width,depth,site,girth=width_at(trunk))


def mulberry_tree(name,seed,height,width,depth,girth,site,lean,foot,leaves_n,bare=None,phase=0.):
    """Cut back to the same fists every few years: short thick arms, and from each fist a bundle of long straight rods."""
    rng = np.random.default_rng(seed+SEED)
    sk = Frame(rng); lean = np.array(lean,float)
    line = trunk_line(foot,lean,phase,.03)
    ids = sk.path(line,free=False)
    fists = []
    for i in range(7):
        a = phase+i*GOLDEN+rng.normal(0,.2); high = i%2
        arm = sk.limb(ids[-1-int(rng.integers(0,3))],flat(a)+UP*(rng.uniform(1.4,2.6) if high else rng.uniform(.5,.9)),rng.uniform(.55,.95),step=.11,rise=.35,wander=.5)
        fists.append(arm[-1])
    fists.append(sk.limb(ids[-1],UP+flat(phase)*.2,.8,step=.11,wander=.4)[-1])
    top = height; c0 = line[-1]*V(1,1,0)
    for f in fists:
        q = sk.p[f]; away = q-c0; away[2] = 0; away = away/max(.25,np.linalg.norm(away))
        for k in range(12):
            d = unit(away*rng.uniform(.0,1.3)+UP*rng.uniform(.25,1.5)+rng.normal(0,.45,3))
            # as far as the crown reaches in that direction
            t = 1/np.sqrt(((d*V(1/(width*.5),1/(depth*.5),1/(top-foot)))**2).sum())
            here = np.linalg.norm((q-c0-UP*foot)*V(1,1,1))
            l = max(.6,(t-here*.75)*rng.uniform(.62,1.02))
            rod = sk.limb(f,d,l,step=.17,rise=-.10,wander=.22)
            if l>1. and k%2:
                sk.limb(rod[len(rod)//2],unit(d+rng.normal(0,.5,3)),l*.35,step=.17,rise=.1,wander=.3)
    sk.settle(girth,hold=len(ids),tip=.0035)
    # The scars of many cuts swell to a fist.
    for f in fists:
        for i,w in ((f,1.55),(sk.parent[f],1.30)): sk.r[i] *= w
    wood,leaf = Mesh(),Mesh()
    def bark(p):
        h = p[...,2:3]; t = ease(h,foot,foot+1.4)
        return np.clip((V(.62,.56,.48)*(1-t)+V(.72,.64,.52)*t)*(.62+.38*ease(h,-.05,.3)),0,1)
    trunk = skin(wood,sk,ids,rng,0,bark,sides=36,lime=True,flare=.30,knots=9,groove=.03,lobes=4,rough=.10)
    thin = np.flatnonzero((sk.r<.017)&(sk.parent>=0)&(np.arange(len(sk.p))>max(fists)))
    per = 4                                  # leaves sit on the rods themselves, one every 4 to 5 cm, and on short side shoots
    want = leaves_n//per
    out_ = lambda q: outward(q,c0,foot,height)
    pick = pick_outside(rng,sk,np.concatenate((thin,)*6),want,len(thin),out_)
    m = len(pick); base = sk.p[pick]; out = out_(base)
    first = np.arange(m)<len(thin)
    aim = unit(sk.course[pick]*np.where(first,1.,.45)[:,None]+(out*.4+unit(rng.normal(0,1,(m,3)))*.8)*np.where(first,.12,1.)[:,None])
    length = np.where(first,.17,rng.uniform(.12,.32,m))
    bend = rng.normal(0,.02,(m,3))
    p,side,way,own,s = shoots(wood if False else (sw:=Mesh()),rng,base,aim,length,bend,.0024,V(.62,.56,.40),per,'two',.02)
    for q in range(len(sw.p)): wood.add(sw.p[q],sw.n[q],sw.c[q],sw.t[q],sw.f[q])
    n = len(p); o = out[own]
    ax = unit(side*.8+way*.35+o*.25-UP*rng.uniform(.25,1.15,(n,1))+rng.normal(0,.2,(n,3)))
    face = unit(UP*.7+o*.75+rng.normal(0,.38,(n,3)))
    deep = shade_inside(p,o,cell=.28,reach=1.2)
    c = V(.265,.440,.085)*np.exp(rng.normal(0,.17,(n,1)))*(1+rng.normal(0,.06,(n,3)))
    c = np.where(rng.uniform(0,1,(n,1))<.12,c*V(1.35,1.2,1.1),c)
    c = c*(1-.34*deep[:,None])*(1+deep[:,None]*V(.18,0,-.10))
    c = np.where(rng.uniform(0,1,(n,1))<.012+.04*deep[:,None],V(.50,.42,.08)*rng.uniform(.7,1.1,(n,1)),c)
    leaves(leaf,HEART,p,ax,face,rng.normal(.122,.022,n).clip(.07,.17),c,rng,fold=(.05,.5),droop=(.08,.5),wide=(.85,1.2),soft=o,weight=.7,rim=.1)
    finish(name,wood,leaf,height,width,depth,site,girth=width_at(trunk),bare=bare)


def robinia_tree(name,seed,height,width,depth,girth,site,lean,foot,leaves_n,phase=0.):
    rng = np.random.default_rng(seed+SEED)
    sk = Frame(rng); lean = np.array(lean,float)
    line = trunk_line(foot,lean,phase,.05)
    ids = sk.path(line,free=False)
    axis = lambda z: line[-1]*V(1,1,0)+lean*.5*(z-foot)/foot
    limbs = []
    for i in range(4):
        a = phase+i*tau/4+rng.normal(0,.3)
        limbs.append(sk.limb(ids[-1-int(rng.integers(0,4))],flat(a)+UP*rng.uniform(1.2,2.2),(height-foot)*rng.uniform(.5,.72),step=.16,rise=.05,wander=.7))
    for l in limbs: sk.side(l,5,width*.2,turn=.85,rise=.12,wander=.6,first=.25)
    air,_,_ = cloud(rng,[(0,width*.22),(.2,width*.38),(.5,width*.48),(.78,width*.42),(1,width*.14)],foot+.2,height,axis,40,(.5,.95),1100,
                    flat=.5,shell=.35,lobes=.24,squash=depth/width)
    sk.reach(air,step=.16,sight=2.6,near=.32,pull=(0,0,.02),jitter=.22)
    sk.settle(girth,hold=len(ids),tip=.0035)
    wood,leaf = Mesh(),Mesh()
    def bark(p):
        h = p[...,2:3]; t = ease(h,foot,foot+2.)
        return np.clip((V(.62,.59,.55)*(1-t)+V(.60,.55,.48)*t)*(.62+.38*ease(h,-.05,.3)),0,1)
    trunk = skin(wood,sk,ids,rng,0,bark,sides=30,lime=True,flare=.26,knots=5,groove=.035,lobes=4,rough=.08)
    dead(wood,sk,rng,110,foot+.2,height*.8,(.25,.75),V(.52,.47,.42))
    tip = np.flatnonzero(sk.kids==0); near = np.flatnonzero((sk.kids>0)&(sk.r<.012)&(sk.parent>=len(ids)))
    per = 6
    out_ = lambda q: outward(q,line[-1]+lean*.3,foot,height)
    spots = pick_outside(rng,sk,np.concatenate((tip,)*4+(near,)*3),leaves_n//per,len(tip),out_)
    m = len(spots); base = sk.p[spots]; out = out_(base)
    aim = unit(sk.course[spots]*.5+out*.5+unit(rng.normal(0,1,(m,3)))*.6+UP*.05)
    length = rng.uniform(.2,.42,m)
    bend = -UP*(length*rng.uniform(.1,.55,m))[:,None]+rng.normal(0,.03,(m,3))
    p,side,way,own,s = shoots(wood,rng,base,aim,length,bend,.0028,V(.52,.44,.30),per,'spiral',.006)
    n = len(p); o = out[own]
    ax = unit(side*.8+way*.45+o*.2-UP*rng.uniform(.05,.8,(n,1))+rng.normal(0,.2,(n,3)))
    face = unit(UP*.9+o*.5+rng.normal(0,.35,(n,3)))
    deep = shade_inside(p,o)
    c = V(.300,.440,.115)*np.exp(rng.normal(0,.16,(n,1)))*(1+rng.normal(0,.06,(n,3)))
    c = c*(1-.32*deep[:,None])*(1+deep[:,None]*V(.18,0,-.10))
    c = np.where(rng.uniform(0,1,(n,1))<.03,V(.52,.45,.09)*rng.uniform(.75,1.1,(n,1)),c)
    leaves(leaf,FEATHER,p,ax,face,rng.normal(.235,.03,n).clip(.15,.245),c,rng,fold=(-.1,.45),droop=(.05,.55),wide=(.85,1.1),wobble=.012,soft=o,weight=.7)
    finish(name,wood,leaf,height,width,depth,site,girth=width_at(trunk))


# ------------------------------------------------------------------ cypress

def cypress_tree(name,seed,height,width,depth,girth,site,sprays,phase=0.):
    """A column of upright sprays round a dark core; some tips stand off, and there are dents down the side."""
    rng = np.random.default_rng(seed+SEED)
    sk = Frame(rng)
    z = np.concatenate(([-.4,0.],np.arange(.12,height*.93,.12)))
    line = np.outer(z,UP)+np.outer(.03*np.sin(np.maximum(z,0)*1.1+phase),flat(phase))
    ids = sk.path(line,free=False)
    ph = rng.uniform(0,tau,8)
    def edge(t,a):
        e = (width*.5-.13)*np.clip(np.minimum(.45+t*4.2,1),0,1)*np.clip(1-np.maximum(0,(t-.32)/.68)**1.9,0,1)**.75
        return e*(1+.10*np.sin(2*a+ph[0]+t*5)+.08*np.sin(3*a+ph[1]-t*9)+.07*np.sin(5*a+ph[2]+t*17)+.06*np.sin(4*a+ph[3]-t*31))
    # Many thin branches going almost straight up along the stem.
    n = 260 if height>7 else 170
    for k in range(n):
        t = .03+.92*((k+rng.uniform())/n)**.9; a = k*GOLDEN
        e = edge(t,a)*.8
        i = int(np.argmin(np.abs(z-(t*height-e*1.1))))
        q = line[i]; goal = np.interp(t*height,z,line[:,0])*V(1,0,0)+np.interp(t*height,z,line[:,1])*V(0,1,0)+flat(a)*e+UP*t*height
        s = np.linspace(0,1,5)[1:,None]
        sk.path(q+(goal-q)*s+flat(a)*e*.12*np.sin(s*pi),ids[i],free=False)
    sk.settle(girth,smooth=0,hold=len(ids),tip=.003)
    wood,leaf = Mesh(),Mesh()
    trunk = skin(wood,sk,ids,rng,0,lambda p: np.clip(V(.60,.52,.46)*(.7+.3*ease(p[...,2:3],0,.3)),0,1),sides=14,flare=.30,knots=0,groove=.04)
    # The dark inside.
    rows = 34; a = tau*np.arange(20)/20; t = np.linspace(.035,.965,rows)
    r = np.stack([edge(q,a)*.62*(1+.14*np.sin(7*a+q*40)) for q in t])
    r[0] *= .55; r[-1] *= .3
    ring = np.stack((r*np.cos(a),r*np.sin(a),np.repeat((t*height)[:,None],20,1)),2)
    ring[...,:2] += np.stack([np.interp(t*height,z,line[:,k]) for k in (0,1)],1)[:,None]
    grow.loft(wood,ring,V(.12,.17,.08)*rng.uniform(.4,1.4,(rows,20,1)),.01,.24,np.linspace(.05,height/grow.TALL,rows))
    k = np.arange(sprays); t = .025+.965*((k+rng.uniform(0,1,sprays))/sprays)**.86; a = k*GOLDEN+rng.normal(0,.2,sprays)
    e = edge(t,a)*rng.uniform(.66,.97,sprays)
    loose = rng.uniform(0,1,sprays)<.05
    e = e*np.where(loose,1.05,1)
    base = np.stack((e*np.cos(a),e*np.sin(a),t*height-.10),1)
    base[:,0] += np.interp(t*height,z,line[:,0]); base[:,1] += np.interp(t*height,z,line[:,1])
    o = np.stack((np.cos(a),np.sin(a),np.full(sprays,.12)),1)
    aim = unit(UP*rng.uniform(.8,1.5,(sprays,1))+o*rng.uniform(.1,.75,(sprays,1))+rng.normal(0,.18,(sprays,3)))
    length = rng.uniform(.12,.28,sprays)
    deep = 1-ease(e/np.maximum(edge(t,a),1e-3),.6,.95)
    c = V(.185,.255,.095)*np.exp(rng.normal(0,.16,(sprays,1)))*(1+rng.normal(0,.05,(sprays,3)))*(1-.5*deep[:,None])
    c = np.where(rng.uniform(0,1,(sprays,1))<.02,V(.30,.20,.09),c)
    brush(leaf,base,aim,length,rng.normal(0,.02,(sprays,3)),24,rng.uniform(.085,.145,sprays),.017,c,rng,spread=(.25,.85),soft=o,curve=-.12)
    finish(name,wood,leaf,height,width,depth,site,girth=width_at(trunk))


# ------------------------------------------------------------------ fan palm

def palm_tree(name,seed,height,width,depth,girth,site,trunk_top,fronds,dry,blade,phase=0.):
    rng = np.random.default_rng(seed+SEED)
    wood,leaf = Mesh(),Mesh()
    z = np.concatenate(([-.4,-.1,0,.08,.18,.32,.5,.75,1.,1.2],np.arange(1.35,trunk_top,.15),[trunk_top,trunk_top+.14,trunk_top+.24]))
    t = np.maximum(z,0)/trunk_top
    line = np.outer(z,UP)+np.outer(.10*np.sin(t*2.6),flat(phase)); line -= line[2]*V(1,1,0)
    r = girth*np.interp(z,[-.4,0,.2,.5,1,trunk_top*.75,trunk_top-.1,trunk_top+.12,trunk_top+.24],[1.5,1.45,1.2,1.05,1,.95,1.15,.9,.3])
    bark = lambda p: np.clip(V(.95,.92,.88)*(.55+.45*ease(p[...,2:3],-.05,.3))*rng.uniform(.85,1.05,p.shape[:-1]+(1,)),0,1)
    trunk = tube(wood,line,r,20,3,bark,rng,rough=.035,close=True)
    at = lambda h: np.stack([np.interp(h,z,line[:,k]) for k in range(3)],-1)
    # Feet of old leaves with brown fibre, thick under the crown and worn off lower down.
    n = 170; h = trunk_top-(trunk_top-.45)*rng.uniform(0,1,n)**1.5; a = np.arange(n)*GOLDEN
    o = np.stack((np.cos(a),np.sin(a),np.zeros(n)),1)
    strands(wood,at(h)+o*girth*.85,unit(o*.55+UP),rng.uniform(.08,.20,n),rng.uniform(.018,.034,n),o*.03,V(.80,.68,.52)*rng.uniform(.6,1.1,(n,1)),rng,rows=3,sides=4,tile=3)
    n = 420; h = trunk_top-.05-(trunk_top-.6)*rng.uniform(0,1,n)**1.8; a = rng.uniform(0,tau,n); o = np.stack((np.cos(a),np.sin(a),np.zeros(n)),1)
    strands(wood,at(h)+o*girth*.95,unit(o*.5+rng.normal(0,.6,(n,3))-UP*.3),rng.uniform(.06,.2,n),.0035,-UP*.05*rng.uniform(0,1,(n,1)),V(.50,.36,.22)*rng.uniform(.6,1.2,(n,1)),rng,tile=3)
    # Leaves: stalk, then a pleated fan; its fingers are free from the middle on and hang at the tips.
    total = fronds+dry
    for i in range(total):
        old = i<dry
        s = (i-dry)/max(1,fronds-1)
        a = i*GOLDEN+rng.normal(0,.12); e,w = flat(a),flat(a+pi/2)
        lift = rng.uniform(-1.35,-1.02) if old else -.62+s*1.95+rng.normal(0,.09)
        root = at(np.array(trunk_top-.12+(.26*s if not old else -.15*rng.uniform())))+e*girth*.6
        long_ = blade*(rng.uniform(.75,.95) if old else rng.uniform(1.0,1.35))
        dirn = e*np.cos(lift)+UP*np.sin(lift)
        sag = -UP*long_*(.05 if old else .16*np.cos(lift))
        q = [root+dirn*long_*v+sag*v*v for v in (0,.35,.7,1)]
        tint = V(.52,.36,.17) if old else V(.40,.50,.17)
        tube(wood,q,[.022,.014,.011,.008],4,0,lambda p: np.broadcast_to(np.clip(tint*1.7,0,1),p.shape),rng)
        hub = q[-1]; mid = unit(q[-1]-q[-2]); mid = unit(mid-UP*(.12 if not old else .0))
        nrm = unit(np.cross(mid,w)); nrm = nrm if (nrm@UP>0 or old) else -nrm
        w = np.cross(nrm,mid)
        fingers = 34; open_ = rng.uniform(1.75,2.15) if not old else rng.uniform(.9,1.4)
        b = np.linspace(-open_,open_,fingers+1); R = blade*rng.uniform(.88,1.1)*(1 if not old else .85)
        ray = lambda b: np.cos(b)[:,None]*mid+np.sin(b)[:,None]*w
        bowl = lambda b: nrm*(-.10*(b/1.9)**2*R)[:,None] if False else np.outer(-.13*(b/1.9)**2*R,nrm)
        cut = R*(.46+.03*np.cos(3*b))
        v = hub+ray(b)*cut[:,None]+bowl(b)
        bm = (b[1:]+b[:-1])/2; L = R*(1-.22*(np.abs(bm)/open_)**2)*rng.uniform(.93,1.06,fingers)
        ridge = hub+ray(bm)*(R*.5)+bowl(bm)+nrm*R*.030
        hang = rng.uniform(.03,.16,fingers)*(1.3 if not old else 2.6)
        way = ray(bm+rng.normal(0,.03,fingers)); acr = np.cross(nrm,way)
        far = hub+way*(L*.80)[:,None]+bowl(bm)-UP*(hang*R*.55)[:,None]; hw = (R*open_/fingers*.36)
        l,rr = far-acr*hw,far+acr*hw
        tips = hub+way*(L*.98)[:,None]+bowl(bm)-UP*(hang*R*1.9)[:,None]
        k = fingers; P = np.vstack((hub[None],v,ridge,l,rr,tips))
        V0,V1,RI,LL,RR,TT = 1+np.arange(k),2+np.arange(k),k+2+np.arange(k),2*k+2+np.arange(k),3*k+2+np.arange(k),4*k+2+np.arange(k); O = np.zeros(k,int)
        F = np.concatenate([np.stack(x,1) for x in ((O,V0,RI),(O,RI,V1),(V0,LL,RI),(RI,LL,RR),(RI,RR,V1),(LL,TT,RR))])
        g = np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); wrong = (g@nrm)<0; F[wrong] = F[wrong][:,[0,2,1]]
        U = np.empty((len(P),2)); c = V(.625,.02)
        U[0] = c; frac = np.arange(k)%6
        U[1:k+2,0] = .502+.0405*(np.arange(k+1)%6)+.001; U[1:k+2,1] = .5
        # each finger takes one pleat of the picture
        pl = .505+.04*(np.arange(k)%6)
        U[V0,0] = np.where(np.arange(k)%2,pl+.036,pl); U[RI,0] = pl+.018; U[LL,0] = pl+.004; U[RR,0] = pl+.032; U[TT,0] = pl+.018
        U[RI,1] = .52; U[LL,1] = U[RR,1] = .8; U[TT,1] = .985
        shade = np.concatenate(([.55],np.full(k+1,.72),np.full(k,1.05),np.full(k,.95),np.full(k,1.),rng.uniform(.75,1.15,k)))[:,None]*rng.uniform(.8,1.2)
        green = tint if old else V(.255,.335,.105)*(1+.25*s)
        C = green*shade*np.exp(rng.normal(0,.05,(len(P),1)))
        if not old: C[TT[0]:] = np.where(rng.uniform(0,1,(k,1))<.35,V(.45,.36,.16),C[TT[0]:])
        nn = np.tile(nrm,(len(P),1)); nn[RI] = unit(nrm+way*.15); nn[LL] = unit(nrm-acr*.35); nn[RR] = unit(nrm+acr*.35); nn[TT] = unit(nrm+way*.5)
        leaf.add(P,unit(nn+unit(e+UP*.8)*.25),np.clip(C,0,1),U,F)
    finish(name,wood,leaf,height,width,depth,site,girth=width_at(trunk))


# ------------------------------------------------------------------ clipped bushes, hedge, oleander

GREEN = V(.250,.385,.085)

def skin_leaves(leaf,rng,p,o,size,kind,color,young=.14,inside=None):
    """Small leaves on the clipped surface of a bush: they look outwards, a few new shoots stand out of the cut."""
    n = len(p)
    ax = unit(o*rng.uniform(.0,.75,(n,1))+UP*rng.uniform(-.2,.8,(n,1))+rng.normal(0,.6,(n,3)))
    face = unit(o+UP*.35+rng.normal(0,.42,(n,3)))
    c = color*np.exp(rng.normal(0,.20,(n,1)))*(1+rng.normal(0,.06,(n,3)))
    c = np.where(rng.uniform(0,1,(n,1))<young,c*V(1.45,1.25,1.1),c)
    if inside is not None: c = c*(1-.6*inside[:,None])
    c = np.where(rng.uniform(0,1,(n,1))<.012,V(.45,.33,.09),c)
    leaves(leaf,kind,p,ax,face,size,c,rng,fold=(.1,.6),droop=(.0,.35),wide=(.8,1.2),soft=o,weight=.6)


def bush_round(name,seed,height,width,depth,site,count):
    rng = np.random.default_rng(seed+SEED)
    wood,leaf = Mesh(),Mesh()
    c = V(0,0,height*.52); half = V(width*.5,depth*.5,height*.5)
    for k in range(9):
        a = k*GOLDEN; b = flat(a)*.05*(k>0)
        tube(wood,[b-UP*.4,b,b+flat(a)*.10+UP*.16,b+flat(a)*.24+UP*.42],[.022,.020,.017,.010],7,0,lambda p: np.broadcast_to(V(.6,.53,.45),p.shape),rng)
    ph = rng.uniform(0,tau,6)
    dent = lambda d: 1+.05*np.sin(4*d[:,0]+ph[0])*np.sin(4*d[:,1]+ph[1])+.05*np.sin(6*d[:,2]+ph[2]+3*d[:,0])+.03*np.sin(9*d[:,1]+ph[3])
    body(wood,c,half*.76,rng,V(.13,.20,.07),lumps=.12,square=2.15,floor=.06)
    d = unit(rng.normal(0,1,(count,3))*V(1,1,.95)); s = rng.uniform(0,1,count)
    e = (np.abs(d)**2.1).sum(1)**(-1/2.1)*dent(d)
    r = .80+.19*s**.6
    p = c+d*(e*r)[:,None]*half; p[:,2] = np.maximum(p[:,2],.05+rng.uniform(0,.05,count))
    twigs(wood,rng,p[:260],c+d[:260]*half*.6)
    skin_leaves(leaf,rng,p,d,rng.normal(.043,.007,count).clip(.025,.062),OVAL,GREEN,inside=1-ease(r,.78,.95))
    finish(name,wood,leaf,height,width,depth,site,fixed=0.)


def twigs(wood,rng,tip,root):
    d = tip-root
    strands(wood,root,unit(d),np.linalg.norm(d,axis=1),.003,rng.normal(0,.012,d.shape),V(.55,.48,.36),rng)


def bush_cloud(name,seed,height,width,depth,site,count):
    """Two bare stems with a clipped cap each."""
    rng = np.random.default_rng(seed+SEED)
    wood,leaf = Mesh(),Mesh()
    girth = 0
    for i,sx in enumerate((-1,1)):
        x = sx*width*.235; c = V(x,.05*sx,height*(.76 if sx<0 else .72)); half = V(width*.265,depth*.5,height*(.24 if sx<0 else .21))
        foot = V(sx*.11,0,0)
        zz = V(-.4,0,.3,.6,.9,1.,1.1); path = np.stack([foot+(c-foot)*V(1,1,0)*max(0,q/1.1)**1.4+UP*q+flat(q*3+i)*.012 for q in zz])
        rings = tube(wood,path,[.040,.037,.032,.030,.030,.030,.026],10,0,lambda p: np.broadcast_to(V(.62,.56,.48),p.shape),rng,rough=.07)
        girth += np.ptp(rings[5][:,0])
        n = 60; d = unit(rng.normal(0,1,(n,3))); twigs(wood,rng,c+d*half*.8,np.tile(path[-2],(n,1)))
        body(wood,c,half*.76,rng,V(.13,.20,.07),lumps=.14,rows=10,sides=18,square=2.3)
        m = count//2; d = unit(rng.normal(0,1,(m,3))); r = .78+.21*rng.uniform(0,1,m)**.6
        ph = rng.uniform(0,tau,3)
        e = (np.abs(d)**2.3).sum(1)**(-1/2.3)*(1+.07*np.sin(5*d[:,0]+ph[0])*np.sin(5*d[:,1]+ph[1])+.05*np.sin(7*d[:,2]+ph[2]))
        skin_leaves(leaf,rng,c+d*(e*r)[:,None]*half,d,rng.normal(.043,.007,m).clip(.025,.062),OVAL,GREEN*V(.95,1,1),inside=1-ease(r,.76,.95))
    finish(name,wood,leaf,height,width,depth,site,girth=girth,fixed=1.0)


def hedge(name,seed,height,width,depth,site,count):
    """Two metres of clipped hedge that fits to its own copy: what leaves on the right comes in on the left."""
    rng = np.random.default_rng(seed+SEED)
    wood,leaf = Mesh(),Mesh()
    wave = lambda x,f,p: np.sin(pi*f*x+p)               # repeats every 2 m
    ph = rng.uniform(0,tau,8)
    top = lambda x: height*(.955+.012*wave(x,1,ph[0])+.012*wave(x,3,ph[1]))
    wall = lambda x,z,s: depth*.5*(.93+.03*wave(x,2,ph[2+s])+.03*wave(x,5,ph[4+s]+z*5))
    for k in range(10):
        b = V(-.9+.2*k+rng.uniform(-.05,.05),rng.uniform(-.06,.06),0)
        for j in range(3):
            q = V(rng.uniform(-.06,.06),rng.uniform(-.16,.16),0)
            tube(wood,[b-UP*.4,b,b+q*.4+UP*.16,b+q+UP*.5],[.016,.015,.012,.007],5,0,lambda p: np.broadcast_to(V(.6,.53,.45),p.shape),rng)
    # dark inside, open at both ends where the next piece goes on
    xs = np.linspace(-1,1,21); rows = []
    for x in xs:
        a,b,t = wall(x,.4,0)*.80,wall(x,.4,1)*.80,top(x)-.09
        rows.append([(x,-a*.85,.10),(x,-a,.35),(x,-a,t-.10),(x,-a*.8,t),(x,0,t+.01),(x,b*.8,t),(x,b,t-.10),(x,b,.35),(x,b*.85,.10),(x,0,.08)])
    ring = np.array(rows)[:,::-1]
    grow.loft(wood,ring,np.broadcast_to(V(.13,.20,.07),ring.shape)*np.interp(np.arange(21)%20,[0,19],[1,1.])[:,None,None],.01,.24,np.linspace(.05,.38,21))
    areas = V(height,height,depth*1.1); part = rng.choice(3,count,p=areas/areas.sum())
    x = rng.uniform(-1,1,count); s = rng.uniform(0,1,count)**.6; z = rng.uniform(.07,1,count)*(height*.94); y = np.empty(count); o = np.zeros((count,3))
    for q,sg in ((0,-1),(1,1)):
        m = part==q; y[m] = sg*wall(x[m],z[m],q)*(.80+.19*s[m]); o[m,1] = sg
    m = part==2; y[m] = rng.uniform(-1,1,m.sum())*depth*.45; z[m] = top(x[m])-.085*(1-s[m]); o[m,2] = 1
    # rounded upper edges
    edge_ = np.maximum(0,z-(height*.84))*np.maximum(0,np.abs(y)-depth*.36)*22
    z = z-edge_; o = unit(o+np.stack((np.zeros(count),np.sign(y)*(m*np.abs(y)*1.5),(~m)*np.maximum(0,z-.65)*2),1))
    p = np.stack((x,y,z),1)
    size = rng.normal(.043,.007,count).clip(.025,.062)
    room = (1-np.abs(x))                       # near the joint a leaf shrinks or moves so that it ends inside the piece
    x[room<.03] *= .985; p[:,0] = x
    twigs(wood,rng,p[:240]*V(.985,1,1),np.stack((x[:240]*.93,y[:240]*.3,z[:240]*.7),1))
    skin_leaves(leaf,rng,p,o,size,OVAL,GREEN,inside=1-ease(s,.0,.75))
    q = leaf.p; q[-1][:,0] = np.clip(q[-1][:,0],-1+1e-4*rng.uniform(0,1,len(q[-1])),1-1e-4*rng.uniform(0,1,len(q[-1])))
    finish(name,wood,leaf,height,width,depth,site,fixed=0.)


def oleander_bush(name,seed,height,width,depth,site,stems,per_shoot,phase=0.):
    """Many stems from one root, leaves in threes near the ends, bunches of pink flowers on top."""
    rng = np.random.default_rng(seed+SEED)
    wood,leaf = Mesh(),Mesh()
    base,aim,length = [],[],[]
    for k in range(stems):
        a = k*GOLDEN; out = np.sqrt((k+.5)/stems)
        b = flat(a)*.10*out
        l = height*rng.uniform(.46,.68)*(1-.30*out**3); d = unit(UP+flat(a)*(.05+.80*out**1.4)+rng.normal(0,.07,3))
        path = [b-UP*.4*(1)+b*.0,b,b+d*l*.35,b+d*l*.7+UP*.02,b+d*l+UP*.06]
        tube(wood,path,[.017,.016,.013,.010,.007],5,0,lambda p: np.broadcast_to(V(.70,.68,.56),p.shape),rng)
        for j in range(9):
            t = rng.uniform(.03,1) if j else 1.
            q = np.array(path[1])+(np.array(path[4])-path[1])*t
            base.append(q); aim.append(unit(d*.8+UP*(.1+.4*t)+flat(a+rng.normal(0,.6))*(.9-.75*t)+rng.normal(0,.32 if j else .12,3))); length.append(height*rng.uniform(.18,.34))
    base,aim,length = np.array(base),np.array(aim),np.array(length); m = len(base)
    bend = (flat(0)*0+np.stack((aim[:,0],aim[:,1],np.zeros(m)),1)*.25-UP*.03)*length[:,None]
    p,side,way,own,s = shoots(wood,rng,base,aim,length,bend,.0055,V(.55,.60,.36),per_shoot,'spiral',.004,start=.18)
    n = len(p); o = outward(p,V(0,0,0),0,height)
    ax = unit(side*.85+way*(.25+.9*s[:,None])+rng.normal(0,.12,(n,3))-UP*.12)
    face = unit(way*.7+UP*.5+o*.35+rng.normal(0,.25,(n,3)))
    deep = shade_inside(p,o,cell=.2,reach=.8)
    c = V(.190,.300,.095)*np.exp(rng.normal(0,.17,(n,1)))*(1+rng.normal(0,.05,(n,3)))*(1-.42*deep[:,None])*(1+deep[:,None]*V(.18,0,-.1))
    c = np.where(rng.uniform(0,1,(n,1))<.02+.03*deep[:,None],V(.55,.45,.08),c)
    leaves(leaf,LONG,p,ax,face,rng.normal(.135,.022,n).clip(.08,.19),c,rng,fold=(.1,.5),droop=(-.05,.45),wide=(.9,1.25),soft=o,weight=.5)
    # flowers: bunches of five-petalled blossoms
    tip = base+aim*length[:,None]+bend; up = np.argsort(-(tip[:,2]+rng.normal(0,.18,m)))[:int(m*.66)]
    b = np.repeat(tip[up],13,0); k = len(b); at = b+unit(rng.normal(0,1,(k,3))+UP*.6)*rng.uniform(.03,.10,(k,1)); fo = unit(at-b+UP*.05+rng.normal(0,.02,(k,3)))
    x,y = across(fo); ang = tau*np.arange(5)/5+rng.uniform(0,tau,(k,1))
    ray = (np.cos(ang)[...,None]*x[:,None]+np.sin(ang)[...,None]*y[:,None]).reshape(-1,3); f5 = np.repeat(fo,5,0)
    tone = np.repeat(V(.96,.25,.42)*rng.uniform(.8,1.12,(k,1))*(1+rng.normal(0,.05,(k,3))),5,0)
    leaves(leaf,PETAL,np.repeat(at,5,0),unit(ray+f5*.45),unit(f5-ray*.45),.031,tone,rng,fold=(-.2,.2),droop=(.1,.5),soft=np.repeat(outward(at,V(0,0,0),0,height),5,0),weight=.4)
    finish(name,wood,leaf,height,width,depth,site,fixed=0.)


# ------------------------------------------------------------------ the pit round a street tree

def pit(name='TreePit',seed=901):
    """Four stones with worn edges, mitred at the corners, dry soil and a few fallen leaves in between."""
    rng = np.random.default_rng(seed+SEED)
    wood,leaf = Mesh(),Mesh()
    profile = np.array([(.6,0),(.6,.138),(.596,.146),(.588,.15),(.518,.15),(.508,.146),(.503,.137),(.5,.03)])
    for j in range(4):
        e,t = np.round(flat(j*pi/2)),np.round(flat(j*pi/2+pi/2))
        tone = V(.36,.35,.335)*(.92,1.,.97,.9)[j]
        k = 9; s = np.linspace(-1,1,k)
        chip = rng.normal(0,.0016,(len(profile),k)); chip[0] = chip[-1] = 0; chip[:,0] = chip[:,-1] = 0
        ring = np.array([[e*(r+chip[a,b]*(a<4))+t*(r*s[b])+UP*(z+chip[a,b]*.5*(0<a<7)) for b in range(k)] for a,(r,z) in enumerate(profile)])
        ring[:,:,2] = np.minimum(ring[:,:,2],.15)
        run = np.concatenate(([0],np.cumsum(np.linalg.norm(np.diff(profile,axis=0),axis=1))))
        for a in range(len(profile)-1):
            q = ring[a:a+2]; n = unit(np.cross(q[0,-1]-q[0,0],q[1,0]-q[0,0]))
            uv = np.stack((np.broadcast_to(.503+.2*(s+1)/2,(2,k)),np.broadcast_to((.16+j*.21+run[a:a+2]/grow.TALL)[:,None],(2,k))),2)
            i = np.arange(k-1); f = np.concatenate((np.stack((i,i+1,i+k+1),1),np.stack((i,i+k+1,i+k),1)))
            c = tone*rng.uniform(.88,1.06,(2,k,1))*(.62 if a in (0,6) else 1.)
            wood.add(q,np.tile(n,(2*k,1)),c,uv,f)
    m = 22; g = np.linspace(-.5,.5,m); X,Y = np.meshgrid(g,g)
    h = .045+.012*np.sin(X*9+1)*np.sin(Y*8)+rng.normal(0,.006,X.shape)
    edge = (np.abs(X)>.499)|(np.abs(Y)>.499); h[edge] = .032
    P = np.stack((X,Y,h),2); gy,gx = np.gradient(h,g,g); N = unit(np.stack((-gx,-gy,np.ones_like(h)),2))
    i = (np.arange(m-1)[:,None]*m+np.arange(m-1)).ravel()
    wet = 1-.45*ease(np.maximum(np.abs(X),np.abs(Y)),.38,.5)
    wood.add(P,N,(V(.62,.50,.38)*rng.uniform(.65,1.1,X.shape+(1,)))*wet[...,None],np.stack((.01+.23*(X+.5)/1.,.2+(Y+.5)/grow.TALL),2),np.concatenate((np.stack((i,i+1,i+m+1),1),np.stack((i,i+m+1,i+m),1))))
    n = 34; p = np.stack((rng.uniform(-.44,.44,n),rng.uniform(-.44,.44,n),rng.uniform(.056,.066,n)),1)
    a = rng.uniform(0,tau,n); ax = np.stack((np.cos(a),np.sin(a),rng.uniform(-.05,.12,n)),1)
    c = V(.42,.27,.10)*rng.uniform(.5,1.2,(n,1))*(1+rng.normal(0,.1,(n,3)))
    leaves(leaf,OVAL,p,ax,UP+rng.normal(0,.12,(n,3)),rng.uniform(.03,.07,n),c,rng,fold=(-.3,.4),droop=(-.2,.1))
    k = 5; p = np.array([(.2,-.3,.075),(-.33,.1,.075),(.05,.36,.075),(-.2,-.36,.075),(.34,.22,.075)])
    a = rng.uniform(0,tau,k)
    leaves(leaf,PLANE,p,np.stack((np.cos(a),np.sin(a),np.full(k,.02)),1),np.tile(UP,(k,1)),rng.uniform(.10,.14,k),V(.45,.30,.12)*rng.uniform(.7,1.1,(k,1)),rng,fold=(-.1,.3),droop=(-.1,.05))
    finish(name,wood,leaf,.15,1.2,1.2,'street',fixed=0.)


START = time.time()
SEED = 0
JOBS = [
    ('EldarPineA',lambda: pine_tree('EldarPineA',2081,9.8,8.2,7.6,.208,'boulevard',(1.25,.45,0),4.9,
        [(0,.20),(.2,.42),(.5,.49),(.75,.42),(1,.20)],11400,needles=20,phase=.36,clumps=44,size=(.65,1.35),flat=.62,wave=.24,low=5.3,
        side=[(4.3,3.4,1.5,.75),(4.5,3.75,1.95,.6),(4.4,3.1,2.1,.55)])),
    ('EldarPineB',lambda: pine_tree('EldarPineB',7189,7.6,6.0,5.8,.190,'hill',(.35,-.3,0),2.0,
        [(0,.34),(.15,.47),(.35,.46),(.6,.34),(.82,.20),(1,.05)],9800,needles=20,phase=2.35,clumps=64,size=(.5,1.0),flat=.75,low=1.3,upright=.6,forks=(.2,.3),fringe=46)),
    ('EldarPineC',lambda: pine_tree('EldarPineC',6013,12.8,8.6,7.6,.222,'park',(-2.1,.5,0),6.6,
        [(0,.16),(.18,.36),(.45,.48),(.72,.44),(1,.18)],12200,needles=20,phase=3.28,clumps=46,size=(.65,1.35),flat=.66,wave=.30,low=7.1,
        side=[(6.0,.4,1.6,.85),(6.2,.8,2.0,.7),(6.1,.0,2.2,.6),(6.3,3.5,1.5,.75),(6.4,3.9,1.9,.6)])),
    ('EldarPineD',lambda: pine_tree('EldarPineD',4242,10.6,3.7,3.6,.150,'street',(.12,.08,0),3.4,
        [(0,.38),(.12,.49),(.32,.47),(.6,.37),(.83,.215),(1,.04)],11600,needles=20,phase=1.1,scaffold=0,clumps=100,size=(.36,.72),flat=1.1,low=2.4,upright=1.0,
        reach=(.09,.15),core=.74,wave=.03,shell=.8,lobes=.14,bite=.13,dry=0,fringe=0,thick=.016)),
    ('PlaneA',lambda: plane_tree('PlaneA',5024,12.5,9,8.6,.276,'street',(.25,.10,0),2.9,True,bare='PlaneBare')),
    ('PlaneB',lambda: plane_tree('PlaneB',1066,14.4,9,9.2,.282,'park',(-.35,.3,0),3.5,False,scaffold=4,phase=2.3)),
    ('OliveA',lambda: olive_tree('OliveA',5012,4.25,4,4.04,.225,'yard',(.12,.05,0),1.3,33000)),
    ('OliveB',lambda: olive_tree('OliveB',5034,4.95,4,3.97,.165,'park',(-.18,.1,0),1.5,33000,phase=3.1)),
    ('MulberryA',lambda: mulberry_tree('MulberryA',1042,6,6,5.88,.272,'yard',(.10,.04,0),2.3,26000,bare='MulberryBare',phase=.2)),
    ('AcaciaA',lambda: robinia_tree('AcaciaA',5314,8,7,6.93,.170,'street',(-.18,.08,0),2.6,8600,phase=.9)),
    ('CypressA',lambda: cypress_tree('CypressA',52,9,1.6,1.54,.097,'park',2300)),
    ('CypressB',lambda: cypress_tree('CypressB',69,6,1.2,1.15,.072,'park',1350,phase=2.)),
    ('CypressC',lambda: cypress_tree('CypressC',77,8.4,3.3,3.2,.150,'park',7400,phase=1.)),
    ('PalmA',lambda: palm_tree('PalmA',228,7,4.5,4.42,.180,'boulevard',5.35,34,12,.92)),
    ('PalmB',lambda: palm_tree('PalmB',212,4,3.7,3.33,.156,'boulevard',2.55,30,8,.80,phase=1.)),
    ('BushRound',lambda: bush_round('BushRound',15,1.2,1.2,1.2,'park',10500)),
    ('BushCloud',lambda: bush_cloud('BushCloud',2,1.6,1.55,1.12,'street',9000)),
    ('HedgePiece',lambda: hedge('HedgePiece',39,.9,2,.6,'street',11000)),
    ('Oleander',lambda: oleander_bush('Oleander',143,2.2,2.05,1.92,'boulevard',22,33)),
    ('TreePit',pit),
]


if __name__=='__main__':
    for name,job in JOBS:
        if ONLY is None or name in ONLY: job()
    if 'tries' in args:         # a contest of seeds: PlaneA, PlaneAb, PlaneAc ... in one test file
        for k in range(1,int(args['tries'])):
            SEED = 1000*k
            for name,job in JOBS:
                if name in ONLY:
                    was = list(plants); keep = dict(sheet)
                    job()
                    new = plants[len(was):]; plants[len(was):] = [(q[0]+chr(97+k),*q[1:]) for q in new]
                    for q in new: sheet[q[0]+chr(97+k)] = sheet[q[0]]; sheet[q[0]] = keep[q[0]]
    order = ['EldarPineA','EldarPineB','EldarPineC','EldarPineD','OliveA','OliveB','PlaneA','PlaneBare','PlaneB','MulberryA','MulberryBare','AcaciaA',
             'CypressA','CypressB','CypressC','PalmA','PalmB','BushRound','BushCloud','HedgePiece','Oleander','TreePit']
    order += [q[0] for q in plants if q[0] not in order]
    plants.sort(key=lambda q: order.index(q[0]))
    from surfaces import pictures
    write(OUT,plants,pictures())
    text = json.dumps({k:sheet[k] for k in order if k in sheet},indent=2)+'\n'
    (ROOT/'trees.json' if ONLY is None and OUT.parent==ROOT else OUT.with_suffix('.json')).write_text(text)
    (ROOT/'target').mkdir(exist_ok=True)
    if ONLY is None: (ROOT/'target'/'weights.json').write_text(json.dumps(dict(weight,file=OUT.stat().st_size/1e6,pictures=OUT.stat().st_size/1e6-sum(weight.values()))))
    print(OUT,round(OUT.stat().st_size/1e6,1),'MB,',sum(s['triangles'] for s in sheet.values()),'triangles,',round(time.time()-START,1),'s')
