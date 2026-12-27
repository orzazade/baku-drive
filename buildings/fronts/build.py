"""Build in this directory with Blender's bundled Python. Distances in metres."""
from pathlib import Path
import json,sys
from math import sin,cos,pi
import numpy as np
import atlas,mesh,dressed
from mesh import box,face,line,panel,path,finish

specs={
 'Glass':('Glass',3.,4.5,3.6,[6,20],.65,[159,170,171],.9,.16,3,['ŞİRİN','YASEMƏN','VƏRƏQ']),
 'Soviet9':('Panel',3.,2.8,2.8,[9,9],.68,[167,165,157],.28,.94,3,['YUXA','ÇİÇƏK','NAĞIL']),
 'Yard':('Yard',2.8,3.2,3.2,[1,2],.486,[180,158,127],.196,1.0,1.9,['KÜLÇƏ','LALƏ','KİTABÇA']),
 'Stalin':('Stalin',3.2,4.6,3.7,[4,7],1.16,[214,196,160],.292,.58,-4,['SƏHƏR','QIZILGÜL','SƏHİFƏ']),
 'Tower':('Tower',3.3,4.5,3.2,[12,20],1.02,[215,191,154],.39,.31,-4,['İSTİ ÇÖRƏK','YAZ GÜLÜ','KİTAB EVİ']),
 'Soviet5':('Soviet',3.,3.,2.9,[4,5],.9,[190,174,151],.20,.9,.55,['TƏNDİR','GÜL EVİ','KİTAB']),
}
stone=finish('stone','e3d6be')
light=finish('stone','f9ebcf')
base=finish('stone','948879')
dark=finish('metal','393c39')
metal=finish('metal','a9acaa')
brass=finish('metal','e3b66b')
wood=finish('wood','826047')
white=finish('metal','f1f0e5')
red=finish('metal','8e4135')
blue=finish('metal','53839a')
green=finish('metal','56746a')
black=finish('metal','24292a')
rust=finish('metal','68483c')
cloth=finish('stone','b6cbc7')

def wall(height,w=0,b=0,t=0,i=0,depth=.25):
    # Four strips share one UV field. The reveals meet the back painting exactly.
    tile='ground' if height==G and building_ground else ('a' if i%2==0 else 'b')
    def field(x0,x1,y0,y1):
        if x0>=x1 or y0>=y1: return
        p=[(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)]
        face(tile,p,[(x/W+.5,y/height) for x,y,_ in p])
    a=w/2
    if K=='Stalin' and building_ground:
        dressed.rustication(W,G,w+.036)
    if not w:
        if height==C:
            field(-A,A,0,height)
            return
        # Relief on the blank field, flush at all four mating edges.
        def grid(i,j):
            a,b=i/12,j/14
            z=.009*sin(pi*a)*sin(pi*b)*(.6+.4*cos(i*1.4+j))
            return ((a*W-A,b*height,z),(a,b))
        for i in range(12):
            for j in range(14):
                pts,tex=zip(grid(i,j),grid(i+1,j),grid(i+1,j+1),grid(i,j+1))
                face(tile,pts,tex)
        return
    field(-A,-a,0,height)
    field(a,A,0,height)
    field(-a,a,0,b)
    field(-a,a,t,height)
    for s in (-1,1):
        p=[(s*a,b,0),(s*a,b,-depth),(s*a,t,-depth),(s*a,t,0)]
        face(base,p if s<0 else p[::-1])
    face(base,[(-a,b,0),(a,b,0),(a,b,-depth),(-a,b,-depth)])
    face(base,[(-a,t,-depth),(a,t,-depth),(a,t,0),(-a,t,0)])

def border(k,x,b,z,w,h,s,d):
    for sign in (-1,1):
        box(k,x+sign*(w-s)/2,b,z,s,h,d,'b')
    for y in (b,b+h-s):
        box(k,x,y,z,w-2*s,s,d,'blr')

