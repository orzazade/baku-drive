"""The house of Aghabala Guliyev, Mukhtarov 24, corner of Tolstoy Street. From nine Commons photos of 2014 and 2024 (SOURCES.md).
Heights are read from the straight photo of the door bay, a door leaf taken as 2.3 m wide with its frame."""
from stone import *

wall,low,carve,shade='c9b083','bda478','dcc89f','8f7a58'

def ring(x,y,z,r,k=carve,n=6,depth=.07):
    def circle(d):return [(x-d*cos(tau*i/n),z+d*sin(tau*i/n)) for i in range(n+1)]
    strip(k,circle(r*.55),circle(r),y,depth)

def carving(x,y,z,w,h,pitch=.3):
    """A field of cut leaves: rings with a bud in each, on a sunk ground, in a raised edge."""
    slab(shade,x,y,z,w,h,.03)
    a,b=max(1,round(w/pitch)),max(1,round(h/pitch))
    for u in row(w,a):
        for v in row(h,b):ring(x+u,y-.03,z+h/2+v,min(w/a,h/b)*.47)
    for s in (-1,1):slab(carve,x+s*(w/2+.03),y,z-.05,.06,h+.1,.1)
    for v in (z-.06,z+h):slab(carve,x,y,v,w+.12,.06,.1)

def horseshoe(x,y,z,w,h,rim=.13,fill=glass,lobes=9,depth=.16):
    """Straight below, and above more than half a circle that closes in again over the posts."""
    r=w*.5
    mid=z+h-r
    start=-.62
    def path(d):
        return [(x-(r+d)*cos(start+(pi-2*start)*i/16),mid+(r+d)*sin(start+(pi-2*start)*i/16)) for i in range(17)]
    inner=path(0)
    if fill:m.face(fill,*[(a,y-.02,b) for a,b in reversed(inner)])
    strip(carve,inner,path(rim),y,depth)
    for i in range(lobes):
        a=start+(pi-2*start)*(i+.5)/lobes
        ring(x-(r+rim*1.75)*cos(a),y-.05,mid+(r+rim*1.75)*sin(a),rim*.85,carve,6,.09)

def pair(x,y,z=1.75):
    """Two windows side by side under horseshoe arches, thin columns, cut panels under the sill."""
    slab(low,x,y,z-.95,2.34,4.02,.05)
    for s in (-1,1):
        u=x+.5*s
        slab(light,u,y-.05,z,.82,1.98,.03)
        for v in (-.17,.17):slab(glass,u+v,y-.08,z+.07,.29,1.84,.02)
        horseshoe(u,y-.05,z+1.9,.74,.84)
        carving(u,y-.05,z-.72,.56,.42,.28)
    for v in (-1.02,0,1.02):
        column(x+v,y-.16,z,2.12,.075,carve,8)
        slab(carve,x+v,y-.02,z+2.12,.24,.12,.26)
    for v in (-.84,0,.84):ring(x+v,y-.05,z+2.86,.13,carve,8)
    slab(carve,x,y,z-.12,2.4,.12,.24)
    for v in (-1.2,1.2):slab(carve,x+v,y,z,.07,3.08,.1)
    slab(carve,x,y,z+3.03,2.47,.09,.13)

def upper(x,y,z=6.5,w=1.12):
    """One round window in a square cut frame."""
    slab(low,x,y,z-.06,w+.86,3.02,.04)
    arch(x,y-.04,z,w,2.42,k=carve,fill=glass,depth=.16,rim=.1)
    slab(light,x,y-.06,z,.07,2.3,.03)
    slab(light,x,y-.06,z+1.62,w,.07,.03)
    for s in (-1,1):
        column(x+s*(w/2+.2),y-.13,z,1.95,.065,carve,8)
        for i in range(3):ring(x+s*(w/2+.02+.1*i),y-.04,z+2.2+.24*i,.11+.02*i,carve,6)
        slab(carve,x+s*(w/2+.4),y,z-.06,.09,3,.12)
    slab(carve,x,y,z+2.86,w+.95,.1,.18)
    slab(carve,x,y,z-.14,w+.9,.12,.2)
    carving(x,y,z-.58,.95,.3,.3)

def bracket(x,y,z,h,d,w=.26):
    """Steps out as it goes up."""
    for i in range(4):slab(carve,x,y,z+h*i/4,w,h/4+.01,d*(i+1)/4)

def courses(w,y,lo,hi,pitch=.44):
    """The joints of the big blocks: thin dark lines, frames and windows lie over them."""
    z=lo
    while z<hi:
        slab(shade,0,y,z,w,.035,.012)
        z+=pitch

def eave(w,y=0,z=9.86,skip=()):
    free=lambda u:all(abs(u-a)>b for a,b in skip)
    for u in row(w,int(w/.31)):
        if free(u):arch(u,y,z,.19,.34,.095,k=carve,fill=shade,depth=.05,rim=.035,n=4)
    for u in row(w,int(w/.78)):
        if free(u):bracket(u,y,z+.42,.5,.4,.2)
    band(0,y,z+.92,w+.3,.5,carve)

