"""Freestanding rooftop fittings, in metres. Y is up and Z points out."""
from pathlib import Path
import json,sys
from math import pi,cos,sin
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'shops'))
from kit import (Atlas,mesh,box,panel,turn,face,path,line,wood,stone,metal,finish,
                 tin,iron,ink,milk,oak,np)
rust=finish('tin','99543b')
cast=metal('635952')
block=finish('wall','d1b995')
zinc=finish('tin','979a99')

def tank(x,blue):
    k=metal('2977a1') if blue else rust
    for s in (-1,1):
        for t in (-1,1):
            box(cast,x+s*.451,0,t*.45+.082,.164,.042,.164,'u')
            box(iron,x+s*.451,.042,t*.45+.03,.061,.83,.06)
        line(cast,(x-.45,.085,s*.45),(x+.45,.821,s*.45),.022)
        line(cast,(x+s*.451,.085,-.45),(x+s*.451,.821,.45),.02)
        box(cast,x+s*.449,.799,.613,.086,.085,1.226)
    box(iron,x,.884,.613,1.225,.057,1.226)
    profile=[(0,.526),(.047,.589),(.19,.589),(.22,.612),(.26,.612),(.285,.589),
             (.81,.589),(.836,.612),(.88,.612),(.903,.589),(1.075,.589),(1.138,.541),(1.205,.226)]
    turn(k,x,.941,0,profile,24)
    turn(ink,x,2.146,0,[(0,.225),(.054,.225),(.081,.161)],20)
    path(tin,[(x,.13,.724),(x,1.061,.724),(x,1.061,.565)],.034,8)
    line(rust,(x-.063,.53,.724),(x+.063,.53,.724),.021,8)
    for y in (1.29,1.665):
        box(cast,x,y,.61,.076,.058,.032)
        line(cast,(x,y+.027,.593),(x,y+.027,.724),.012)

def hut():
    box(block,0,0,1.154,2.82,2.22,2.308,'u')
    box(stone('8d8171'),0,0,1.187,2.876,.197,2.374,'u')
    box(cast,0,2.22,1.2,2.932,.044,2.40)
    box(stone('b3aba1'),0,2.264,1.25,3,.103,2.5)
    box(zinc,0,2.367,1.25,3,.033,2.5)
    box(iron,-.46,.02,1.209,1.08,2.115,.057,'b')
    door=finish('tin','58736a')
    box(door,-.46,.042,1.222,.977,2.034,.02,'b')
    for j in range(9): box(cast,-.46,.22+.034*j,1.235,.64,.017,.013,'b')
    for y in (.213,1.137,1.86): box(rust,-.954,y,1.235,.036,.107,.024)
    box(tin,-.11,.864,1.24,.089,.172,.021)
    box(iron,-.16,.987,1.25,.16,.029,.014)
    box(ink,.795,1.46,1.17,.691,.456,.019,'b')
    for j in range(8): box(tin,.795,1.471+.057*j,1.207,.708,.024,.039,'b')

def dish(x,z,yaw,big=False):
    r=.644 if big else .41
    n=32 if big else 20
    cy=r+.409
    def loc(u,v,d):return (x+u*cos(yaw)+d*sin(yaw),v,z+d*cos(yaw)-u*sin(yaw))
    box(cast,x,0,z+.205,.438,.067,.41,'u')
    line(tin,(x,.067,z),(x,cy,z),.047,10)
    for s in (-1,1):
        line(cast,(x+s*.175,.06,z),(x,.37,z),.02)
    def p(i,j,back=0):
        a=i*2*pi/n
        v=r*j*sin(a)
        return loc(r*j*cos(a),cy+.94*v,.126-.343*v+r*.248*j*j-back)
    for i in range(n):
        for back in (0,.027):
            pts=[p(0,0,back),p(i,.25,back),p(i+1,.25,back)]
            face(tin if back else milk,pts[::-1] if back else pts)
            for j in range(1,4):
                q=[p(i,j/4,back),p(i,(j+1)/4,back),p(i+1,(j+1)/4,back),p(i+1,j/4,back)]
                face(tin if back else milk,q[::-1] if back else q)
        face(zinc,[p(i,1),p(i,1,.027),p(i+1,1,.027),p(i+1,1)])
    line(iron,loc(0,cy,0),loc(0,cy,.166),.077,9)
    head=loc(0,cy-.115,r*1.067+.14)
    line(iron,p(3*n/4,.92),head,.019,7)
    line(tin,head,loc(0,cy-.06,r*.94),.051,9)
    path(ink,[head,loc(.06,cy-r,r*.79),loc(.06,.22,0),loc(.16,.071,.19)],.009,4)