def glazing(w,b,t,i,z=-.25,frame=None,count=None):
    k=frame or [white,wood,white,green,metal][i%5]
    n=count or [2,3,3,2,4][i%5]
    panel('pane'+str(i%4),0,b,z,w,t-b)
    border(k,0,b,z+.076,w,t-b,.063,.076)
    border(dark,0,b+.063,z+.021,w-.126,t-b-.126,.014,.021)
    for j in range(1,n):
        x=w*(j/n-.5) if n!=2 else w*(.09 if i%2 else -.1)
        box(k,x,b+.063,z+.085,.063,t-b-.126,.085,'b')
        box(k,x-.028,b+.07,z+.098,.018,t-b-.14,.013,'b')
    for side in (-1,1):
        x=side*(w/2-.05)
        for y in (b+.22,t-.24):
            line(metal,(x,y,z+.077),(x,y+.109,z+.077),.014,8)
        box(k,x,b+.061,z+.093,.016,t-b-.122,.017,'b')
        box(dark,x-side*.021,b+.064,z+.082,.009,t-b-.128,.014,'b')
    if i!=2:
        y=t-(.38 if i%2 else .47)
        box(k,0,y,z+.086,w-.126,.055,.086,'b')
        box(k,0,y+.008,z+.096,w-.126,.018,.01,'b')
    if i in (1,3):
        for j in range(9 if i==1 else 15):
            box(base if i==1 else light,0,t-.092-j*.04,z+.012,w-.16,.027,.009,'')
    for x in (-w*.31,w*.31):
        box(brass,x,b+.015,z+.09,.089,.028,.014,'b')

def sill(w,b):
    box(base,0,b-.105,.15,w+.18,.078,.15,'b')
    box(stone,0,b-.027,.186,w+.23,.027,.186,'b')
    box(metal,0,b,.161,w,.018,.34,'')
    for x in (-w*.41,w*.41):
        box(base,x,b-.165,.091,.108,.06,.091,'bt')

def bars(w,b,t,i):
    for j in range(13):
        x=(j-6)*(w-.08)/12
        line(dark,(x,b,.036),(x,t,.036),.013,6)
    for y in (b+.13,t-.13,(b+t)/2):
        box(dark,0,y,.061,w+.085,.029,.034)
    for j in range(-2,3):
        x=j*w*.184
        y=(t+b)/2
        if i:
            path(rust,[(x+.116*cos(j*pi/6),y+.19*sin(j*pi/6),.079) for j in range(13)],.012,4)
        else:
            path(dark,[(x,y-.27,.076),(x+.136,y,.076),(x,y+.27,.076),(x-.136,y,.076),(x,y-.27,.076)],.014,4)

def window(i,low=False,door=False):
    height=G if low else H
    w=[1.57,1.74,1.92,1.48,1.85][i]
    if K=='Soviet9': w=[1.481,1.618,1.557,1.532,1.61][i]
    if K=='Yard': w=[1.19,1.37,1.449,1.21,1.337][i]
    b=.16 if door else (.82 if low else .765)
    t=height-(.48 if not low else .53)
    wall(height,w,b,t,i)
    glazing(w,b,t,i)
    if not door: sill(w,b)
    if low:
        bars(w,b,t,i)
        box(base,0,0,.038,W,.29,.038,'bulr')
    elif not door:
        for x in (-w*.5,w*.5):
            box(stone,x,b,.024,.055,t-b,.024,'b')
        box(stone,0,t,.035,w+.055,.075,.035,'b')
        if i==4:
            bars(w,b,t,0)

