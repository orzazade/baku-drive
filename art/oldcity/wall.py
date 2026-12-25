"""Double-sided rampart. X runs along the wall, +Z looks out of the city."""
from craft import *
from build import leaves

bed=.872
walk=6.22
crown=7.30
parts={}
rows=[-2+i*8.22/31 for i in range(32)]+[6.49,6.76,7.03,crown]

def tooth(x,y,z,w=.68):
    # Two courses and a rounded, slightly pointed tip, as at the Double Gates.
    outline=[(.5,0),(.5,.15),(.44,.27),(.33,.37),(.14,.47),(0,.5),
             (-.14,.47),(-.33,.37),(-.44,.27),(-.5,.15),(-.5,0)]
    box(tint(sand,rng.uniform(.77,1)),x,y,z,w+.026,.201,.421,'u')
    pts=[(x+u*w,y+.2+v) for u,v in outline]
    k=tint(sand,rng.uniform(.74,1.06))
    for depth,order in ((z-.014,1),(z-.411,-1)):
        for j in range(1,len(pts)-1):
            face(k,[(*p,depth) for p in (pts[0],pts[j],pts[j+1])][::order])
    for a,b in zip(pts,pts[1:]):
        face(k,[(*a,z-.411),(*b,z-.411),(*b,z-.014),(*a,z-.014)])

def course(l,r,b,t,j,variant,side=1,join=False):
    # Identical outer halves of the crossing stones on all three modules.
    edge=random.Random(733+j)
    start=l
    bounds=[]
    if join and l==-2: bounds.append(-2+edge.uniform(.17,.377))
    end=2-edge.uniform(.16,.382) if join and r==2 else r
    u=bounds[-1] if bounds else l
    n=max(1,round((end-u)/rng.uniform(.43,.59)))
    bounds+=[u+(end-u)*(i+rng.uniform(-.234,.234))/n for i in range(1,n)]+[end]
    if r>end: bounds.append(r)
    for x in bounds:
        seam=('l' if start==-2 else 'r' if x==2 else '') if join else ''
        phase=variant*3.1+side
        field=sin(b*1.65+phase)*cos(start*2.4+phase)+.52*sin(start*4+b*1.1)
        k=.877+.117*field+rng.gauss(0,.094)
        if seam: k=.87+random.Random(931+j).uniform(-.11,.11)
        damp=.32*max(0,1-max(0,b)/1.64)
        if not seam:
            # Dark repairs and rising damp follow the beds across several cuts.
            damp+=.26*max(0,sin(start*2.1+phase+.32*b)*cos(.95*b+phase)-.24)
            damp+=.13*max(0,1-abs(b-.21))*(.45+.45*cos(start*3+phase))
        if b>4.9: damp+=.076*max(0,sin(start*6.28+.9))
        block(tint(sand,max(.24,k-damp)),start,x,b,t,.024 if seam else rng.uniform(.016,.025),.016,seam)
        start=x

def slit(x,b,t,front,back):
    l,r=x-.084,x+.084
    for a,d in ((l,1),(r,-1)):
        face(shade,[(a,b,front),(a,b,back),(a,t,back),(a,t,front)][::d])
    for h,d in ((b,1),(t,-1)):
        face(sand,[(l,h,front),(r,h,front),(r,h,back),(l,h,back)][::d])

def shrub(x,y,z,r):
    for i in range(8):
        a=pi*i/7
        end=(x+cos(a)*r,y+sin(a)*r*.81-.036,z+r*rng.uniform(.47,1.07))
        line(walnut,(x,y,z-.055),end,.012)
        leaves(*end,r*.47)

