"""Rebuild all places, or pass a list of names after --."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sites import survey,manifest
from stone import *
from guliyev import GuliyevHouse

def pinnacle(x,y,z,r,h):
    lathe(cream,x,y,[(z,r),(z+h*.18,r),(z+h*.24,r*1.35),(z+h*.75,r*.16),
                       (z+h*.8,r*.33),(z+h*.88,r*.26),(z+h,.016)],8)

def fan(x,y,z,r,rise,n=7):
    for i in range(1,n):
        a=i*pi/n
        rod(wood,(x,y,z),(x+r*cos(a),y,z+rise*sin(a)),.05)
    slab(wood,x,y+.04,z-.075,2*r,.15,.16)

def balustrade(x,y,z,w,n):
    for u in row(w,n):
        lathe(cream,x+u,y,[(z,.102),(z+.16,.064),(z+.32,.105),(z+.48,.058),(z+.6,.083)],6,False)
    box(light,x,y,z+.6,w,.29,.11,'u')

def Ismailiyya(rings,holes):
    p,=rings
    shell(p,18.9,stone)
    returns(p,18.9,[2],floors=3)
    with edge(p[3],p[2]):
        slab(ash,0,0,0,42.25,.74,.2)
        for x in (-15.55,15.55):
            slab(cream,x,0,0,10.8,20.8,.54)
            slab(stone,x,-.54,7.7,8.1,11.9,.08)
            band(x,-.53,19.5,10.85,.56)
            for j in range(5):
                slab(stone,x,0,20.8+j*.96,7.5-j*1.46,.96,1.2)
                band(x,-1.14,21.48+j*.96,7.65-j*1.46,.28)
                for s in (-1,1):pinnacle(x+s*(3.53-j*.73),-1,21.75+j*.96,.18,.88)
            wheel(x,-1.22,23,.5,cream)
            arch(x,-1.21,20.1,3.35,1.52,1.28,k=cream,fill=sand,depth=.15)
            for s in (-1,1):
                u=x+4.61*s
                column(u,-.68,7.8,12.2,.3)
                for j in range(4):
                    a=tau*j/4
                    column(u+.49*cos(a),-.65+.49*sin(a),20.2,1.78,.102,n=8)
                pinnacle(u,-.65,21.93,.62,4.28)
                rose(x+3.62*s,-.6,5.93,.69,6)
        band(0,-.59,7.15,42.3,.61)
        for x in [-15.55,-7,0,7,15.55]:
            y=-.56 if abs(x)>12 else -.02
            arch(x,y,.26,4.92,6.24,2.48,k=sand,depth=.38,rim=.31)
            arch(x,y-.34,.26,4.92,6.24,2.48,k=cream,fill=None,depth=.19,rim=.105)
            fan(x,y-.18,4.02,2.43,2.46,9)
            for s in (-1,1):
                column(x+2.75*s,y-.4,.27,3.75,.155)
                slab(wood,x+1.37*s,y-.065,.3,.16,3.73,.16)
            if x==0:
                door(0,y-.11,.45,2.69,3.43)
                steps(0,y-.21,4.8,3)
            else:
                for u in row(4.85,6):slab(wood,u+x,y-.045,.28,.065,3.73,.1)
                slab(wood,x,y-.052,2.34,4.92,.08,.14)
                slab(cream,x,y-.4,.12,5.5,.22,.34)
        for x in [-3.5,3.5]:
            rose(x,-.11,6.39,.66)
            pinnacle(x,-.3,4.06,.28,1.6)
        for x in row(20.25,6)+[-15.55,15.55]:
            end=abs(x)>12
            y=-.68 if end else -.03
            w=3.56 if end else 2.68
            top=16.49 if end else 14.93
            arch(x,y,8.12,w,top-8.12,2.25,True,cream,glass,.39,.22)
            for j in (-1,1):
                u=x+j*w*.248
                arch(u,y-.05,8.17,w*.46,top-9.47,1.22,True,cream,None,.22,.065,10)
                slab(wood,u,y-.08,8.21,.07,4.24,.1)
                column(x+j*(w*.5+.18),y-.38,8.15,top-10.44,.12,n=8)
            for z in [9.5,11.76,top-2.61]:slab(wood,x,y-.075,z,w,.08,.12)
            wheel(x,y-.18,top-1.13,.39,cream,12)
            balustrade(x,y-.48,7.57,w,8)
            if end:
                arch(x,y-.33,8.06,4.6,9.61,3,True,cream,None,.3,.29)
                for s in (-1,1):rose(x+s*1.94,-.71,17.99,.58,6)
        for x in row(16.875,5):
            rose(x,-.04,16.42,1.61)
        band(0,0,18.29,20.3,.5)
        for x in row(19.7,9):
            slab(cream,x,0,18.9,1.09,.64,.62)
            pinnacle(x,-.3,19.54,.42,1.44)
            wheel(x,-.63,19.26,.23,cream,10)
        for x in row(20.1,42):slab(sand,x,0,17.99,.26,.28,.25)

def clock(x,y,z):
    wheel(x,y,z,1.48,gold,40,light)
    for j in range(12):
        a=tau*j/12
        rod(dark,(x+cos(a),y-.06,z+sin(a)),(x+1.18*cos(a),y-.06,z+1.18*sin(a)),.048)
    for a,r in [(2.6,.74),(.52,1.06)]:
        rod(dark,(x,y-.105,z),(x+r*cos(a),y-.105,z+r*sin(a)),.071)
    wheel(x,y-.12,z,.15,gold,12)

def CityHall(rings,holes):
    p,=rings
    # Service lane clips the square heel. Splay the last 1.4 metres.
    x,y=p[0]
    p=[(x,y-1.4),*p[1:],(x-1.4,y)]
    shell(p,17.3,stone)
    returns(p,17.3,[1,3,5],pitch=4.1)
    for a,b in [(p[6],p[5]),(p[2],p[1])]:
        with edge(a,b):
            w=dist(a,b)
            slab(brick,0,0,5.06,w,10.01,.055)
            for z in [0,4.42,9.87,14.95,16.71]:band(0,-.05,z,w,.57 if z>14 else .34)
            for x in row(w,7):
                pane(x,-.072,1.4,1.49,2.34)
                pane(x,-.072,5.76,1.73,3.16)
                pane(x,-.072,10.77,1.56,3.02)
                for u in [x-1.12,x+1.12]:
                    column(u,-.27,5.34,3.91,.147,n=8)
                    slab(cream,u,-.07,10.32,.26,4.57,.2)
                arch(x,-.2,9.02,2.22,.77,.53,k=cream,fill=sand,depth=.2,rim=.11,n=10)
                band(x,-.12,13.96,2.42,.42)
                wheel(x,-.11,16,.47)
            for x in row(w,round(w/.59)):
                slab(cream,x,-.22,14.69,.24,.3,.35)
            x=(w/2-2.05)*(1 if a==p[2] else -1)
            slab(stone,x,.01,17.3,4.08,1.81,3.6)
            wheel(x,-1.82,18.25,.88)
            band(x,-1.8,19,4.36)
    with edge(p[4],p[3]):
        for x in (-8.3,8.3):
            pane(x,0,1.38,1.7,2.58)
            arch(x,0,5.83,4.08,7.27,2.05,True,cream,glass,.37,.3)
            fan(x,-.15,11.05,2.03,1.99)
            for u in row(4,3):slab(metal,u+x,-.09,5.84,.11,5.24,.15)
            for z in [4.46,13.68,15.19,16.88]:band(x,0,z,6.61,.49)
            for s in (-1,1):column(x+s*2.66,-.32,5.05,8.61,.26)
        for s in [-1,1]:
            x=s*4.45
            slab(cream,x,0,.02,2.8,20.17,1.42)
            for j in range(18):slab(stone,x,-1.42,.25+j*.82,2.74,.73,.13)
            wheel(x,-1.56,5.04,.74,sand)
            column(x,-1.48,14.37,5.54,.49)
            rose(x,-1.78,16.81,.79)
        arch(0,-.03,0,6.14,6.1,2.79,k=cream,fill=dark,depth=1.48,rim=.38)
        door(0,-.07,.3,4.4,4.24)
        steps(0,-.3,5.37,2)
        arch(0,-.03,7.05,6.14,11.44,3.21,k=cream,fill=dark,depth=1.48,rim=.39)
        pane(0,-.06,7.23,3.75,7.02)
        lathe(cream,0,-1.21,[(6.08,1.04),(6.55,2.58),(6.87,3.24),(7.19,3.24)],32)
        for j in range(23):
            a=pi*j/22
            column(3*cos(a),-1.21-3*sin(a),7.19,.91,.094,n=6)
            if j:rod(cream,(3*cos(a),-1.21-3*sin(a),8.1),(3*cos(a-pi/22),-1.21-3*sin(a-pi/22),8.1),.115)
        box(stone,0,3.2,17.3,12,6.37,2.9,'u')
        for j in range(3):band(0,-1.54,19.08+j*.39,12+j*.47,.5+.22*j)
        for x in row(11.6,13):slab(cream,x,-1.45,18.52,.36,.62,.69)
        box(cream,0,2.79,20.2,6.9,6.89,5.55,'u')
        clock(0,-.71,22.75)
        for s in (-1,1):
            column(s*2.44,-.72,20.26,4.52,.35)
            rod(cream,(s*3.31,-1.13,24.66),(0,-1.13,26.02),.24)
        band(0,-.71,24.53,6.98,.67)
        lathe(stone,0,2.79,[(25.75,3.34),(26.14,3.72),(26.7,3.21),(27,2.7)],8)
        for j in range(8):
            a=tau*j/8
            column(2.24*cos(a),2.79+2.24*sin(a),27,4.84,.32)
        lathe(slate,0,2.79,[(31.84,2.86),(32.14,3.19),(33.42,1.34),(35,.45),(35.48,.11)],8)
        pinnacle(0,2.79,35.48,.2,2.58)

def dome(x,y,z,r,h,k=cream,ribs=0):
    profile=[(z+h*sin(j*pi/24),r*cos(j*pi/24)) for j in range(12)]+[(z+h,.055)]
    lathe(k,x,y,profile,40)
    for j in range(ribs):
        a=tau*j/ribs
        path=[(x+u*cos(a),y+u*sin(a),v) for v,u in profile]
        for p,q in zip(path,path[1:]):rod(gold,p,q,.053,5)
    pinnacle(x,y,z+h,.21,1.17)

def lantern(x,y,z,r,k):
    lathe(k,x,y,[(z,r),(z+.25,r*1.14),(z+.56,r*1.14)],16)
    for j in range(8):
        a=tau*j/8
        column(x+.8*r*cos(a),y+.8*r*sin(a),z+.56,2.5,.115,light,8)
    lathe(light,x,y,[(z+3.06,r),(z+3.34,1.16*r),(z+3.47,r)],16)
    dome(x,y,z+3.47,r,.93,gold)

def Philharmonic(rings,holes):
    p,=rings
    # Street drum and the small round pavilion share an outline with the garden wing.
    shell(p,10.8,yellow)
    for i,w in sides(p):
        slab(cream,0,0,.22,w,.52,.12)
        band(0,0,5.55,w,.37,light)
        band(0,0,10.49,w,.48,light)
        if 13<=i<=23:
            if i==17:
                steps(0,0,3.28,4)
                door(0,0,.6,2.45,3.53)
                band(0,0,4.25,3.18,.53)
            elif w>2.7:
                pane(0,0,1.54,1.57,2.73,glass,light)
            if w>2.45:
                arch(0,0,6.16,2,3.35,1,k=light,fill=cream,depth=.22,rim=.14)
            slab(light,-w/2+.13,0,.7,.23,4.83,.22)
        elif 1<=i<=10:
            arch(0,0,1.44,1.23,3.26,.64,k=light,rim=.12,n=10)
            pane(0,0,6.54,1.25,2.38,sky,light)
            slab(light,w/2-.1,0,.81,.18,4.76,.15)
        elif i in (25,26,27,11):
            for u in row(w,round(w/3.44)):
                pane(u,0,1.43,1.44,2.71,glass,cream)
                if i==25:
                    pane(u,0,6.01,3.03,4.15,sky,wood)
                    for v in [-.69,.69]:slab(wood,u+v,-.09,6,.074,4.22,.12)
                else:arch(u,0,6.31,1.82,3.13,k=light,rim=.13,n=10)
        elif w>3.9:
            for u in row(w,round(w/3.6)):pane(u,0,1.53,1.57,2.87)
    lathe(cream,2.76,-12,[(10.8,15.3),(11.2,15.51),(11.54,14.76)],48)
    dome(2.76,-12,11.54,14.76,3.3,yellow,16)
    lantern(2.76,-12,14.84,1.54,yellow)
    for x,y in [(-12.7,-15.87),(20.8,-10.23)]:
        box(yellow,x,y,10.8,5.23,5.23,10.17,'u')
        for j in range(4):
            with frame(x,y,j*pi/2):
                slab(cream,0,-2.62,12.5,.35,2.61,.11)
                for z in [16.28,20.3]:band(0,-2.61,z,5.56,.55,light)
                arch(0,-2.62,16.79,2.19,2.95,k=light,fill=sand)
                for u in [-2,2]:column(u,-2.7,16.71,3.65,.23,light)
        lantern(x,y,20.97,1.48,cream)
    # Open garden belvedere. Its outer columns stand clear of the hall.
    x,y=-22.6,-37.5
    for j in range(10):
        a=tau*j/10
        column(x+5.1*cos(a),y+5.1*sin(a),10.8,4.15,.215,light)
    lathe(cream,x,y,[(14.95,5.53),(15.17,5.81),(15.47,5.81)],32)
    dome(x,y,15.47,5.8,1.47,yellow)
    with frame(2,43.12,pi):
        for j in range(13):
            a=pi*j/12
            u,v=10.3*cos(a),-10.3*sin(a)
            column(u,v,0,6.06,.288,light)
            if j:
                with edge((u,v),last):
                    box(cream,0,0,6.06,2.76,.88,.54,'lr')
            last=u,v
        for u in [-4,0,4]:door(u,-.19,.3,2.45,3.3)
        steps(0,-.31,11,2)

def poet(x,y,z,j):
    # Individual robes, turbans, books and gestures, with featureless stone heads.
    k=light
    box(cream,x,y,z,1.5,1.16,.54)
    lathe(k,x,y,[(z+.54,.54),(z+.71,.55),(z+1.58,.39),(z+2,.33),
                 (z+2.5,.47),(z+2.61,.23),(z+2.73,.16),(z+2.88,.23),
                 (z+3.11,.22),(z+3.23,.14),(z+3.29,.045)],12)
    if j<4:
        lathe(cream,x,y,[(z+3.03,.25),(z+3.16,.31),(z+3.25,.24),(z+3.4,.07)],12)
    for side in (-1,1):
        elbow=(x+side*.48,y-.11,z+1.95)
        rod(k,(x+.31*side,y,z+2.41),elbow,.17,9)
        rod(k,elbow,(x+side*(.1 if j%2 else .21),y-.4,z+1.72+(j+side)%3*.25),.134,9)
    if j%2:box(cream,x+.12,y-.39,z+1.76,.44,.13,.56)
    for u in row(.66,5):rod(cream,(x+u,y-.455,z+.57),(x+u*.66,y-.29,z+1.86),.038)

def NizamiMuseum(rings,holes):
    p,=rings
    shell(p,14.76,cream,holes)
    returns(p,14.76,[2],pitch=3.95)
    with edge(p[2],p[3]):
        for x in row(45,12):
            slab(stone,x,0,0,3.73,.52,.43)
            if abs(x)<3:
                door(x,0,.3,2.3,3.19)
                steps(x,-.17,2.55,2)
            else:
                arch(x,0,.86,2.05,2.81,.54,False,light,glass,.29,.15,10)
                slab(wood,x,-.06,.9,.075,2.49,.1)
            slab(light,x+1.65,0,.24,.39,4,.51)
            if abs(x)>11.25:
                arch(x,0,5.44,1.33,2.79,k=light,rim=.13)
                pane(x,0,10.8,1.55,2.39)
                slab(light,x+1.65,0,4.56,.39,9.38,.42)
        for z in [4.05,13.86,14.55]:band(0,0,z,45,.57,light)
        for x in (-16.9,16.9):band(x,0,9.65,11.22,.57,light)
        for z in [4.32,13.36,14.56]:
            slab(cream,0,0,z,23,.38,1.47)
        slab(tile,0,-.16,12.65,22.54,.71,1.27)
        slab(tile,0,0,4.5,22.54,8.79,.17)
        for j,x in enumerate(row(22.5,6)):
            arch(x,-.18,4.68,3.06,7.57,1.85,True,light,dark,1.19,.16)
            for s in [-1,1]:
                # Majolica spandrels between the cusps and the upper string course.
                arc=[]
                for i in range(9):
                    a=i*pi/16
                    v=sin(a)
                    arc.append((x+s*1.76*cos(a),-1.34,10.4+2.08*1.4*v/(1+.4*v)*(1-.28*cos(a))))
                if s==1:arc.reverse()
                for a,b in zip(arc,arc[1:]):
                    m.face(tile,a,b,(b[0],b[1],12.68),(a[0],a[1],12.68))
            poet(x,-.92,4.71,j)
            for u in [-1.54,1.54]:
                column(x+u,-1.39,4.51,5.91,.11,light,8)
            for s in [-1,1]:wheel(x+s*1.24,-1.36,12.32,.31,gold,12)
        box(cream,0,1.02,14.76,23,5,4.29,'u')
        for x in row(22.5,6):
            for u in row(3.32,3):
                arch(x+u,-1.51,15.08,.85,2.76,.74,True,light,glass,.26,.078,10)
            pinnacle(x+1.82,-1.52,19.15,.23,1.29)
        for z in [4.32,13.36,14.56,18.9]:band(0,-1.46,z,23.24,.56,light)
        for x in row(22.64,48):slab(light,x,-1.52,18.52,.22,.37,.31)

def OperaTheatre(rings,holes):
    p,=rings
    shell(p,15.97,stone)
    returns(p,15.97,[3],pitch=3.75)
    with edge(p[0],p[3]):
        slab(ash,0,0,0,33.86,1.94,.21)
        for x in [-13.72,-8.6,8.6,13.72]:
            outer=abs(x)>10
            w=5.98 if outer else 3.9
            slab(sand,x,0,1.95,w,13.82,.39)
            if outer:
                arch(x,-.39,5,3.44,8.98,1.95,k=cream,depth=.51,rim=.28)
                for u in [-1.02,0,1.02]:
                    column(x+u,-.89,5,6.19,.134)
                    slab(cream,x+u,-.47,2.28,.57,1.66,.26)
                fan(x,-.58,11.86,1.69,1.72)
                wheel(x,-.81,12.95,.78,cream,20,sand)
            else:
                for z in [2.8,7.21,11.69]:pane(x,-.42,z,1.92,2.84)
            for z in [4.45,14.67,15.6]:band(x,-.42,z,w,.54)
            pinnacle(x,-.69,16.02,.23,1.88)
        for s in [-1,1]:
            x=5.36*s
            slab(cream,x,0,5.59,2.39,11.17,.81)
            for j in range(4):box(sand,x,-.38,16.76+j*.62,2.96-j*.32,2.8-j*.32,.62)
            lathe(slate,x,.22,[(19.24,1.43),(19.66,1.61),(20.51,1.11),(20.73,1.04),(21.2,.11)],8)
            pinnacle(x,.22,21.2,.16,1.47)
            for z in [8.78,13.02,15.38,16.47,18.14]:
                band(x,-.84,z,2.89,.43)
            rose(x,-.83,14.44,.91)
            for u in [-.84,.84]:column(x+u,-.83,6.75,5.88,.17)
        arch(0,0,7.78,8.13,6.16,1.49,k=cream,fill=sky,depth=.51,rim=.39,n=24)
        for x in row(7.9,9):slab(wood,x,-.07,7.81,.082,5.19,.18)
        for z in [9.42,11.73]:slab(wood,0,-.25,z,8.2,.18,.13)
        for j in range(3):
            slab(cream,0,0,15.94+j*.43,8.42-2.1*j,.43,.82)
            band(0,-.81,16+j*.43,8.64-j*2.1,.35)
        for x in [-3.3,0,3.3]:
            door(x,0,.9,2.46,3.62)
            arch(x,-.08,4.5,2.38,1.13,.89,k=wood,fill=glass,depth=.18,rim=.09)
            fan(x,-.17,4.55,1.19,.89)
        box(sand,0,-1.64,0,13.18,3.28,.9,'b')
        steps(0,-3.28,13.18,6)
        for x in [-5.89,-4.84,-1.76,1.76,4.84,5.89]:
            column(x,-2.51,.9,5.12,.39,ash)
        box(cream,0,-1.62,6.02,13.16,3.28,.69)
        band(0,-3.26,6.31,13.31,.48)
        balustrade(0,-3.21,6.72,13,29)
        for x in row(12.7,13):wheel(x,-3.29,6.2,.152,gold,10)
        for x in [-16.46,16.46]:pinnacle(x,-.46,15.97,.25,2.1)
    box(ash,0,9,15.97,23.8,18,5.02,'u')
    box(slate,0,9,20.99,24.2,18.42,.51,'u')

def DramaTheatre(rings,holes):
    p,=rings
    shell(p,18.87,cream)
    returns(p,18.87,[0],pitch=4.06)
    with edge(p[1],p[0]):
        box(stone,0,-1.41,0,38.06,2.82,1.05,'b')
        steps(0,-2.82,37.35,7)
        for x in row(23.6,6):
            door(x,0,1.05,2.64,3.41)
            arch(x,0,5.29,2.58,7.13,1.68,True,stone,sky,.21,.11)
            for u in (-.52,.52):slab(metal,x+u,-.035,5.3,.067,6.66,.12)
            for z in [6.75,8.35,9.95,11.15]:slab(metal,x,-.05,z,2.61,.075,.16)
            arch(x,0,13.61,1.74,2.15,1.07,True,stone,glass,.21,.11)
        for x in row(27.54,7):
            box(light,x,-1.62,1.05,.92,1.64,15.6,'u')
            box(stone,x,-1.62,1.05,1.31,1.95,.69,'u')
            box(light,x,-1.62,16.24,1.32,1.94,.47)
            for u in [-.32,0,.32]:slab(cream,x+u,-2.44,5,.059,11.22,.07)
        box(stone,0,-1.31,4.56,24.35,2.67,.49)
        for x in [-15.37,15.37]:
            slab(cream,x,0,1.05,6.85,15.88,2.59)
            slab(sand,x,-2.59,4.88,2.38,11.26,.085)
            for j in range(11):
                for u in [-.51,.51]:wheel(x+u,-2.69,5.46+j*.996,.47,cream,8,ash)
                wheel(x,-2.72,5.46+j*.996,.24,light,8,sand)
            for s in [-1,1]:
                slab(light,x+s*1.41,-2.59,4.77,.22,11.44,.24)
            for z in [1.08,4.41,16.42]:band(x,-2.59,z,6.89,.43)
        slab(cream,0,0,16.69,38.1,2.18,2.9)
        for z in [16.73,18.32,18.76]:band(0,-2.89,z,38.37,.74)
        for u in row(37.72,65):slab(stone,u,-2.91,18,.28,.32,.42)
        for x in row(23.6,6):rose(x,-2.93,17.55,.42,6)
    box(stone,0,8,18.87,26.84,20.27,6.02,'u')
    box(cream,0,8,24.89,27.3,20.75,.46,'u')

def minaret(x,y,z,r,h,modern=False):
    k=stone if modern else sand
    top=z+h
    lathe(k,x,y,[(z,1.13*r),(z+.13*h,1.1*r),(top-2*r,.86*r),
                 (top-1.87*r,.89*r),(top-1.77*r,.86*r),(top-r,.86*r),
                 (top-.4*r,1.19*r),(top-.32*r,1.26*r),(top,1.26*r),
                 (top+.05*r,.71*r),(top+1.62*r,.69*r)],40)
    for j in range(28):
        a=tau*j/28
        with frame(x,y,a):
            # Cut corbels below the gallery and pierced rail above.
            u=-1.07*r
            lathe(cream if modern else stone,0,u,[(top-.91*r,.026),(top-.58*r,.125*r),(top-.41*r,.128*r)],6,False)
            rod(gold if modern else cream,(0,-1.2*r,top),(0,-1.2*r,top+.49*r),.035 if modern else .065)
            rod(k,(0,-1.2*r,top+.49*r),(.267*r,-1.17*r,top+.49*r),.06)
            if j%4==0:
                arch(0,-.703*r,top+.21*r,.3*r,.99*r,.24*r,True,k,dark,.069,.054,8)
                arch(0,-.96*r,z+h*.48,.17*r,.47*r,.12*r,True,k,dark,.066,.055,8)
    dome(x,y,top+1.62*r,.72*r,1.05*r if modern else .55*r,gold if modern else k,12 if modern else 0)

def portal(x,y,w,h):
    slab(stone,x,y,0,w,h,.36)
    for j in range(3):
        slab(cream if j==1 else sand,x,y-.36,h-.74+.21*j,w+.18*j,.18,.13+.08*j)
    for s in [-1,1]:
        slab(sand,x+s*(w/2-.26),y-.36,.18,.22,h-1,.21)
        column(x+s*w*.311,y-.55,.25,h*.52,w*.024,cream,10)
        wheel(x+s*w*.34,y-.38,h*.77,.29,cream,12,sand)
    arch(x,y-.37,.31,w*.52,h*.76,w*.37,True,cream,dark,.42,.21)
    arch(x,y-.44,.31,w*.44,h*.69,w*.31,True,sand,None,.25,.13)
    leaf=min(2.2,w*.38)
    slab(wood,x,y-.44,.31,leaf,h*.42,.14)
    for u in row(leaf,12):slab(wood,x+u,y-.58,.31,leaf/12-.017,h*.42,.035)
    for s in (-1,1):
        for j in range(3):
            slab(metal,x+s*leaf*.25,y-.62,.63+j*h*.156,leaf*.47,.091,.047)
            for u in [-.29,0,.29]:wheel(x+s*leaf*.25+u,y-.69,.68+j*h*.156,.043,gold,8,wood)
        wheel(x+s*.13,y-.64,1.54,.095,gold,12,wood)
    for u in row(w-.86,int((w-.86)/.25)):
        wheel(x+u,y-.53,h-.59,.101,cream,8,sand)
    steps(x,y-.64,w*.65,2)

def yard_wall(a,b,h):
    with edge(a,b):
        w=dist(a,b)
        box(sand,0,0,0,w,.69,h,'lr')
        box(stone,0,0,h,w,.81,.24,'ulr')
        for x in row(w,int(w/4.15)):
            box(stone,x,0,0,.6,.92,h+.28,'u')

def ShirvanshahPalace(rings,holes):
    palace,tomb,mosque,council,arcade,shrine=rings
    for p,h in zip(rings,[10.46,6.9,7.25,7.92,4.42,5.9]):
        shell(p,h,sand,roof=stone)
        for i,w in sides(p):
            band(0,0,h-.33,w,.19,stone)
            if p==palace:
                for x in row(w,int(w/3.5)):
                    arch(x,0,6.23,1.09,2.09,.77,True,stone,dark,.12,.11,10)
                    slab(ash,x,-.05,6.24,.046,1.71,.05)
                    slab(dark,x,0,1.8,.41,.97,.06)
            elif p==arcade:
                for x in row(w,int(w/3.2)):arch(x,0,.12,2.26,3.38,1.38,True,stone,ash,.24,.14,10)
            elif p in [mosque,tomb] and w>4:
                for x in row(w,int(w/3.8)):slab(dark,x,0,4.93,.27,.79,.045)
    with edge(tomb[2],tomb[4]):portal(0,0,6.43,7.78)
    with edge(mosque[3],mosque[4]):portal(0,0,4.88,6.91)
    with edge(palace[1],palace[2]):portal(0,0,5.79,8.25)
    with edge(council[5],council[6]):portal(0,0,5.33,7.83)
    for x,y,z,r,h in [(-31.6,-.61,6.9,4.85,4.77),(-17,-15.16,7.25,4.41,3.75),
                       (6.95,24.7,7.92,5.53,4.49),(21.48,6.52,10.46,6.7,4.79),
                       (27.9,-3.43,10.46,4.08,2.62),(18.2,-9.83,10.46,4.09,2.89)]:
        dome(x,y,z,r,h,stone)
    minaret(-13.37,-9.8,7.25,1.52,11.76)
    lathe(stone,27.3,-36.8,[(5.9,2.39),(6.07,2.53),(9.52,.13)],8)
    for points in [[(-38,-7),(-22,-16)],[(-12,-21),(10,-21),(12,-19)],
                   [(-39,3),(-32,13),(-7,16.6)],[(29,-16),(31,-33),(29,-37)],
                   [(25,-37),(17,-32),(13,-21)]]:
        for a,b in zip(points,points[1:]):yard_wall(a,b,2.16)

def MuhammadMosque(rings,holes):
    # Compact lane wall, arched wooden gate and the squat surviving shaft.
    shell([(-6,-3.7),(5.9,-3.7),(5.9,3.7),(-6,3.7)],5.68,sand,roof=stone)
    minaret(3.72,-2.41,0,1.97,13.46)
    arch(-2,-3.71,.12,1.82,3.51,1.24,True,stone,wood,.31,.23)
    for u in row(1.72,9):
        slab(wood,-2+u,-3.78,.13,.16,3.32-abs(u)*1.18,.04)
    slab(dark,-2,-3.87,.19,.035,2.87,.04)
    steps(-2,-3.87,2.03,1)
    for x in [-4.3,.26]:
        slab(dark,x,-3.71,3.61,.39,.37,.023)
        for u in [-.22,.22]:slab(stone,x+u,-3.7,3.56,.061,.47,.092)
        for z in [3.55,3.98]:slab(stone,x,-3.7,z,.51,.055,.1)
    for j in range(4):
        with frame(0,0,j*pi/2):
            w,d=(12,3.7) if j%2==0 else (7.4,5.99)
            band(0,-d,5.38,w,.23,stone)
            for x in row(w,int(w/.52)):
                lathe(stone,x,.24-d,[(5.68,.32),(6.11,.034)],4)

def JumaMosque(rings,holes):
    p,=rings
    shell(p,8.37,stone,roof=ash)
    for j,w in sides(p):
        slab(sand,0,0,0,w,1.02,.21)
        for z in [1.02,6.97,7.98]:band(0,0,z,w,.35)
        for x in row(w,8):
            if j==2 and abs(x)<3:continue
            arch(x,-.02,2.14,1.17,3.7,.88,k=sand,depth=.31,rim=.12)
            slab(wood,x,-.05,2.14,.08,3.32,.11)
            slab(wood,x,-.05,4.95,1.2,.09,.11)
            slab(cream,x,-.11,1.97,1.62,.17,.35)
        for x in row(w,int(w/.63)):
            slab(cream,x,-.07,7.69,.22,.3,.24)
        if j==2:
            portal(0,-.27,5.75,6.58)
            for s in [-1,1]:
                for u in row(7.45,15):
                    x=6.64*s+u
                    slab(stone,x,-.37,1.21,.18,.58,.32)
                    wheel(x,-.74,1.55,.16,cream,8,sand)
                slab(cream,6.64*s,-.35,1.76,7.48,.19,.43)
    lathe(sand,0,0,[(8.37,5.07),(8.81,5.12),(9.14,4.98)],32)
    dome(0,0,9.14,4.97,3.18,ash)
    minaret(8.52,7.39,8.37,1.48,8.82)

def SabunchuStation(rings,holes):
    # Sabunchu terminus, today's Railway Museum. Its twin domed turrets face the square.
    p,=rings
    shell(p,14.17,cream)
    returns(p,14.17,[1,2],pitch=3.32)
    for i,w in sides(p,[0,3,4]):
        for z in [.31,4.73,9.08,13.66]:band(0,0,z,w,.49)
        for x in row(w,9)[3:8] if i==1 else row(w,9)[1:6]:
            pane(x,0,1.42,1.37,2.51,glass,stone)
            pane(x,0,5.57,1.35,2.65,sky,cream)
            arch(x,0,9.54,1.34,3.02,.85,True,cream,glass,.26,.122,12)
            slab(cream,x,-.03,9.55,.067,2.67,.17)
            slab(light,x,-.04,11.63,1.39,.09,.15)
            for u in [-.97,.97]:slab(stone,x+u,0,4.99,.15,8.36,.18)
    for s in [-1,1]:
        x=s*5.96
        y=-6.56 if s<0 else -6.31
        box(stone,x,y,0,4.03,3.36,17.26,'bu')
        arch(x,y-1.68,4.79,1.74,9.23,1.31,True,cream,sky,.36,.21)
        for z in [6.79,8.67,10.56,12.57]:slab(cream,x,y-1.73,z,1.77,.14,.14)
        slab(light,x,y-1.74,4.87,.1,8.06,.12)
        for u in [-1.61,1.61]:column(x+u,y-1.71,1.14,14.32,.244)
        for z in [4.22,14.76,16.52]:band(x,y-1.68,z,4.26,.49)
        for u in row(3.79,5):
            wheel(x+u,y-1.79,15.83,.29,cream,8,sand)
        lathe(stone,x,y,[(17.26,2.01),(17.74,2.13),(18.28,1.92)],12)
        dome(x,y,18.28,1.92,2.48,cream,8)
        for j in range(12):
            a=tau*j/12
            pinnacle(x+1.99*cos(a),y+1.99*sin(a),17.35,.127,.91)
        u=21.45*s
        slab(cream,u,-6.19,0,3.17,15.15,1.27)
        arch(u,-7.49,5.1,1.52,8.38,.89,True,cream,sky)
        for z in [8.58,12.32,14.74]:band(u,-7.49,z,3.47)
        for v in [-1.23,1.23]:pinnacle(u+v,-6.74,15.15,.26,1.81)
    slab(cream,0,-6.47,0,7.88,14.01,.87)
    for x in [-2.46,0,2.46]:
        arch(x,-7.35,5.19,1.86,6.73,1.22,True,cream,glass,.26,.14)
        fan(x,-7.46,10.71,.93,1.21)
        slab(wood,x,-7.43,5.23,.102,5.45,.12)
        door(x,-7.35,.45,1.98,3.23)
    for x in row(7.69,4):column(x,-7.67,.45,4.06,.17)
    band(0,-7.27,4.33,7.84,.81)
    balustrade(0,-7.73,4.72,7.87,24)
    box(stone,0,-7.37,0,7.94,1.41,.45)
    steps(0,-8.07,7.94,3)
    band(0,-7.25,12.77,7.95,.47)
    for x in row(7.66,13):slab(stone,x,-7.24,12.31,.27,.48,.31)

def StationHall(rings,holes):
    p,=rings
    shell(p,11.45,stone,holes)
    returns(p,11.45,[0,1,2,3],floors=2,pitch=5.4)
    # Northwest section of the long station relation. The old Tiflis front faces the square.
    with edge(p[0],p[1]):
        w=dist(p[0],p[1])
        slab(cream,0,0,.05,w,11.31,.19)
        for z in [.27,4.23,9.38,11.09]:band(0,-.18,z,w,.47)
        for u in row(w,24):
            if abs(u)<9 or abs(u)>27:continue
            arch(u,-.2,.79,1.15,2.93,k=sand,rim=.12,n=10)
            arch(u,-.2,5.32,1.28,3.05,k=sand,rim=.12,n=10)
            slab(wood,u,-.23,5.36,.09,2.68,.12)
        for x,wid in [(-31.2,8.93),(0,18.66),(31.19,8.93)]:
            slab(stone,x,0,0,wid,13.64,1.17)
            for z in [4.27,9.61,12.97]:band(x,-1.17,z,wid,.49)
            for u in row(wid,round(wid/.85)):
                pinnacle(x+u,-.87,13.64,.31,.85)
            for s in [-1,1]:
                u=x+s*(wid/2-1.62)
                arch(u,-1.21,.37,1.95,7.64,1.29,True,cream,glass,.32,.19)
                for a in [-.54,.54]:arch(u+a,-1.22,10.12,.67,1.72,k=cream,rim=.09,n=8)
                if x==0:door(u,-1.32,.31,1.79,3.43)
                else:slab(cream,u,-1.27,4.37,2.48,.39,.41)
        wheel(0,-1.3,7.78,1.85,cream,32,glass)
        for x in [-3.12,0,3.12]:
            arch(x,-1.23,.31,2.28,4.51,1.37,True,cream,dark,.43,.17)
            door(x,-1.34,.3,1.92,3.01)
        steps(0,-1.42,16.36,2)
        band(0,-1.18,10.63,8.02,.5)
        for u in row(52.5,46):pinnacle(u,-.17,11.48,.21,.58)
    with edge(p[1],p[4]):
        w=dist(p[1],p[4])
        for x in row(w,24):
            for j in range(3):
                pane(x,0,1.12+j*2.97,2.51,2.92,sky if j%2 else glass,metal,False)
                slab(metal,x-1.27,-.05,1.09,.08,8.96,.14)
            for z in [4.05,7.02,9.98]:slab(metal,x,-.06,z,2.59,.074,.11)
        for x in row(w,12):
            box(cream,x,-1.05,0,.78,1.24,10.36,'u')
            for z in [.46,6.49,9.71]:band(x,-1.68,z,1.05,.26)
        for x in row(w,12)[1:4]:
            x+=w/24
            for s in [-1,1]:door(x+s*1.01,-.19,.75,1.88,3.08)
        for x in row(w,12)[:5]:
            box(stone,x,-1.12,0,1.22,1.83,.87,'u')
        box(cream,0,-1.19,10.29,w,2.44,1.23)
        band(0,-2.42,11.19,w,.44)
        box(stone,-18.03,-1.04,0,16.39,2.07,.75)
        steps(-18.03,-2.07,16.39,5)
    # The mapped ten-storey office portion (building:part 249192721).
    x,y=47.42,-16.42
    box(cream,x,y,11.45,28.5,16.2,23.26,'u')
    for j in range(4):
        w,d=(28.5,16.2) if j%2==0 else (16.2,28.5)
        with frame(x,y,j*pi/2):
            for z in range(12,33,3):
                slab(slate,0,-d/2,z,w-1,1.93,.11)
                for u in row(w-1,round(w/2.51)):
                    slab(sky,u,-d/2-.12,z+.09,2.07,1.74,.066)
            band(0,-d/2,34.42,w,.42)

def TazaPirMosque(rings,holes):
    p,=rings
    shell(p,12.12,stone,roof=cream)
    for i,w in sides(p):
        band(0,0,.62,w,.39)
        band(0,0,11.84,w,.42)
        if i!=0:
            for x in row(w,6):
                arch(x,0,1.49,2.63,6.59,1.93,True,cream,glass,.31,.26)
                for u in [-.58,0,.58]:slab(wood,x+u,-.07,1.49,.071,5,.14)
                for z in [3.32,5.7]:slab(wood,x,-.08,z,2.61,.11,.13)
                wheel(x,-.17,9.7,.74,cream,16,glass)
                slab(cream,x-2.19,0,.97,.35,10.83,.33)
        else:
            portal(0,-.13,8.17,15.68)
            arch(0,-.62,6.88,2.24,2.36,1.44,True,gold,glass,.13,.087)
            fan(0,-.72,7.62,1.12,1.44)
            for s in [-1,1]:
                for j in range(3):
                    wheel(s*3.07,-.5,2.96+j*2.65,.22,gold,12,cream)
            for s in (-1,1):
                x=s*6.09
                arch(x,-.05,.71,3.46,9.13,2.41,True,cream,dark,.73,.26)
                arch(x,-.13,1.13,2.13,6.95,1.48,True,sand,glass,.35,.23)
                slab(stone,x,-.36,0,2.95,4.17,.74)
                arch(x,-1.13,1.16,1.97,2.67,1.31,True,cream,tile,.12,.11)
                column(s*8.48,-.48,0,11.5,.39)
                slab(stone,s*11.33,0,.02,4.92,12.29,.72)
                for z in [2.71,6.65,9.47]:arch(s*11.33,-.73,z,.47,.96,.37,True,sand,glass,.12,.085,8)
                pinnacle(s*3.89,-.54,15.68,.33,2.13)
                rose(s*3.14,-.79,12.21,.49,6)
            for x in row(7.61,13):arch(x,-.62,13.39,.38,.92,.29,True,cream,sand,.13,.064,8)
            band(0,-.66,14.57,8.4,.26)
            for s in [-1,1]:steps(s*6.18,-.68,3.79,4)
    for s in [-1,1]:
        minaret(s*10.71,-11.92,12.12,1.94,14.52,True)
    lathe(cream,0,0,[(12.12,11.41),(12.59,11.82),(12.97,11.34),(15.51,11.14),(15.86,11.46)],48)
    for j in range(32):
        with frame(0,0,tau*j/32):
            arch(0,-11.32,13,1.21,2.13,.86,True,cream,glass,.15,.12,10)
    dome(0,0,15.86,11.45,7.24,'e7c778',24)
    for x in [-10.54,10.54]:
        for y in [-5.96,6.68]:
            dome(x,y,12.12,2.53,1.72,cream)

if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    (root/'target').mkdir(exist_ok=True)
    mats=finishes()
    chosen=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    data=survey()
    for name in chosen or data:
        reset()
        globals()[name](*data[name][1:])
        m.save(name,mats)
    manifest()