def shop(i):
    w=W-.49
    b=.095
    t=min(G-.55,3.37)
    wall(G,w,b,t,depth=.4)
    panel('stock'+str(i),0,b,-.4,w,t-b)
    border(black,0,b,0,w,t-b,.074,.4)
    k=[rust,green,black][i]
    x=(1 if i==1 else -1)*(w/2-.505)
    border(k,x,b+.075,.043,.866,t-b-.15,.061,.061)
    box(k,x,b+.08,.06,.845,.262,.067)
    box(brass,x,b+.3,.072,.79,.015,.013,'b')
    for y in (b+.81,b+1.26):
        box(brass,x+.295,y,.126,.025,.022,.089)
    line(brass,(x+.295,b+.78,.126),(x+.295,b+1.31,.126),.018,10)
    for x0 in (-w/2+.04,w/2-.04,x-.432,x+.432):
        box(dark,x0,b,.028,.044,t-b,.054)
    box(k,0,t-.32,.03,w,.068,.126)
    box(black,0,b,.018,w,.072,.237)
    box(base,0,0,.216,w+.153,b,.216,'bu')
    box(k,0,t-.018,.153,w+.13,.492,.153,'b')
    panel('sign'+str(i),0,t,.155,w+.08,.451)
    for y in (t-.025,t+.468):
        box(brass,0,y,.175,w+.16,.021,.053)
    for x0 in (-w*.38,w*.38):
        box(dark,x0,t+.485,.286,.029,.033,.286,'b')
        box(metal,x0,t+.439,.297,.169,.053,.083)
    if G>3.85:
        border(stone,0,t+.55,.06,w+.09,G-t-.63,.045,.06)

def entrance():
    w=1.56
    t=min(G-.38,2.89)
    wall(G,w,.24,t)
    panel(black,0,.24,-.25,w,t-.24)
    border(dark,0,.24,-.092,w,t-.24,.083,.158)
    for s in (-1,1):
        x=s*.347
        box(green,x,.33,-.114,.68,t-.77,.136,'b')
        for y,h in ((.418,.47),(1.,t-1.56)):
            border(dark,x,y,-.078,.559,h,.036,.036)
            box(green,x,y+.057,-.088,.46,h-.114,.026,'b')
        box(black,x*.34,1.01,-.057,.09,.26,.057,'b')
        line(brass,(x*.34,1.045,-.02),(x*.34,1.235,-.02),.019,8)
        for y in (1.05,1.22):
            box(brass,x*.34,y,-.02,.033,.028,.04)
    panel('pane3',0,t-.43,-.122,w-.17,.34)
    for j in range(-4,5):
        box(dark,j*.14,t-.44,-.06,.019,.36,.063)
    box(dark,0,t-.48,-.055,w,.05,.12)
    for j in range(2):
        box(base,0,j*.12,.62-.273*j,w+.44-j*.18,.12,.62-.273*j,'bu')
    box(black,w/2+.144,1.28,.06,.147,.29,.06,'b')
    for j in range(4):
        for x in (.9,.94,.98):
            box(metal,x-.015,1.31+.04*j,.07,.019,.018,.01,'b')
    canopy(t+.045,2.18,.88)

def canopy(y,w,d):
    box(metal,0,y,d,w,.075,d,'b')
    box(dark,0,y-.052,d+.026,w+.04,.114,.054)
    for j in range(11):
        box(dark,(j-5)*w/12,y-.025,d-.04,.024,.025,d-.04,'bt')
    for j in range(20):
        box(metal,(j-9.5)*w/20,y+.075,d,.025,.019,d,'bu')
    for s in (-1,1):
        x=s*(w/2-.092)
        line(dark,(x,y-.419,.018),(x,y,d-.131),.026,6)
        box(dark,x,y-.46,.045,.063,.46,.045,'b')

def washing(y,z):
    def sag(x): return y-.116*(1-x*x)
    path(dark,[(j/10,sag(j/10),z) for j in range(-10,11)],.008,4)
    for i,(x,w,h,k) in enumerate([(-.73,.401,.58,white),(-.27,.303,.47,blue),(.161,.44,.725,cloth),(.65,.34,.519,red)]):
        for j in range(12):
            def point(a,t):
                u=x+w*(a/12-.5)
                return (u+.032*t,sag(u)-t*h,z+.026*sin(a*1.69)+.052*t)
            p=[point(j,1),point(j+1,1),point(j+1,0),point(j,0)]
            face(k,p)
            face(k,p[::-1])
        for s in (-1,1):
            u=x+s*w*.4
            box(wood,u,sag(u)-.044,z+.033,.018,.071,.03)