def run(variant):
    broken=variant==3
    mesh.make_part()
    for side in (1,-1):
        for j,(b,t) in enumerate(zip(rows,rows[1:])):
            start=len(mesh.verts)
            r=2 if not broken else max(-1.24,2-.36*max(0,j-22))
            slots=[x for x in (-1.5,-.5,.5,1.5) if x<r-.1] if j in (32,33) else []
            l=-2
            for x in slots:
                course(l,x-.084,b,t,j,variant,side,True)
                l=x+.084
            course(l,r,b,t,j,variant,side,True)
            depth=bed if side==1 else -bed if j<31 else .446
            if side==-1:
                for i in range(start,len(mesh.verts)):
                    x,y,z=mesh.verts[i]
                    mesh.verts[i]=(-x,y,z)
                # Reflection of the rear course also reverses winding.
                for i in range(len(mesh.indices)-1,-1,-1):
                    if mesh.indices[i][0]<start: break
                    mesh.indices[i]=mesh.indices[i][::-1]
            turn(start,0 if side==1 else pi,z=depth)
            if broken and side==1:
                q=.446 if j>=31 else -bed
                start=len(mesh.verts)
                if r==2:
                    for i in range(4):
                        panel(tint(sand,rng.uniform(.53,.85)),-bed+(i+.5)*bed/2,b,0,bed/2,t-b)
                else:
                    course(-bed,-q,b,t,j,variant)
                turn(start,pi/2,r,0)
                prev=2-.36*max(0,j-23)
                if prev>r and j<=31:
                    face(lime,[(r,b,bed),(prev,b,bed),(prev,b,-bed),(r,b,-bed)])
    end=-1.24 if broken else 2.
    for x in (-1.5,-.5,.5,1.5):
        if x>end: break
        slit(x,6.49,7.03,bed,.446)
        tooth(x,crown,.899)
    for i in range(8):
        l=-2+i*.5
        if l>=end: break
        r=min(l+.5,end)
        for y,a,b in ((crown,.446,bed),(walk,-bed,.446)):
            face(tint(sand,rng.uniform(.74,.94)),[(l,y,b),(r,y,b),(r,y,a),(l,y,a)])
    if variant in (1,2):
        shrub(-.839 if variant==1 else .426,rows[16 if variant==1 else 26],.87,.287 if variant==1 else .366)
        shrub(.638 if variant==1 else -.985,rows[21 if variant==1 else 14],-.884,-.143)
    if broken:
        for j in range(9):
            for i in range(2 if j%3==0 else 1):
                x=-1.062+j*.36+rng.uniform(-.07,.07)
                box(tint(sand,rng.uniform(.49,.81)),x,walk-.26516129*(j+1),.65-i*.254,
                    rng.uniform(.103,.192),rng.uniform(.073,.214),.211,'u')
    key=['WallRun','WallRunB','WallRunC','WallEnd'][variant]
    parts[key]=mesh.data()

def tower():
    mesh.make_part()
    # Build along each chord so neighbouring beds meet even at different heights.
    count=22
    radius=3.464
    base=-1.732
    a=pi/count
    w=2*radius*sin(a/2)
    for i in range(count):
        start=len(mesh.verts)
        for j in range(42):
            y=-2+j*11.3/42
            t=-2+(j+1)*11.3/42
            k=.86+.109*sin(i*.73+j*.24)+rng.gauss(0,.079)-max(0,.264-.06*max(0,j-7))
            if j in (33,34,35) and i in (3,10,18):
                for s in (-1,1):
                    l,r=(-w/2,-.084) if s<0 else (.084,w/2)
                    block(tint(sand,k),l,r,y,t,.022)
                if j==33:
                    slit(0,y,y+3*11.3/42,0,-.34)
                    panel(dark,0,y,-.34,.168,3*11.3/42)
            else:
                block(tint(sand,k),-w/2,w/2,y,t,.021,.016,'l' if j%2==i%2 and i else 'r' if i<count-1 and j%2!=i%2 else '')
        if i%2==0:
            for j in range(3):
                box(sand,0,8.184+.114*j,.058+.062*j,.187+j*.038,.114,.092+.062*j,'b')
        box(sand,0,8.524,.149,w,.148,.16,'blr')
        # A shallow recess at the base of the upper lip.
        for j in range(start,len(mesh.verts)):
            x,y,z=mesh.verts[j]
            mesh.verts[j]=(x,y,radius*cos(a/2)+z)
        turn(start,(i+.5)*a-pi/2,z=base)
        def rim(j): return (-radius*cos(a*j),9.3,base+radius*sin(a*j))
        face(shade,[(0,9.3,base),rim(i),rim(i+1)])
    for i in range(11):
        start=len(mesh.verts)
        tooth(0,9.3,radius,.682)
        turn(start,(i+.5)*pi/11-pi/2,z=base)
    start=len(mesh.verts)
    for j in range(42):
        course(-radius,radius,-2+j*11.3/42,-2+(j+1)*11.3/42,j,6)
    for i in range(-3,4): tooth(.974*i,9.3,.015)
    turn(start,pi,z=base)
    p,n,uv,c,idx=mesh.data()
    p[:,0]-=(p[:,0].max()+p[:,0].min())*.5
    p[:,0]*=7/np.ptp(p[:,0])
    p[:,2]-=(p[:,2].max()+p[:,2].min())*.5
    parts['WallTower']=p,n,uv,c,idx

if __name__=='__main__':
    for i in range(4): run(i)
    tower()
    for k,(p,n,uv,c,idx) in parts.items():
        print(k,len(p),len(idx),p.min(0),p.max(0))
        assert len(p)<65536
    save('Wall',parts,mesh.load('OldCity')[2])
    Path('Wall.json').write_text(json.dumps([dict(name=k,length=7 if k=='WallTower' else 4,
        height=10 if k=='WallTower' else 8) for k in parts],indent=2)+'\n')