def antenna():
    box(cast,0,0,.205,.41,.13,.41,'u')
    line(tin,(0,.13,0),(0,3.68,0),.032,12)
    for i in range(4):
        a=i*pi/2
        x,z=.945*cos(a),.945*sin(a)
        box(cast,x,0,z+.073,.146,.078,.146,'u')
        line(iron,(x,.075,z),(0,2.721,0),.008)
    for y,sign in ((3.61,1),(2.834,-1)):
        line(tin,(-1.067,y,0),(1.021,y,0),.023,8)
        for i in range(11):
            x=sign*(i*.196-1)
            d=.558-i*.026
            line(zinc,(x,y+.032,-d),(x,y+.032,d),.012,6)
        box(ink,0,y-.06,.071,.142,.097,.142)
    path(ink,[(0,3.61,.054),(.172,3.17,.11),(.051,2.81,.069),(.051,.339,.069),(.26,.016,.17)],.012)

def cooler():
    for x in (-.716,.716): box(cast,x,0,.479,.146,.18,.958,'u')
    box(milk,0,.18,.429,2.021,1.126,.858)
    box(tin,0,1.306,.461,2.083,.067,.922)
    for j in range(16):
        box(iron,0,.337+j*.051,-.421,1.892,.024,.034,'f')
        for s in (-1,1): box(zinc,s*1.018,.337+j*.051,.331,.023,.024,.68)
    for x in (-.473,.473):
        def q(i,r,z): return (x+r*cos(i*pi/10),.759+r*sin(i*pi/10),z)
        for i in range(20):
            face(ink,[q(0,0,.432),q(i,.427,.432),q(i+1,.427,.432)])
            for radius in (.148,.224,.296,.359,.418):
                line(tin,q(i,radius,.491),q(i+1,radius,.491),.008,3)
            if i%2==0: line(milk,q(i,.081,.497),q(i,.42,.497),.009,4)
            if i%4==0: face(metal('676964'),[q(i,.063,.449),q(i+.18,.368,.449),q(i+1.76,.397,.449),q(i+1,.111,.449)])
            face(tin,[q(0,0,.505),q(i,.098,.505),q(i+1,.098,.505)])

def vents():
    for i,h in enumerate((.71,1.27,1.05,.81,1.42)):
        x=(i-2)*.484
        k=zinc if i%2 else cast
        turn(k,x,0,0,[(0,.202),(.069,.202),(.139,.129),(h-.17,.129),(h-.155,.143),(h-.121,.143),(h-.115,.129),(h,.129)],16)
        turn(ink,x,h,0,[(0,.118),(.102,.118)],16)
        turn(k,x,h+.067,0,[(0,.204),(.041,.204),(.143,.019)],16)

def chimney():
    box(finish('brick','bd6945'),0,0,.37,.998,1.734,.74,'u')
    box(zinc,0,0,.391,1.046,.18,.782,'u')
    for j in range(3):
        box(stone('a68a6e'),0,1.616+j*.059,.391+j*.022,1.042+j*.054,.058,.782+j*.044)
    for x in (-.249,.249):
        turn(rust,x,1.792,0,[(0,.194),(.05,.194),(.072,.164),(.32,.164),(.34,.187),(.414,.187)],16)
        turn(ink,x,2.206,0,[(0,.145),(.004,.145)],16)
    for x in (-.443,.443):
        for z in (-.315,.315): box(cast,x,1.795,z+.032,.063,.541,.064)
    box(zinc,0,2.336,.461,1.221,.069,.922)

def solar():
    for x in (-.803,.803):
        box(iron,x,0,.888,.089,.073,1.776,'u')
        box(tin,x,.073,-.684,.071,1.47,.071)
        line(iron,(x,.113,.764),(x,1.467,-.73),.043,6)
    box(zinc,0,.098,.869,1.836,.16,.153)
    for j in range(17):
        x=(j-8)*.094
        line(metal('1d4364'),(x,.211,.801),(x,1.477,-.585),.041,10)
        line(tin,(x,.205,.815),(x,.251,.761),.046,10)
    # Revolve around X by swapping local Y and X and reversing Z.
    start=len(mesh.verts)
    turn(milk,0,0,0,[(0,.192),(.051,.256),(1.871,.256),(1.922,.192)],24)
    for j in range(start,len(mesh.verts)):
        x,y,z=mesh.verts[j]
        mesh.verts[j]=(y-.961,1.597+x,-.611-z)
    for x in (-.866,.866): line(cast,(x-.032,1.597,-.611),(x+.032,1.597,-.611),.261,24)
    path(rust,[(.939,1.579,-.609),(1.071,1.579,-.609),(1.071,.184,-.609),(.816,.184,-.609)],.025,7)