def balcony(i):
    # Five independent infills and an open iron balcony with clothes.
    w=2.36
    d=1.047
    k=[white,wood,blue,green,stone,dark][i]
    if i in (2,5):
        window(i%5,door=True)
    else:
        # The enclosed room replaces the original opening. Close the spandrels only.
        wall(H,w,.145,H-.135,i)
        panel('pane3',0,.145,-.25,w,H-.28)
    box(base,0,0,d+.046,w+.132,.116,d+.046,'b')
    box(stone,0,.116,d+.07,w+.193,.04,d+.07,'bu')
    for s in (-1,1):
        x=s*(w/2-.035)
        box(k,x,.156,d,.07,.962,d,'b')
        box(dark,x,1.078,d+.008,.089,.052,d+.008,'b')
    if i!=5:
        box(k,0,.156,d,w-.14,.922,.071)
        if i==4:
            for row in range(7):
                for j in range(8+row%2):
                    a=max(-1.1,-1.1+(j-row%2*.5)*.275)
                    b=min(1.1,-1.1+(j+1-row%2*.5)*.275)
                    box([rust,red,wood][(j*7+row)%3],(a+b)/2,.16+row*.13,d+.024,b-a-.012,.118,.024,'b')
        else:
            for j in range(24):
                box(k,(j-11.5)*.092,.169,d+.029,.021,.895,.029,'b')
            for y in (.19,1.038):
                box(k,0,y,d+.042,w,.035,.043)
        box(dark,0,1.078,d+.045,w+.038,.052,.134)
    else:
        for j in range(18):
            x=(j-8.5)*.125
            line(rust,(x,.156,d),(x,1.098,d),.015)
        for y in (.207,.836,1.075):
            box(dark,0,y,d+.027,w,.043,.054)
        for s in (-1,1):
            line(dark,(s,1.085,d),(s,2.145,d+.111),.018)
        washing(2.14,d+.115)
    if i==2:
        for s in (-1,1):
            line(blue,(s*1.13,1.1,d),(s*1.13,H-.129,d),.028)
    elif i!=5:
        frame=[white,wood,blue,white,wood][i]
        glazing(w,1.13,H-.118,(i+1)%4,d-.087,frame,[3,5,4,4,2][i])
        for s in (-1,1):
            x=s*w/2
            y,t=1.13,H-.118
            q=[(x,y,0),(x,y,d),(x,t,d),(x,t,0)]
            face('pane'+str(i%4),q if s<0 else q[::-1])
            for z in (.07,d*.55,d):
                box(frame,x,y,z,.067,t-y,.067)
            for a in (y,t-.39,t-.058):
                box(frame,x,a,d,.071,.058,d,'b')
    if i!=5:
        box(base,0,H-.118,d+.07,w+.153,.087,d+.07,'b')
        box(metal,0,H-.031,d+.084,w+.18,.031,d+.084,'bu')

def top():
    wall(C)
    for y,h,d,k in ((.01,.078,.116,base),(C-.213,.127,.23,stone),(C-.086,.086,.287,metal)):
        box(k,0,y,d,W,h,d,'blr')
    for j in range(10):
        x=(j-4.5)*W/10
        box(dark,x,C-.481,.012,.177,.156,.012,'b')
        for a in range(4):
            box(base,x,C-.469+a*.037,.033,.186,.014,.022)

def corner():
    for j in range(15):
        box(stone,0,H*j/15,.063,.345 if j%2 else .468,H/15-.007,.063,'b')
    line(base,(0,0,.131),(0,H,.131),.066,12)
    for y in (.207,H-.285):
        for s in (-1,1):
            line(metal,(s*.074,y+.026,.109),(s*.074,y+.026,.155),.014,9)
        line(dark,(0,y,.131),(0,y+.052,.131),.075,10)
        box(dark,0,y,.115,.169,.052,.06,'b')

