"""Seafront landmarks. All subassemblies are baked into the one mesh for each site."""
from mesh import *

def tower(m):
    # Lower box girder, flared steel legs and the two open jump galleries.
    m.box(concrete,0,0,0,11.4,11.4,.37)
    for i in range(6):
        for j in range(6):
            for a in range(4):
                m.turned(0,0,a*pi/2,m.box,[stone,shell,stone][(i+j)%3],(j-2.5)*1.71,-5.15,.38+i*.73,1.697,.19,.717)
    m.box(shell,0,0,4.74,10.78,10.78,.32)
    m.box(dark,0,-5.285,.38,2.26,.12,3.03)
    for s in sides:m.box(brass,s*.52,-5.37,1.24,.057,.093,1.01)
    m.box(brass,0,-5.285,3.49,2.43,.09,.12)
    levels=[(5,4.79),(10,4.55),(18,4.08),(27,3.73),(37,3.26),(46,2.96),(49,2.83),
            (52,2.73),(59,2.33),(65,1.91),(69,1.71),(73.3,.44)]
    for a in range(4):
        def truss():
            for i,((z,r),(h,d)) in enumerate(zip(levels,levels[1:])):
                m.rod(iron,(-r,-r,z),(-d,-d,h),.16 if i<7 else .114,8)
                m.beam(zinc,(-r,-r,z),(r,-r,z),.108,.155)
                for s in sides:
                    m.rod(zinc,(s*r,-r,z),(-s*d,-d,h),.078 if i<7 else .059,6)
                    m.rod(iron,(s*r,-r,z),(0,-d,h),.051,6)
                m.box(iron,-r,-r,z-.18,.384,.38,.47)
                if i<7:m.box(steel,-r,-r-.196,z-.12,.27,.041,.334)
        m.turned(0,0,a*pi/2,truss)
    for z,r in [(10,4.56),(27,3.8),(46,5.27),(49,5.27),(52,3.02),(69,2.72)]:
        m.box(iron,0,0,z-.24,r*2,r*2,.24)
        for a in range(4):
            def gallery():
                h=2.12 if z in (46,49) else 1.04
                n=24 if h>2 else 7
                for i in range(n):
                    m.rod(zinc,(-r+2*r*i/n,-r,z),(-r+2*r*i/n,-r,z+h),.032,5)
                for t in [.16,.59,1]:m.beam(steel,(-r,-r,z+t*h),(r,-r,z+t*h),.056,.061)
                if h>2:
                    for i in range(16):m.box(bulb,(i-7.5)*.641,-r-.048,z-.14,.483,.069,.073)
            m.turned(0,0,a*pi/2,gallery)
    # Switchback stair with a daylight gap through the centre of the frame.
    for i in range(24):
        z=5+i*8/3
        def flight():
            m.box(iron,0,-1.24,z,2.04,.68,.113)
            for j in range(12):
                m.box(zinc,-.51,-1.03+j*.177,z+j*2/9,.884,.182,.075)
            for x in (-.96,-.07):m.beam(iron,(x,-1.13,z),(x,1.13,z+8/3),.06,.12)
            m.rod(steel,(-.96,-1.13,z+.92),(-.96,1.13,z+8/3+.92),.045,6)
            for j in range(4):
                m.rod(zinc,(-.96,-1.13+j*.73,z+j*.87),(-.96,-1.13+j*.73,z+j*.87+.94),.024,5)
        m.turned(0,0,pi*(i%2),flight)
    m.drum(iron,0,0,69,.139,5.63)
    for i,k in enumerate((bulb,signal,bulb)):
        m.drum(k,0,0,73.53+i*.5,.187,.315,12)
    m.drum(signal,0,0,74.835,.104,.165,12)