def pigeons():
    planks=[wood(c) for c in ('806244','a5825e','725841','927158','618783','78543a')]
    for x in (-.91,.91):
        for z in (-.389,.389):
            box(oak,x,0,z+.058,.099,1.64,.116,'u')
        line(wood('705c47'),(x,.085,-.39),(x,.536,.39),.048,4)
        for j in range(7):
            box(planks[j%6],x*1.09,.56,.459-j*.132,.065,1.174,.13)
    box(iron,0,.57,.435,1.96,1.116,.87)
    for j in range(15):
        x=(j-7)*.13
        for s in (-1,1):
            box(planks[(j*j+3*j+5*s)%6],x,.559,.482 if s>0 else -.443,.128,1.145,.037)
    for j in range(3):
        y=.688+j*.336
        box(oak,0,y-.042,.653,2.03,.038,.244)
        for i in range(5):
            x=(i-2)*.39
            for a in range(14):
                def p(t): return (x+.091*cos(t*pi/7),y+.113+.091*sin(t*pi/7),.485)
                face(ink,[(x,y+.113,.485),p(a),p(a+1)])
            line(cast,(x,y,.482),(x,y,.739),.017,6)
    box(zinc,0,1.704,.65,2.23,.076,1.255)
    for j in range(24):
        box(rust if j in (6,17) else zinc,(j-11.5)*.092,1.78,.65,.027,.021,1.255,'u')

def washing():
    for x in (-1.87,1.87):
        box(cast,x,0,.198,.299,.136,.396,'u')
        line(iron,(x,.136,0),(x,2.123,0),.036,10)
        line(rust,(x,2.093,-.496),(x,2.093,.496),.026,7)
        for s in (-1,1): line(tin,(x,1.75,0),(x,2.093,s*.341),.014)
    for j,z in enumerate((-.424,.424)):
        def sag(x): return 2.087-.217*(1-(x/1.87)**2)
        path(ink,[(i*.187,sag(i*.187),z) for i in range(-10,11)],.007,4)
        colours=['dedabc','536a85','a85645','efede1','699088'] if j else ['485563','baa97d','f5f1e9','6b7587','b99379']
        for i,c in enumerate(colours):
            x=(i-2)*.678+j*.063
            w=.58-.076*(i%2)
            h=.59+.125*((i+2*j)%4)
            def p(a,b):
                u=x+(a/10-.5)*w
                # Cropped hems and gaps between trouser legs.
                lift=.29 if i==1 and a==5 else .04*sin(a) if i==3 else 0
                return (u+b*.078,sag(u)-(h-lift)*b,z+.046*sin(a*1.53+b)+.147*b)
            for a in range(10):
                for b in range(2):
                    q=[p(a,(b+1)/2),p(a+1,(b+1)/2),p(a+1,b/2),p(a,b/2)]
                    for tri in (q[:3],[q[0],q[2],q[3]]):
                        face(stone(c),tri)
                        face(stone(c),[(u,v,d-.004) for u,v,d in tri[::-1]])
            for s in (-1,1):
                u=x+s*w*.387
                box(oak,u,sag(u)-.058,z+.062,.024,.091,.106)

def parapet():
    box(block,0,0,.104,3,.49,.208,'ulr')
    for i in range(6):
        x=(i-2.5)*.5
        box(stone('d4c5a9'),x,.49,.125,.498,.11,.25)
        for s in (-1,1):
            box(stone('b19772'),x,.469,s*.11+.006,.498,.021,.012)
            for j in range(2):
                box(stone('aa987b'),x-.123+j*.246,.452,s*.106+.003,.235,.017,.006)