def formal(i,low=False,door=False):
    height=G if low else H
    arched=(i>=3 or K=='Stalin' and i!=2) and not low
    w=1.68 if not door else 1.836
    if K=='Stalin': w=1.41
    b=.19 if door else .81
    t=height-(.438 if arched else .517)
    wall(height,w,b,t,i)
    glazing(w,b,t,i,-.25,[dark,wood,white,dark,wood][i],3 if i%2 else 2)
    if not door: sill(w,b)
    for sign in (-1,1):
        x=sign*(w/2+.083)
        box(dressed.ash,x,b,.08,.166,t-b-(w/2 if arched else 0),.08,'b')
        box(dressed.rim,x+sign*.071,b,.124,.036,t-b-(w/2 if arched else 0),.124,'b')
    if arched:
        dressed.arch(w,t)
        if K=='Stalin' and not door:
            dressed.surround(w,b,t)
    else:
        for y,d,h,k in [(t,.125,.091,dressed.ash),(t+.091,.173,.072,dressed.rim)]:
            box(k,0,y,d,w+.412,h,d,'b')
    if low: bars(w,b,t,i)
    if door:
        if K=='Stalin': dressed.gallery(i)
        else: dressed.bow(i,i!=3)

def gate():
    yellow=finish('metal','d6ad39')
    w=2.21
    wall(G,w,.049,2.434)
    panel(dark,0,.049,-.25,w,2.385)
    border(dark,0,.05,-.037,w,2.384,.096,.213)
    for s in (-1,1):
        x=s*.506
        box(blue,x,.148,-.08,.998,2.18,.17,'b')
        for j in range(9):
            box(blue,x+(j-4)*.109,.176,-.048,.021,2.104,.032,'b')
        for y in (.211,1.061,2.178):
            box(dark,x,y,-.014,.995,.064,.071)
            box(rust,s*.943,y-.04,.018,.055,.142,.06)
        line(black,(s*.068,.91,-.005),(s*.068,1.15,-.005),.02,7)
        path(yellow,[(s*A,2.305,.191),(s*1.196,2.305,.191),(s*1.196,2.946,.191),(0,2.946,.191)],.034,10)
        box(black,s*1.196,2.492,.217,.063,.047,.217,'b')
        box(black,s*.719,2.911,.223,.055,.067,.223,'b')
    box(yellow,1.24,1.643,.172,.292,.351,.172,'b')
    box(dark,1.24,1.823,.18,.204,.08,.008,'b')
    line(yellow,(1.241,1.974,.117),(1.241,2.305,.19),.021,8)
    canopy(2.577,2.292,.534)

def tin_roof():
    wall(C)
    box(base,0,.055,.147,W,.119,.147,'blr')
    box(dark,0,C-.12,.477,W,.062,.477,'blr')
    for i in range(37):
        box(metal,(i-18)*W/37,C-.058,.484,.037,.058,.484,'bu')
    for i in range(8):
        box(wood,(i-3.5)*W/8,C-.23,.416,.064,.107,.416,'b')

def yard_bay(i):
    w=2.438
    wall(H,w,.417,H-.209,i)
    panel('pane3',0,.417,-.25,w,H-.626)
    k=[wood,blue,green,white][i]
    d=1.1
    for x in (-1.04,0,1.04):
        line(dark,(x,.047,.047),(x,.439,1.039),.036,6)
        box(rust,x,0,.058,.079,.416,.058,'b')
    box(wood,0,.395,1.167,2.56,.13,1.167,'b')
    for s in (-1,1):
        x=s*w/2
        box(k,x,.525,d,.082,.676,d,'b')
        v=[(x,1.201,0),(x,1.201,d),(x,H-.153,d),(x,H-.153,0)]
        face('pane'+str((i+1)%4),v if s<0 else v[::-1])
        for z in (.062,.379,.728,d):
            box(k,x,1.201,z,.087,H-1.354,.061)
        for y in (1.201,H-.556,H-.214):
            box(k,x,y,d,.095,.061,d,'b')
    box(k,0,.525,d,w-.083,.676,.128)
    for j in range(24):
        box(k,(j-11.5)*.097,.54,d+.021,.082,.649,.021,'b')
    glazing(w+.05,1.201,H-.153,i,d-.071,k,[6,4,5,3][i])
    for y in (.561,1.136,H-.218):
        box(k,0,y,1.171,w+.16,.081,.132)
    box(dark,0,H-.153,1.235,2.71,.086,1.235,'b')
    for j in range(28):
        box(metal,(j-13.5)*.096,H-.067,1.253,.045,.067,1.253,'bu')