def tower(x,w,out=.6):
    """Hangs out over the lower floor on brackets, with a honeycomb niche over the window and teeth on top."""
    y=-out
    slab(wall,x,0,5.62,w,7.2,out)
    slab(low,x,0,.9,w,4.6,.12)
    for s in (-1,1):
        for v in (.18,.62):bracket(x+s*(w/2-v),-.12,4.72,.72,out-.12)
        slab(wall,x+s*(w/2-.3),y,5.95,.6,6.5,.12)
        column(x+s*(w/2-.68),y-.08,9.3,2.7,.07,carve,8)
        # The lower window stands alone, between two broad strips of blocks.
        slab(low,x+s*(w/2-.34),-.12,.9,.68,4.6,.06)
    slab(low,x,-.12,.95,1.6,3.85,.04)
    slab(light,x,-.16,1.75,1,2,.03)
    for v in (-.21,.21):slab(glass,x+v,-.19,1.82,.36,1.86,.02)
    horseshoe(x,-.16,3.66,.96,1.02,.15,lobes=11)
    for s in (-1,1):column(x+.66*s,-.24,1.75,2.1,.08,carve,8)
    carving(x,-.16,1.02,.8,.46,.24)
    slab(carve,x,-.12,1.62,1.6,.12,.18)
    upper(x,y,6.5,1.12)
    # The niche: a deep pointed arch with rows of small cells that step in towards the top.
    slab(low,x,y,9.5,w-1.5,2.75,.03)
    arch(x,y-.03,9.5,1.12,2.5,1.5,True,carve,dark,.2,.11,14)
    for j in range(6):
        n=6-j
        for u in row(1.02*(1-j/7),n):
            arch(x+u,y-.03-.03*(j%2),9.52+j*.39,1.02*(1-j/7)/n*.82,.38,.19,True,carve if j%2 else low,shade,.09,.03,4)
    for s in (-1,1):
        for i in range(8):ring(x+s*(.78+.02*(i%2)),y-.03,9.66+.32*i,.14,carve,6)
    band(x,y,12.2,w+.12,.42,carve)
    slab(wall,x,0,12.55,w+.1,.5,out+.06)
    for u in row(w+.1,5):slab(carve,x+u,.24,13.05,.4,.46,out+.3)

def strings(w,y=0,door=0):
    """What runs along the whole front. The bands stop at a great door on the right."""
    slab(ash,0,y,0,w,.86,.1)
    slab(low,0,y,.86,w,.1,.16)
    w-=door
    band(-door/2,y,5.42,w+.1,.34,carve)
    for u in row(w,int(w/.3)):ring(u-door/2,y-.17,5.36,.12,carve,6,.05)

def cellar(x):
    slab(dark,x,-.1,.24,.95,.44,.03)
    for u in row(.9,6):slab(metal,x+u,-.13,.24,.03,.44,.03)

def leaves(x,y,z,w,h):
    """A dark carved door of two leaves."""
    slab('3a2b24',x,y,z,w,h,.1)
    for s in (-1,1):
        u=x+s*w*.25
        slab('4d3930',u,y-.1,z+.12,w*.38,h*.2,.05)
        ring(u,y-.15,z+.12+h*.1,h*.07,'5d463a',4,.04)
        arch(u,y-.1,z+h*.28,w*.32,h*.44,k='5d463a',fill='46342b',depth=.06,rim=.05,n=8)
        slab('4d3930',u,y-.1,z+h*.78,w*.38,h*.13,.05)
        slab('5d463a',u,y-.1,z+h*.94,w*.42,.08,.1)
    slab('5d463a',x,y-.1,z,.07,h,.06)

def portal(x):
    """The great door to Tolstoy Street: a round horseshoe fan over it, in a square cut frame 7.5 m high."""
    slab(low,x,0,0,3.7,7.4,.1)
    leaves(x,-.1,.18,2,3.7)
    slab(carve,x,-.1,3.95,2.7,.16,.2)
    for u in row(1.8,7):ring(x+u,-.12,4.3,.15,carve,8,.1)
    for s in (-1,1):
        column(x+s*1.28,-.3,.9,3.05,.13,carve,12)
        slab(low,x+s*1.28,-.1,0,.42,.9,.36)
        for i in range(3):slab(carve,x+s*(1.36-.1*i),-.1,4.02+.17*i,.5-.1*i,.17,.4-.07*i)
        for i in range(24):ring(x+s*1.68,-.1,.35+.29*i,.12,carve,4,.06)
        carving(x+s*1.2,-.1,6.35,.55,.55,.27)
        slab(carve,x+s*1.84,0,0,.1,7.4,.24)
    horseshoe(x,-.12,4.45,1.3,1.35,.16,'2b2f35',13,.3)
    for r,n in ((.98,15),(1.2,21)):
        for i in range(n):
            a=-.5+(pi+1)*(i+.5)/n
            ring(x-r*cos(a),-.12,5.15+r*sin(a),.105,carve,5,.14)
    for i in range(4):
        for s in (-1,1):ring(x+s*(.17+.13*(i%2)),-.15,4.85+.2*i,.12,metal,8,.03)
    slab(carve,x,0,7.4,3.85,.16,.34)