def roof(color):
    """Hip lines meet the 2 m ridge. The four sheets share the same fall."""
    finish_tin=finish('tin',color)
    start=len(mesh.verts)
    for s in (-1,1):
        box(iron,0,0,s*3.965+.035,10,.135,.07,'u')
        box(cast,s*4.965,0,3.93,.07,.135,7.86,'u')
        for end in (False,True):
            a=4 if end else 5
            def p(x,h):
                v=.135+h*.362
                return (s*(5-h),v,-s*x) if end else (s*x,v,s*(4-h))
            for j in range(4*a):
                x=-a+j*.5
                h=min(4,a-abs(x))
                t=min(4,a-abs(x+.5))
                q=[p(x,0),p(x+.5,0)]
                if t: q.append(p(x+.5,t))
                if h: q.append(p(x,h))
                shade=.92+.06*cos(47*j+9*s)
                tile,rgb=finish_tin
                face((tile,tuple(qc*shade for qc in rgb)),q)
                if h: line(finish_tin,p(x,0),p(x,h),.027,5)
            line(finish_tin,p(-a,0),p(4-a,4),.048,8)
    line(finish_tin,(-1.02,1.585,0),(1.02,1.585,0),.063,10)
    # Keep the seam ends on the eaves, within the house footprint.
    for j in range(start,len(mesh.verts)):
        x,y,z=mesh.verts[j]
        mesh.verts[j]=(max(-5,min(5,x)),y,max(-4,min(4,z)))

def sign_frame():
    for i in range(5):
        x=(i-2)*1.931
        for z in (-.764,.764):
            box(cast,x,0,z+.135,.244,.143,.27,'u')
        box(iron,x,.143,.814,.095,2.758,.099)
        line(rust,(x,.147,-.764),(x,2.684,.76),.053,4)
        line(iron,(x,.15,-.764),(x,.15,.764),.045,4)
        if i<4:
            line(tin,(x,.789,.702),(x+1.931,2.765,.702),.025,4)
            line(cast,(x,2.765,.663),(x+1.931,.789,.663),.025,4)
    for y in (.749,1.799,2.819):
        box(zinc,0,y,.911,8,.082,.096)
        for j in range(17): box(rust,(j-8)*.482,y+.023,.922,.036,.034,.011,'b')

def textures():
    a=Atlas(2048)
    for k,x,y,w,h in [('wall',8,8,1000,796),('brick',1024,8,620,796),('wood',1660,8,380,796),
                       ('tin',8,820,1000,1218),('stone',1024,820,1016,604),('metal',1024,1440,1016,598)]:
        a.tile(k,x,y,w,h,k)
    return a.images()

def build():
    pics=textures()
    parts={}
    table=dict(kit='Roofs',pieces=[])
    def add(name,weights,fn,*args):
        mesh.make_part()
        fn(*args)
        data=mesh.data()
        size=[round(float(d),4) for d in np.ptp(data[0],axis=0)]
        print(name,size,len(data[-1]),flush=True)
        parts[name]=data
        table['pieces'].append(dict(part=name,size=size,weight=dict(zip(['yard','soviet','stalin','tower','glass'],weights))))
    add('Tank',[8,5,2,0,0],tank,0,True)
    add('TankPair',[4,3,1,0,0],lambda:(tank(-.713,True),tank(.713,False)))
    add('StairHut',[1,8,6,7,3],hut)
    add('Dish',[7,7,4,2,0],dish,0,0,.22,True)
    add('DishGroup',[4,6,2,1,0],lambda:[dish(x,0,angle) for x,angle in ((-1.04,-.4),(0,.28),(1.04,.52))])
    add('Antenna',[8,6,3,1,0],antenna)
    add('CoolerBig',[1,3,4,9,10],cooler)
    add('Vents',[2,6,4,6,7],vents)
    add('Chimney',[8,3,7,0,0],chimney)
    add('Solar',[2,1,0,1,0],solar)
    add('Pigeons',[4,2,1,0,0],pigeons)
    add('WashingRoof',[6,3,1,0,0],washing)
    add('Parapet',[5,8,7,9,8],parapet)
    add('TinRoof',[6,2,4,1,0],roof,'983f32')
    add('TinRoofGrey',[8,4,5,1,0],roof,'8f9592')
    add('TinRoofBlue',[2,1,1,0,0],roof,'456e88')
    add('SignFrame',[0,2,1,3,2],sign_frame)
    mesh.save('Roofs',parts,pics)
    Path('roofs.json').write_text(json.dumps(table,indent=2)+'\n')
if __name__=='__main__': build()