def concrete(i):
    # One bay per half of a long loggia, rounded around both outside corners.
    grey=finish('stone','b2b2af')
    ash=finish('stone','c0bfba')
    paint=[white,metal,green,metal,white][i]
    if i in (2,3):
        window(i,door=True)
    else:
        wall(H,2.62,.153,H-.112,i)
        panel('pane3',0,.153,-.25,2.62,H-.265)
    def curve(s,a,y,r):
        return (s*(1.081+r*sin(a)),y,.786+r*cos(a))
    def parapet(y,h,r,k,slab=False):
        box(k,0,y,.786+r,2.162,h,.786+r if slab else .095,'blr' if slab else 'lr')
        for s in (-1,1):
            box(k,s*(1.081+r/2 if slab else 1.081+r-.0475),y,.786,r if slab else .095,h,.786,'bf')
            for j in range(8):
                a,b=j*pi/16,(j+1)*pi/16
                q=[curve(s,a,y,r),curve(s,b,y,r),curve(s,b,y+h,r),curve(s,a,y+h,r)]
                v=[curve(s,a,y,r-.095),curve(s,b,y,r-.095),curve(s,b,y+h,r-.095),curve(s,a,y+h,r-.095)]
                face(k,q if s>0 else q[::-1])
                if slab:
                    u=[q[0],q[1],curve(s,0,y,0)]
                    t=[q[3],q[2],curve(s,0,y+h,0)]
                else:
                    face(k,v[::-1] if s>0 else v)
                    u=[q[0],q[1],v[1],v[0]]
                    t=[q[3],q[2],v[2],v[3]]
                face(k,u[::-1] if s>0 else u)
                face(k,t if s>0 else t[::-1])
    parapet(0,.154,.337,grey,True)
    parapet(.154,.904,.307,ash if i!=1 else grey)
    parapet(1.058,.082,.321,metal)
    if i in (2,3):
        for s in (-1,1):
            line(paint,(s*1.32,1.14,.79),(s*1.32,H,.79),.024,8)
        if i==2:
            for s in (-1,1):
                line(dark,(s,1.132,1.038),(s,2.027,1.174),.018)
            washing(2.023,1.166)
        else:
            for j in range(14):
                box(metal,(j-6.5)*.152,.29,1.104,.072,.613,.011,'b')
    else:
        z=1.071
        glazing(2.173,1.14,H-.113,i,z-.075,paint,[6,5,4,4,7][i])
        for s in (-1,1):
            pts=[(s*1.363,.046),(s*1.363,.786)]+[(curve(s,j*pi/6,0,.282)[0],curve(s,j*pi/6,0,.282)[2]) for j in (2,1,0)]
            for x,d in pts:
                box(paint,x,1.14,d+.034,.056,H-1.253,.068)
            for (x,d),(u,e) in zip(pts,pts[1:]):
                p=[(x,1.14,d),(u,1.14,e),(u,H-.113,e),(x,H-.113,d)]
                face('pane'+str(i%4),p if s<0 else p[::-1])
                for y in (1.176,H-.509,H-.152):
                    line(paint,(x,y,d),(u,y,e),.031,5)
        parapet(H-.113,.113,.317,grey,True)