def Bay():
    """Over the door to Mukhtarov Street: a stone bay on four long brackets."""
    slab(dark,0,-.02,.1,2.3,5,.03)
    leaves(0,-.06,.18,1.9,3.55)
    arch(0,-.06,3.75,1.9,1.05,.95,k=carve,fill='2b2f35',depth=.2,rim=.14)
    for i in range(7):ring(-.6+.2*i,-.1,4.05+.3*sin(pi*i/6),.12,metal,6,.03)
    for s in (-1,1):
        slab(low,s*1.36,0,.9,.72,3,.2)
        for v in (-.2,.2):column(s*1.36+v,-.3,2.2,1.5,.07,carve,8)
        for v in (1.18,1.62):bracket(s*v,-.05,3.85,1.75,1.15,.3)
        slab(metal,s*1.36,-.4,2.45,.16,.36,.16)
    slab(wall,0,0,5.6,4.1,5.6,1.15)
    band(0,-1.15,5.6,4.25,.4,carve)
    for u in row(4,13):ring(u,-1.32,5.55,.13,carve,6,.05)
    y=-1.15
    slab(low,0,y,6.38,2.2,3.3,.04)
    slab(light,0,y-.04,6.6,1.56,2.45,.03)
    for v in (-.38,.38):
        for a,b in ((6.67,1.5),(8.26,.7)):slab(glass,v,y-.07,a,.64,b,.02)
    for s in (-1,1):
        column(s*.98,y-.12,6.55,2.35,.08,carve,8)
        for i in range(9):ring(s*1.2,y-.04,6.6+.31*i,.13,carve,4,.05)
        carving(s*.42,y-.04,6.12,.62,.3,.3)
        # The narrow windows on its sides.
        with frame(s*2.05,-.57,s*pi/2):
            arch(0,-.02,6.6,.62,2.3,k=carve,fill=glass,depth=.1,rim=.08)
    slab(carve,0,y,9.1,2.5,.12,.2)
    carving(0,y-.02,9.25,2.2,.3,.3)
    for u in (-1.6,-.85,.85,1.6):bracket(u,y,10.2,.62,.34,.24)
    carving(0,y,10.3,1,.4,.25)
    slab(carve,0,.1,10.85,4.5,.16,1.65)
    slab(carve,0,.2,11.01,4.85,.18,1.95)
    slab(slate,0,.2,11.19,4.7,.12,1.85)

def GuliyevHouse(rings,holes):
    p,=rings
    if winding(p)<0:p=p[::-1]
    shell(p,11,wall,roof='7c7468')
    west,south=dist(p[3],p[0]),dist(p[0],p[1])
    t=3.3
    with edge(p[3],p[0]):
        strings(west);courses(west,0,1.2,9.7)
        end=west/2-t/2
        gap=(west/2-t-2.1)/2
        for s in (-1,1):
            tower(s*end,t)
            for i in (0,1):
                x=s*(2.1+gap*(i+.5))
                pair(x,0);upper(x,0);cellar(x)
            column(s*(2.1+gap),-.14,7.1,3.1,.17,carve,10)
            bracket(s*(2.1+gap),0,6.75,.38,.34,.3)
            slab(carve,s*(2.1+gap),0,10.2,.62,.8,.5)
        Bay()
        eave(west,skip=[(-end,t/2),(end,t/2),(0,2.2)])
    with edge(p[0],p[1]):
        strings(south,door=3.9);courses(south,0,1.2,9.7)
        a=-south/2
        tower(a+t/2,t)
        gap=(south-t-4)/2
        for i in (0,1):
            x=a+t+gap*(i+.5)
            pair(x,0);upper(x,0);cellar(x)
        portal(south/2-2.05)
        # The iron balcony on the upper floor.
        x=a+t+gap*1.5
        box('8a5a3c',x,-.55,5.86,2.7,1.1,.1)
        for z in (5.96,6.9):slab(metal,x,-1.04,z,2.7,.04,.04)
        for u in row(2.6,9):ring(x+u,-1.05,6.43,.2,metal,8,.03)
        for s in (-1,1):
            rod(metal,(x+s*1.33,-.02,6.9),(x+s*1.33,-1.06,6.9),.025,5)
            for j in range(4):rod(metal,(x+s*1.33,-.2-.26*j,5.96),(x+s*1.33,-.2-.26*j,6.9),.018,4)
            bracket(x+s*1.05,0,5.45,.4,.8,.16)
        eave(south,skip=[(a+t/2,t/2)])
    # To Hazi Aslanov Street and the yard: plain walls in the same rhythm. LIKELY, no photo shows them.
    for i in (1,2):
        with edge(p[i],p[(i+1)%4]):
            w=dist(p[i],p[(i+1)%4])
            slab(ash,0,0,0,w,.86,.1)
            band(0,0,5.42,w,.3,carve);band(0,0,10.7,w,.4,carve)
            for x in row(w,int(w/3.1)):
                pane(x,0,1.9,1.1,2.4,glass,carve,False);pane(x,0,6.6,1.1,2.4,glass,carve,False)