def mugham(m):
    # The two bowls of the tar face south and north. The street side has copper tiles
    # and irregular strips of turquoise glazing. A glazed gallery runs along the park.
    copper=['1a9563d','1ae6049','1b1634b','1ac5b42']
    def bowl(x,y,w,d,h,n,rows):
        def pt(i,j,offset=0):
            t=j/rows
            a=tau*i/n
            b=1+.036*sin(pi*t)-.108*t**3
            return x+(w*b+offset)*cos(a),y+(d*b+offset)*sin(a),.49+h*t
        for i in range(n):
            for j in range(rows):
                angle=tau*(i+.5)/n
                panel=copper[(i//3+j*7)%4]
                if (sin(angle)<-.34 and j<rows-1) or (j in [1,3,5,6] and (i*3//13+j*7)%6<3):
                    panel=[sea,'2266c79','2347888'][(i//3+j)%3]
                a,b,c,d1=pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)
                m.face(panel,a,b,c,d1)
                m.rod(iron,a,d1,.044,5,cap=False)
                m.rod(iron,a,b,.043,5,cap=False)
            m.rod(brass,pt(i,rows),pt(i+1,rows),.113,7)
            # Alternating flutes stand proud along the entrance curve.
            if sin(tau*i/n)<-.32 and i%2==0:
                m.line(oak,[pt(i,j,.285) for j in range(rows+1)],.159,8)
                for j in (1,rows-1):
                    m.rod(brass,pt(i,j),pt(i,j,.31),.106,8)
        m.face(zinc,*[pt(i,rows) for i in range(n)])
        m.loft(ash,[circle(x,y,0,w,n,d),circle(x,y,.49,w,n,d)])
        m.loft(zinc,[circle(x,y,h+.49,w*.71,n,d*.71),circle(x,y,h+1.48,w*.55,n,d*.55),
                      circle(x,y,h+1.79,w*.18,n,d*.18)])
    bowl(-11.92,.9,26.8,20.83,16.52,68,8)
    bowl(25.62,4.96,13.54,10.49,14.36,40,7)
    # Carved wooden throat and a glass shoulder extending towards the canal.
    m.box(wood,14,4,0,18,18,13.1)
    for i in range(18):
        x=7+i*.81
        m.box(oak,x,13.07,0,.17,.26,13.25)
    m.box(glass,16,-13.4,0,20.3,16.0,11.87)
    for j in range(4):
        def wall():
            w,d=(20.35,16.08) if j%2==0 else (16.08,20.35)
            for i in range(12):
                x=w*(i/12-.5)
                m.box(zinc,x,-d/2,0,.102,.143,12)
                for l in range(4):
                    m.box([sea,glass,'2296976'][(i+l//3)%3],x+w/24,-d/2,.1+2.93*l,w/12-.085,.062,2.81)
            for l in range(5):m.box(iron,0,-d/2-.052,l*2.93,w,.12,.12)
        m.turned(16,-13.4,j*pi/2,wall)
    m.box(white,16,-13.4,11.85,21.13,16.45,.4)
    m.box(oak,16,-22.93,3.57,20.8,3.29,.37)
    for x in (7,12,17,22,25):
        m.drum(steel,x,-23.8,0,.138,3.59,12)
        m.rod(zinc,(x,-24.45,3.97),(x,-21.5,6.08),.053)
    for x in (13,15.1,17.2,19.3):
        m.box(dark,x,-21.52,0,2,.097,3)
        for s in sides:m.box(brass,x+s*.14,-21.595,.78,.048,.09,1.3)

places={'ParachuteTower':tower,'MughamCentre':mugham}

def oval(m,k,x,y,z,w,d,h,n=10,rings=6):
    m.loft(k,[circle(x,y,z+h*sin(a),w*cos(a),n,d*cos(a)) for a in
              [-1.52+3.04*i/rings for i in range(rings+1)]])

def carousel(m):
    m.drum(stone,0,0,0,9,.22,72)
    m.drum(cream,0,0,.22,8.83,.16,72)
    m.drum(wood,0,0,.38,7.45,.33,72)
    m.drum(brass,0,0,.71,7.48,.053,72)
    m.drum(red,0,0,.763,1.74,3.52,24)
    m.drum(oak,0,0,4.21,7.6,.21,72)
    m.profile(cream,0,0,[(4.61,8.19),(4.95,8.22),(5.41,8.92),(5.59,9),
                           (5.73,8.88),(6.22,6.75),(7.09,3.57),(8.32,.36)],72)
    m.drum(brass,0,0,5.45,8.98,.079,72)
    m.profile(brass,0,0,[(8.32,.37),(8.41,.24),(8.57,.21),(8.68,.045)],12)
    def horse(i):
        k=[cream,oak,'0ce9a6b'][i%3]
        m.drum(brass,0,0,.76,.045,3.47,8)
        h=1.72+.18*cos(i*2.13)
        oval(m,k,0,0,h,.538,.183,.212)
        m.rod(k,(.31,0,h),(.513,0,h+.439),.184,9,.103)
        oval(m,k,.575,0,h+.443,.184,.085,.118,8,4)
        m.rod(wood,(.68,0,h+.43),(.786,0,h+.32),.074,7,.061)
        for s in sides:
            m.rod(k,(.49,.05*s,h+.514),(.483,.082*s,h+.662),.049,6,.011)
            m.line(k,[(.314,s*.106,h),(.571,s*.117,h-.219),(.489,s*.108,h-.468)],.057,7)
            m.line(k,[(-.366,s*.099,h),(-.485,s*.091,h-.32),(-.702,s*.091,h-.49)],.067,7)
        m.line(wood,[(-.457,0,h+.087),(-.642,0,h+.04),(-.791,0,h-.197)],.073,7)
        oval(m,red if i%2 else navy,0,0,h+.146,.224,.195,.081,8,4)
    def bay(i):
        w=8.51*sin(pi/12)
        y=-8.51*cos(pi/12)
        m.drum(cream,-w,y,.38,.139,4.21,12)
        m.drum(brass,-w,y,.38,.196,.32,12)
        m.drum(brass,-w,y,3.48,.185,.24,12)
        m.drum(brass,-w,y,5.59,.062,.53,8)
        oval(m,bulb,-w,y,6.136,.128,.128,.185,8,4)
        def arch(j):
            a=pi*j/12
            return -w*cos(a),y,3.46+1.13*sin(a)
        for j in range(12):
            x,_,z=arch(j)
            u,_,v=arch(j+1)
            m.face(cream,(x,y,z),(u,y,v),(u,y,5.06),(x,y,5.06))
            m.rod(brass,arch(j),arch(j+1),.066,6)
            m.rod(bulb,(x,y-.073,z),(u,y-.073,v),.027,5)
        for j in range(4):
            x=-w+j*w*.5
            m.face(cream,(x,y-.54,5.59),(x+w*.5,y-.54,5.59),(x+w*.25,y-.54,5.92))
            m.rod(brass,(x,y-.45,5.595),(x+w*.25,y-.54,5.92),.027,5)
        # Enamel shields in alternating colours, lit rims, gilded centre studs.
        x=-w
        for k,r,d in [(brass,.65,.16),(navy if i%2 else red,.562,.187)]:
            m.face(k,(x,y-d,3.5),(x+r,y-d,4.54),(x,y-d,5.28),(x-r,y-d,4.54))
        m.rod(bulb,(x,y-.185,4.55),(x,y-.214,4.55),.128,8)
        for j in range(6):
            x=(j-3)*w/3
            m.rod(brass,(x,y-.035,.38),(x,y-.035,1.29),.02,5)
        m.rod(brass,(-w,y-.035,1.29),(w,y-.035,1.29),.044)
        m.rod(cream,(0,y-.43,5.61),(0,-.18,8.32),.052,6)
    for i in range(12):
        a=i*pi/6
        m.turned(0,0,a,bay,i)
        m.turned(6.16*sin(a),-6.16*cos(a),a,horse,i)

def venice(m):
    import placement as osm
    cx,cy=osm.centre(356483868)
    def path(key):
        return [(x-cx,y-cy) for x,y in osm.points(key)]
    relation=next(e for e in osm.entries if e['type']=='relation' and e['id']==5320705)
    for member in relation['members']:
        p=path(member['ref'])
        # Offset each side of a continuous coping along the bisector to close each bend.
        e=[Vector((b[0]-a[0],b[1]-a[1])).normalized() for a,b in zip(p,p[1:])]
        rings=[]
        for i,(x,y) in enumerate(p[:-1]):
            n=(e[i-1]+e[i]).normalized()
            d=Vector((-n.y,n.x))/max(.5,n.dot(e[i]))
            rings.append([(x+d.x*t,y+d.y*t,z) for t,z in [(-.15,-1.35),(.15,-1.35),(.15,.13),(.205,.13),(.205,.255),(-.205,.255),(-.205,.13),(-.15,.13)]])
        for a,b in zip(rings,rings[1:]+rings[:1]):
            for k in range(len(a)):
                m.face(shell if 3<=k<=6 else concrete,a[k-1],a[k],b[k],b[k-1])
    def crossing(length,stonework):
        r=length/2
        if not stonework:
            def p(u,y,lift=0):return (r*u,y,.14+.77*(1-u*u)+lift)
            for i in range(18):
                a,b=i/9-1,(i+1)/9-1
                m.beam(wood,p(a,0),p(b,0),2.36,.24)
                for s in sides:
                    y=s*1.074
                    m.rod(iron,p(a,y),p(a,y,1.13),.038,6)
                    for z in (.33,1.13):m.rod(iron,p(a,y,z),p(b,y,z),.045,6)
                    m.rod(iron,p(a,y,.33),p(b,y,1.13),.028,5)
            for s in sides:m.rod(iron,p(1,s*1.074),p(1,s*1.074,1.13),.038,6)
            return
        # Clear semicircular intrados. Stairs at both ends meet the raised stone walk.
        count=2 if r>8 else 1
        run=min(4.16,r*.42)
        span=r-run
        top=3.42 if count==2 else 1.97
        radius=span/count*.80
        spring=top-radius-.82
        for i in range(count):
            x=span*((2*i+1)/count-1)
            for s in sides:
                m.box(stone,x+s*(span/count+radius)/2,0,-.8,span/count-radius,3.46,top+.8)
            def arch(a,y,d=0):return (x+(radius+d)*cos(a),y,spring+(radius+d)*sin(a))
            for j in range(18):
                a,b=j*pi/18,(j+1)*pi/18
                m.face(concrete,arch(b,-1.73),arch(b,1.73),arch(a,1.73),arch(a,-1.73))
                for s in sides:
                    y=1.73*s
                    p,q=arch(a,y),arch(b,y)
                    m.face(shell,*[q,p,(p[0],y,top),(q[0],y,top)][::-s])
                    m.face(stone,*[arch(a,y+s*.02),arch(a,y+s*.02,.19),arch(b,y+s*.02,.19),arch(b,y+s*.02)][::-s])
        m.box(cream,0,0,top,2*span,3.64,.144)
        for s in sides:
            for i in range(14):
                m.box(shell if i%2 else stone,s*(span+run*(i+.5)/14),0,-.65,run/14,3.37,
                      .65+(top+.144)*(14-i)/14)
            y=1.69*s
            m.line(zinc,[(-r,y,1.04),(-span,y,top+1.14),(span,y,top+1.14),(r,y,1.04)],.054)
            for i in range(13):
                x=r*(i/6-1)
                z=top*min(1,(r-abs(x))/run)
                m.rod(steel,(x,y,z),(x,y,z+1.12),.037,6)
            for i in range(1,6):
                z=top*i/6
                if z<spring+radius+.24:continue
                m.box(concrete,0,y+s*.049,z,2*span,.032,.035)
    for key in [360220228,360220246,360220251,360220256,626031455,626031456,626036777,626037182]:
        (x,y),(u,v)=path(key)
        m.turned((x+u)/2,(y+v)/2,atan2(v-y,u-x),crossing,hypot(u-x,v-y),
                 key in (360220228,360220256,626036777))

places.update(Carousel=carousel,LittleVenice=venice)

def yacht(m):
    import placement as osm
    cx,cy=osm.centre(299177305)
    plan=[(x-cx,y-cy) for x,y in osm.points(299177306)[:-1]][::-1]
    # The pier foot is at citygen's seabed (-33 m). The bay is at -29 m.
    for j in range(12):
        a=tau*j/12
        m.drum(concrete,12*cos(a),12*sin(a),0,.57,5.09,12)
        m.drum(iron,12*cos(a),12*sin(a),4.31,.64,.32,12)
    for x,y in plan[:13]:m.drum(ash,x,y,0,.54,5.25,12)
    def slab(k,z,t):
        m.loft(k,[[(x,y,h) for x,y in plan] for h in (z,z+t)])
    slab(concrete,4.93,.47)
    slab(white,8.69,.38)
    slab(white,12.28,.49)
    slab(zinc,12.77,.091)
    for i,(x,y) in enumerate(plan):
        u,v=plan[i-1]
        length=hypot(u-x,v-y)
        n=max(1,round(length/2.32))
        for j in range(n):
            a,b=u+(x-u)*j/n,v+(y-v)*j/n
            c,d=u+(x-u)*(j+1)/n,v+(y-v)*(j+1)/n
            m.drum(white,a,b,5.4,.147,6.92,10)
            for z in [5.4,9.07]:
                m.face([glass,sea,'2265b70'][(j+i)%3],(a,b,z),(c,d,z),(c,d,z+3.22),(a,b,z+3.22))
                m.rod(steel,(a,b,z+2.5),(c,d,z+2.5),.05,6)
            m.rod(white,(a,b,12.83),(a,b,13.8),.042,6)
            for z in (13.34,13.83):m.rod(steel,(a,b,z),(c,d,z),.044,6)
    # White circular decks around the glazed rotunda, lookout and a signal mast.
    m.drum(concrete,0,0,4.96,15.07,.44,48)
    for i in range(3):
        z=5.4+3.62*i
        r=13.78 if i<2 else 8.63
        m.drum(glass if i==0 else sea,0,0,z,r,3.25,48)
        m.drum(white,0,0,z+3.25,r+1.19,.37,48)
        for j in range(32):
            a=j*tau/32
            x,y=r*cos(a),r*sin(a)
            m.drum(white,x,y,z,.097,3.25,8)
            if j%4==0:m.drum(steel,x*1.07,y*1.07,z,.11,3.25,10)
        m.drum(iron,0,0,z+2.74,r+.053,.108,48)
    m.drum(steel,0,0,16.26,3.72,1.1,32)
    m.drum(white,0,0,17.36,4.02,.25,32)
    m.drum(zinc,0,0,17.61,.11,6.74,12,.055)
    for z in (19,21.21,23.43):m.box(white,0,0,z,3.55,.11,.085)
    for s in sides:m.rod(iron,(s*4.3,0,16.26),(0,0,23.49),.032)
    m.drum(signal,0,0,24.35,.095,.2,10)

def vault(m,x,y,width,length,h,rise,upper=False):
    # Local Y runs uphill. Open lower portion on the track side.
    n=24
    l=14
    def arc(i,j):
        a=pi*i/n
        return x+width*.5*cos(a),y+length*(j/l-.5),h+rise*sin(a)
    for j in range(l):
        for i in range(n):
            a,b,c,d=arc(i,j),arc(i+1,j),arc(i+1,j+1),arc(i,j+1)
            m.face(white if i%6 else steel,d,c,b,a)
            m.rod(zinc,a,b,.063,6,cap=False)
            if i%3==0:m.rod(steel,a,d,.092,6,cap=False)
        for s in sides:
            xx=x+s*width/2
            u=y+length*(j/l-.5)
            v=u+length/l
            m.face([glass,sea,ice][j%3],*[(xx,u,.28),(xx,v,.28),(xx,v,h),(xx,u,h)][::s])
            m.drum(iron,xx,u,.28,.071,h-.28,8)
            m.beam(zinc,(xx,u,.62*h),(xx,v,.62*h),.128,.106)
    for s in sides:
        j=l if s==1 else 0
        yy=y+s*length/2
        m.line(white,[arc(i,j) for i in range(n+1)],.19,10)
        for i in range(n):
            a,b=arc(i,j),arc(i+1,j)
            m.face(ice if i%4 else sea,*[(x,yy,h),a,b][::-s])
            if i%3==0 and i:m.rod(iron,(a[0],yy,h),a,.065,6)
        for i in range(10):
            xx=x+width*(i/10-.5)
            t=width/10
            bottom=4.45 if 3<=i<=6 and (s==1)!=upper else .28
            m.face(ice if i%4 else sea,*[(xx,yy,bottom),(xx+t,yy,bottom),(xx+t,yy,h),(xx,yy,h)][::-s])
            m.box(iron,xx,yy,bottom,.102,.19,h-bottom)
        for z in [4.45,h]:m.box(iron,x,yy,z,width,.21,.129)
        for i in range(0,n,3):
            a,b=arc(i,j),arc(i+3,j)
            m.rod(steel,(a[0],yy+s*.122,h),b,.037,6)
            m.rod(steel,(b[0],yy+s*.122,h),a,.037,6)

def lower(m):
    m.box(concrete,0,0,0,15.16,25.64,.28)
    vault(m,0,0,15.06,25.51,6.64,5.6)
    for s in sides:
        m.box(shell,s*7.48,0,.28,.41,25.57,.55)
        m.box(steel,s*3.04,-12.85,.28,.17,.43,4.23)
        for j in range(14):
            m.box(stone,s*4.29,12.47-.57*j,.28,3.91,.57,.176*(14-j))
        m.rod(zinc,(s*2.25,12.66,3.66),(s*2.25,4.7,1.42),.061)
    for j in range(4):
        x=(j-1.5)*1.447
        m.box(dark,x,-12.89,.28,1.4,.165,3.31)
        m.box(steel,x,-13,1.09,.064,.096,1.29)
    m.box(white,0,-13.54,3.65,7.15,1.83,.23)
    for x in (-3,0,3):m.rod(zinc,(x,-14.33,3.86),(x,-12.85,5.88),.038)

places.update(YachtClub=yacht,FunicularLower=lower)

def upper(m):
    # Narrow track throat below the saddle-shaped roof on the hilltop.
    vault(m,3.56,-12.47,7.40,26.2,4.74,2.13,True)
    m.box(stone,3.56,-12.47,0,7.62,26.2,.35)
    def shellpoint(i,j):
        t=i/36
        f=j/10
        x=-20+49*t
        return (x,-1.7+f*16.1+3.32*(2*t-1)**2,
                5.41+5.83*abs(2*t-1)**2.14+1.03*sin(pi*f)-.93*f)
    for i in range(36):
        for j in range(10):
            a,b,c,d=shellpoint(i,j),shellpoint(i+1,j),shellpoint(i+1,j+1),shellpoint(i,j+1)
            m.face(steel if (i+j)%4 else zinc,a,b,c,d)
            m.rod(iron,a,c,.054,5,cap=False)
            m.rod(white,a,d,.053,6,cap=False)
            m.rod(white,a,b,.053,6,cap=False)
        for j in (0,10):m.rod(white,shellpoint(i,j),shellpoint(i+1,j),.196,10)
    for i in (0,36):m.line(white,[shellpoint(i,j) for j in range(11)],.194,10)
    outline=[(i,1) for i in range(3,34)]+[(33,j) for j in range(2,10)]
    outline+=[(i,9) for i in range(32,2,-1)]+[(3,j) for j in range(8,1,-1)]
    for idx,p in enumerate(outline):
        a,b=shellpoint(*outline[idx-1]),shellpoint(*p)
        if p[1]==1 and 0<a[0]<7.6:continue
        u,v=(*a[:2],.32),(*b[:2],.32)
        m.face([glass,sea,glass,'2345962'][idx%4],u,v,b,a)
        m.rod(iron,u,a,.069,6)
        m.rod(zinc,(*a[:2],3.5),(*b[:2],3.5),.054,6)
        m.beam(shell,(*a[:2],.16),(*b[:2],.16),.53,.32)
    for x in (-17,25):
        for y in (3.6,13.1):
            m.rod(white,(x*.60,y,0),(x,y,9.52),.178,12)
    for i in range(4):
        x=-1.72+i*1.43
        m.box(dark,x,12.97,.0,1.38,.423,3.56)
        m.box(zinc,x,13.22,1,.046,.126,1.38)

def car(m):
    blue='10185bb'
    m.box(iron,0,0,.328,2.17,9.33,.32)
    for y in [-3.46,3.46]:
        m.rod(iron,(-.825,y,.32),(.825,y,.32),.102,12)
        for s in sides:
            for x,r,k in [(.718,.32,iron),(.765,.257,zinc),(.799,.12,iron)]:
                m.rod(k,(s*(x-.059),y,.32),(s*(x+.05),y,.32),r,20)
    # Reflective windscreen, raked corners, wipers and ventilation hatches.
    m.loft(iron,[rect(0,0,.47,2.43,9.69),rect(0,0,.84,2.59,9.85),rect(0,0,1.39,2.59,9.85)])
    m.loft(dark,[rect(0,0,1.39,2.59,9.85),rect(0,0,3.51,2.51,9.73)])
    m.loft(zinc,[rect(0,0,3.51,2.6,9.81),rect(0,0,3.63,2.44,9.77)])
    for s in sides:
        for t in sides:
            m.beam(blue,(s*1.263,t*4.912,.69),(s*1.244,t*4.86,3.53),.107,.112)
            m.rod(iron,(s*.811,t*4.92,.816),(s*.811,t*5.036,.816),.154,16)
            m.rod(bulb,(s*.811,t*5.037,.816),(s*.811,t*5.068,.816),.101,16)
        m.box(glass,0,s*4.929,1.53,2.34,.033,1.94)
        for z in (1.79,2.38,3.25):m.box('2385967',0,s*4.948,z,2.34,.013,.048)
        m.rod(iron,(.42,s*4.97,3.51),(-.315,s*4.972,2.58),.019)
        m.rod(iron,(-.553,s*4.98,2.172),(-.12,s*4.98,3.01),.031)
        m.box(blue,s*1.301,0,.604,.045,9.714,.51)
        m.box(blue,s*1.297,0,3.42,.048,9.74,.139)
        for j in range(8):
            y=(j-3.5)*1.194
            m.box(glass if j%3 else '22a5368',s*1.298,y,1.38,.049,1.126,1.98)
            m.box(iron,s*1.312,y+.586,1.13,.062,.058,2.32)
            if j in [1,2,5,6]:
                m.box(zinc,s*1.348,y,.701,.047,1.16,.515)
                m.box(steel,s*1.352,y+.43,1.53,.06,.04,.48)
    for y in (-3.68,-1.21,1.21,3.68):
        m.box(iron,0,y,3.63,1.88,1.66,.091)
        m.box(ice,0,y,3.721,1.76,1.54,.026)
        for s in sides:m.box(steel,s*.908,y,3.715,.042,1.678,.056)

places.update(FunicularUpper=upper,FunicularCar=car)

def track(m):
    # Railheads and the car contact patches share the zero plane. Ten metres along Y.
    for j in range(16):
        y=(j-7.5)*.625
        m.box(concrete if j%3 else ash,0,y,-.328,2.49,.209,.159)
        for s in sides:
            x=s*.718
            m.box(iron,x,y,-.169,.329,.185,.042)
            for t in sides:
                m.drum(rust,x+t*.123,y,-.127,.032,.044,6)
                m.box(zinc,x+t*.089,y,-.104,.064,.046,.03)
    for s in sides:
        x=s*.718
        for w,h,z,k in [(.172,.033,-.127,rust),(.04,.052,-.094,iron),(.081,.042,-.042,steel)]:
            m.box(k,x,0,z,w,10,h)
        m.rod(iron,(s*.126,-5,-.062),(s*.126,5,-.062),.023,8,cap=False)
        m.box(stone,s*1.427,0,-.328,.32,10,.223)
    for y in (-3.75,-1.25,1.25,3.75):
        m.rod(iron,(-.24,y,-.173),(.24,y,-.173),.041)
        for s in sides:m.rod(zinc,(s*.081,y,-.173),(s*.171,y,-.173),.087,12)

def port(m):
    # Street is +Y, long glass departure hall faces the bay.
    m.box(ash,0,0,0,81,38,.77)
    m.box(dark,0,0,.77,79.2,35,13.4)
    for s in sides:
        def front():
            for i in range(28):
                x=(i-13.5)*2.78
                for j in range(4):
                    z=.83+3.28*j
                    m.box([sea,'2265268',glass,'2356375'][(i//3+j)%4],x,-17.56,z,2.684,.12,3.14)
                    m.box(steel,x+1.375,-17.663,z,.088,.21,3.28)
                    m.box(iron,x,-17.69,z+2.53,2.78,.164,.106)
                if i%4==0:
                    # Tall blade wall with a sloping soffit.
                    xx=x-1.35
                    m.loft(shell,[[(xx+t,-20.64,2.56),(xx+t,-17.59,.8),(xx+t,-17.59,14.24),
                                   (xx+t,-20.64,14.24)] for t in (-.47,.47)])
                    m.box(white,xx,-20.72,2.56,.992,.18,11.67)
            for z in (4.01,7.28,10.56):m.box(iron,0,-17.74,z,78.11,.256,.205)
            for j in range(3):
                x=(j-1)*11.12
                m.box(cream,x,-19.53,4.12,9.76,4.06,.42)
                for i in range(4):
                    u=x+(i-1.5)*1.56
                    m.box(dark,u,-17.92,.77,1.486,.174,3.26)
                    m.box(steel,u+.13,-18.061,1.55,.066,.128,1.32)
            for j in range(5):m.box(concrete,0,-19.28-j*.362,0,32+j*.38,.37,.77-j*.154)
        m.turned(0,0,pi if s==1 else 0,front)
        def end():
            m.box(stone,0,-39.66,.78,34.7,.73,11.18)
            for j in range(3):
                for i in range(15):
                    x=(i-7)*2.19
                    m.box(glass,x,-40.075,2+j*3.41,2.03,.126,1.98)
                    m.box(shell,x,-40.24,3.14+j*3.41,2.12,.31,.147)
                    m.box(cream,x+1.05,-40.21,1.75+j*3.41,.146,.34,2.5)
            for z in (1.14,4.45,7.93,11.48):m.box(shell,0,-40.27,z,34.31,.38,.28)
        m.turned(0,0,s*pi/2,end)
    m.box(zinc,0,0,14.17,84.56,42.08,.55)
    m.box(shell,0,0,14.72,84.7,42.22,2.39)
    m.box(white,0,0,17.11,84.76,42.28,.24)
    m.box(concrete,0,0,17.35,83.83,41.42,.106)
    for i in range(12):m.box(zinc,(i-5.5)*4.2,2,17.46,3.87,19,.36)
    m.box(white,-28,1,17.46,10.7,8.41,3.6)
    m.box(glass,-28,1,21.06,11.49,9.33,2.61)
    m.box(white,-28,1,23.67,12.13,9.92,.56)
    for a in range(4):
        def watch():
            d,w=(4.69,11.46) if a%2==0 else (5.77,9.34)
            for j in range(7):m.box(steel,w*(j/6-.5),-d,21.06,.087,.127,2.61)
        m.turned(-28,1,a*pi/2,watch)
    m.drum(iron,-28,1,24.23,.147,6.06,12,.059)
    for i in range(3):m.box(steel,-28,1,26.3+1.15*i,3.44-i*.56,.16,.106)
    m.drum(signal,-28,1,30.29,.11,.26,12)

places.update(FunicularTrack=track,SeaPort=port)

def bahram(m):
    # A small bronze silhouette for the pool opposite the lower station. Sword arm
    # swept behind the head, forward hand on the dragon, feet on two different coils.
    patina='157665e'
    metal='16d7669'
    bright='18d907b'
    shadow='1374742'
    def body(k,p,n=16):
        m.loft(k,[circle(x,y,z,r,n,d) for x,y,z,r,d in p])
    def muscle(a,b,r,t):
        v=Vector(b)-Vector(a)
        u=v.orthogonal().normalized()
        w=v.normalized().cross(u)
        rings=[]
        for f,g in [(0,.87),(.13,1.03),(.30,1.12),(.47,1.09),(.72,.96),(.88,.90),(1,.91)]:
            rad=((1-f)*r+f*t)*g
            rings.append([Vector(a)+v*f+rad*(u*cos(i*tau/16)+w*sin(i*tau/16)) for i in range(16)])
        m.loft(patina,rings)
        oval(m,patina,*a,.93*r,.93*r,.93*r,16,8)
        oval(m,patina,*b,.93*t,.93*t,.93*t,16,8)
    m.profile(shadow,0,0,[(0,1.47),(.135,1.52),(.24,1.43),(.36,1.24)],48)
    oval(m,patina,0,0,.364,1.35,1.16,.267,24,10)
    # A continuous loop of scales. The outer ridge catches the evening light.
    for j in range(2):
        coil=[]
        for i in range(49):
            a=i*tau/48+.45+j*.63
            r=1.027-j*.26
            z=.495+.302*j+.094*sin(2*a)
            coil.append((r*cos(a),r*sin(a),z))
            for t in [-.63,0,.63]:
                radius=r+.188*cos(t)
                oval(m,metal if (i+j)%4 else bright,radius*cos(a),radius*sin(a),
                     z+.196*sin(t),.075,.075,.072,8,3)
        m.line(patina,coil,.238,14)
    body(patina,[(.03,-.35,.59,.43,.31),(-.24,-.49,.89,.39,.31),(-.43,-.73,1.09,.31,.26),
                 (-.49,-.83,1.29,.28,.24),(-.37,-.92,1.49,.255,.238),(-.04,-.95,1.76,.245,.25),
                 (.19,-.91,1.99,.205,.22),(.225,-.83,2.16,.16,.215)])
    for i in range(8):
        z=1.19+i*.117
        x=-.488+.71*(i/7)**1.41
        m.rod(metal,(x,-.91,z),(x-.26,-.90,z+.166),.09,8,.006)
    # Forked jaws, horns and short teeth.
    oval(m,metal,.19,-.835,2.017,.278,.283,.21)
    for s in sides:
        m.rod(patina,(.18+s*.106,-.879,2.088),(.193+s*.213,-.578,2.375),.074,9,.013)
        oval(m,bright,.186+s*.175,-1.011,2.107,.06,.053,.053)
        m.rod(metal,(.21,-.94,2.064),(.18+s*.277,-1.095,2.379),.122,12,.063)
        for i in range(5):
            z=2.165+i*.044
            x=.194+s*(.064+.044*i)
            m.rod(bright,(x,-1.101,z),(x-s*.068,-1.124,z+.057),.022,6,.004)
    # Weight on the straight right leg, one raised knee, twisted waist and shoulder girdle.
    for hip,knee,foot in [((-.38,.05,2.21),(-.713,.20,1.45),(-.976,.41,.64)),
                          ((.013,.032,2.181),(.567,-.374,1.68),(.92,-.59,.807))]:
        muscle(hip,knee,.236,.153)
        muscle(knee,foot,.17,.096)
        x,y,z=foot
        oval(m,metal,x,y-.104,z-.035,.132,.257,.105)
    body(patina,[(-.184,.018,2.06,.273,.205),(-.217,.025,2.199,.44,.277),
                 (-.183,.08,2.473,.382,.268),(-.087,.028,2.721,.354,.25),
                 (.033,-.033,3.072,.49,.32),(.109,-.067,3.31,.512,.281),
                 (.127,-.064,3.463,.355,.218),(.12,-.112,3.57,.165,.152)])
    for j in range(4):
        z=2.35+j*.05
        m.line(metal,[(.42*cos(a)-.176,.281*sin(a)+.04,z+.075*cos(a)) for a in
                      [i*tau/24 for i in range(25)]],.032,7)
    oval(m,bright,.096,-.172,2.482,.103,.09,.109)
    muscle((.498,-.087,3.266),(.718,-.296,2.824),.192,.138)
    muscle((.718,-.296,2.824),(.434,-.818,2.421),.146,.098)
    oval(m,metal,.418,-.878,2.382,.135,.132,.155)
    muscle((-.318,-.035,3.307),(-.281,.226,3.976),.181,.128)
    muscle((-.281,.226,3.976),(.012,.598,3.455),.14,.094)
    oval(m,metal,.012,.624,3.454,.12,.12,.138)
    m.rod(brass,(.016,.557,3.68),(.016,.728,3.235),.042,10)
    m.rod(metal,(-.18,.728,3.235),(.213,.728,3.235),.042,8)
    m.line(steel,[(.016,.728,3.235),(.041,.881,2.933),(.06,.964,2.701),(.089,.957,2.46)],.053,8)
    m.rod(patina,(.128,-.105,3.429),(.192,-.217,3.73),.154,14)
    oval(m,metal,.196,-.245,3.723,.218,.205,.253,16,8)
    oval(m,patina,.188,-.237,3.865,.258,.233,.174,16,6)
    for j in range(4):
        m.line(metal,[(.186+.239*cos(a),-.245+.214*sin(a),3.809+j*.038+.074*cos(a+j*.34))
                     for a in [i*tau/20 for i in range(21)]],.037,8)

places.update(BahramGur=bahram)