def curtain_wall(i,low=False,ledge=False):
    h=G if low else H
    w=W-.142
    b=.218 if low else .125
    t=h-.185
    wall(h,w,b,t,i)
    satin=finish('metal','b0b9b9')
    def frame(x,y,z,w,h):
        box(dark,x,y,z,w,h,.249,'b')
        box(satin,x,y,z+.019,w*.67,h,.019,'b')
    # Each tier reflects a separate part of the street.
    mid=(t+b)/2
    for j in range(2):
        for s in (-1,1):
            x=s*w/4
            k='pane'+str((i+(s>0))%2+j*2)
            if i==3 or i==4 and s>0: k='pane3'
            panel(k,x,b+j*(mid-b),-.25,w/2,mid-b)
            border(black,x,b+j*(mid-b),-.207,w/2,mid-b,.033,.043)
            for y in (b+.174+j*(mid-b),mid-.226+j*(mid-b)):
                box(metal,x+s*.597,y,-.187,.031,.057,.02,'b')
    for x in (-w/2,0,w/2): frame(x,b,-.001,.052,t-b)
    for y in (b,mid,t-.049):
        box(dark,0,y,.001,w,.049,.25,'b')
        box(satin,0,y+.009,.023,w,.027,.022,'b')
    for s in (-1,1):
        box(satin,s*(A-.036),0,.029,.072,h,.029,'b')
    for y,a in ((0,b),(t,h-t)):
        box(metal,0,y,.045,W,a,.045,'blr')
        box(white,0,y+.028,.078,W,.052,.033,'blr')
    if i in (1,3):
        box(white,0,mid-.055,.106,W,.129,.107,'blr')
    if i in (2,4):
        x=.724 if i==2 else -.724
        for j in range(11):
            box(metal,x,t-.119-.056*j,-.14,1.321,.035,.064)
    if low: bars(w,b,t,i)
    if ledge:
        d=[.658,.869,1.047][i]
        box(satin,0,.119,d,2.776,.112,d,'b')
        box(black,0,.231,d+.014,2.808,.053,.064)
        for s in (-1,1):
            box(satin,s*1.346,1.224,d,.037,.051,d,'b')
            for j in range(4):
                box(dark,s*1.346,.25,d*(1-j*.236),.032,1.,.033)
        for j in range(12):
            box(dark,(j-5.5)*.244,.247,d,.029,1.,.028)
        for j in range(3+i*2):
            box(satin,0,.327+j*.841/(2+i*2),d+.023,2.718,.029,.031)
        box(white,0,1.214,d+.053,2.769,.069,.104)

def office_door():
    w=2.604
    wall(G,w,.135,3.936)
    for s in (-1,1):
        x=s*w/4
        panel('pane1',x,.135,-.25,w/2,2.365)
        panel('pane3',x,2.50,-.25,w/2,1.436)
        border(metal,x,.135,-.051,w/2,2.365,.086,.199)
        border(dark,x,2.50,-.072,w/2,1.436,.059,.178)
        line(white,(s*.19,.851,.073),(s*.19,1.846,.073),.022,10)
        for y in (.887,1.81):
            line(metal,(s*.19,y,-.232),(s*.19,y,.073),.018,8)
        line(white,(s*1.316,0,1.091),(s*1.316,2.81,1.091),.061,14)
    box(base,0,0,.388,2.7,.135,.388,'bu')
    box(metal,0,2.81,1.216,2.973,.104,1.216,'b')
    for j in range(6):
        box(dark,(j-2.5)*.49,2.771,1.193,.039,.039,1.193,'bt')
    box(white,0,2.805,1.234,2.986,.118,.037)
    box(metal,0,3.936,.075,W,G-3.936,.075,'blr')

def office_top():
    box(metal,0,0,.082,W,C,.082,'blr')
    for j in range(4):
        box(white,(j-1.5)*W/4,.035,.112,W/4-.012,C-.104,.03,'b')
    for j in range(24):
        box(dark,(j-11.5)*W/24,.081,.132,.025,.176,.02,'b')
    box(dark,0,C-.109,.172,W,.041,.06,"blr")
    box(white,0,C-.065,.207,W,.065,.207,'blr')
    box(black,0,0,.149,W,.045,.149,'blr')

def folded_corner():
    for j in range(4):
        box(metal,0,j*H/4,.134,.286,H/4-.012,.134,'b')
    for x in (-.13,.13):
        box(white,x,0,.157,.028,H,.157,'b')
    for j in range(24):
        box(dark,0,j*H/24+.012,.141,.114,.023,.007,'b')

def build(name):
    import fittings
    global W,A,G,H,C,building_ground,K
    K=name
    prefix,W,G,H,floors,C,rgb,course,wear,plaster,signs=specs[name]
    A=W/2
    table=dict(kit=name,bay=W,ground=G,floor=H,floors=floors,top=C,out=.41,wall_rgb=rgb,
               far=dict(bays=4,floors=4),pieces=[])
    parts={}
    def add(label,role,weight,fn,*args,high=None):
        global building_ground
        building_ground=role in ('shop','door','low')
        key=prefix+label
        mesh.make_part()
        fn(*args)
        data=mesh.data()
        most={'turret':25000}.get(role,9000 if high or role=='turret' else 3000)
        assert 300<=len(data[-1])<=most,(key,len(data[-1]))
        assert data[0][:,1].min()>=-.00001 and (role in ('turret','top corner') or data[0][:,0].max()<=A+.00001),key
        parts[key]=data
        deep=round(float(data[0][:,2].max()),5)
        table['pieces'].append(dict(part=key,role=role,weight=weight,deep=deep))
        if high: table['pieces'][-1]['high']=high
        print(key,len(data[-1]),deep)
    for i,label in enumerate(('Bread','Flowers','Books')):
        add(label,'shop',1,shop,i)
    add('Entry','door',1,office_door if K=='Glass' else entrance)
    if K=='Yard': add('Gate','door',3,gate)
    formal_style=K in ('Tower','Stalin')
    upper=curtain_wall if K=='Glass' else formal if formal_style else window
    for i in range(2):
        add('Low'+'AB'[i],'low',1,upper,i,True)
    for i,weight in enumerate([5,3,4,2,1]):
        last=K=='Tower' and i>=3
        add(('Arch' if last else 'Window')+'ABCDE'[i],'window',weight,upper,i)
        if last: table['pieces'][-1]['last']=True
    if K=='Glass':
        for i,label in enumerate(('Service','Terrace','Deck')):
            add(label,'balcony',[3,2,1][i],curtain_wall,i,False,True)
    elif K=='Soviet9':
        for i,label in enumerate(('Ribbon','Zinc','Wash','Open','Vinyl')):
            add(label,'balcony',[4,3,2,3,4][i],concrete,i)
    elif K=='Yard':
        for i,label in enumerate(('Walnut','Azure','Sage','Chalk')):
            add(label,'balcony',[4,2,2,3][i],yard_bay,i)
    elif K=='Stalin':
        for i,label in enumerate(('Scroll','Baluster','Diamond')):
            add(label,'balcony',[4,2,3][i],formal,i,False,True)
    elif formal_style:
        for i,label in enumerate(('Bow','Plain','Fluted','Spindles')):
            add(label,'balcony',[6,4,2,1][i],formal,i,False,True)
    else:
        for i,label in enumerate(('Vinyl','Timber','Blue','Green','Brick','Washing')):
            add(label,'balcony',[5,3,2,2,1,3][i],balcony,i)
    add('Wall','wall',1,wall,H)
    if K=='Glass':
        add('Corner','corner',1,folded_corner)
        add('Crown','top',1,office_top)
    elif formal_style:
        add('Corner','corner',1,dressed.corner,H)
        add('Crown','top',1,dressed.heavy if K=='Stalin' else dressed.crown,W,C)
        add('Band','band',1,dressed.band,W)
    else:
        add('Corner','corner',1,corner)
        add('Crown','top',1,tin_roof if K=='Yard' else top)
    for label,weight,fn,args in [('Cooler',7,fittings.cooler,()),('Pair',2,fittings.pair,()),
                                  ('Dish',3,fittings.dish,()),('Gas',2,fittings.gas,(W,)),
                                  ('Cables',2,fittings.cables,(W,)),('Canopy',1,canopy,(.46,2.16,.657))]:
        if K=='Glass' and label in ('Gas','Dish'): continue
        if formal_style and label=="Gas": continue
        add(label,'hang',weight,fn,*args)
    if K=='Stalin':
        import rich
        rich.add_all(lambda label,role,weight,high,fn,*args: add(label,role,weight,fn,*args,high=high or 0),wall,glazing)
    mesh.save(prefix,parts,atlas.make(dict(table,signs=signs,seed=sum(map(ord,name)),wear=wear,course=course,plaster=plaster)))
    if name!=prefix:
        Path(prefix+'.glb').replace(name+'.glb')
    Path(name+'.json').write_text(json.dumps(table,indent=2)+'\n')

if __name__=='__main__':
    build(sys.argv[1])
