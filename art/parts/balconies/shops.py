"""Cloth awnings and blank shop furniture."""
from kit import *

def awning(style,end):
    start()
    w=.052 if end else 1
    barrel=style=='Barrel'
    stripe=style=='Stripe'
    top=.91 if barrel else .61
    def roof(t):
        if barrel: return (.176+.734*cos(t*pi/2),1.2*sin(t*pi/2))
        return (top-(top-.176)*t,1.2*t)
    def hem(x):
        if style=='Flat': return 0
        if abs(x)>.474: return .065
        return .065*(1-abs(sin(4*pi*(x+.5))))
    bands=1 if end else 8
    for i in range(bands):
        l=-w/2+i*w/bands
        r=l+w/bands
        k=white if stripe and not end and i%4 in (1,2) else cloth
        n=14 if barrel else 1
        for j in range(n):
            a,z=roof(j/n)
            b,u=roof((j+1)/n)
            # Top, underside, wall and valance. Stop the lateral edge only on the end piece.
            for dy in (0,-.009):
                p=[(l,b+dy,u),(r,b+dy,u),(r,a+dy,z),(l,a+dy,z)]
                q=p if dy==0 else p[::-1]
                face(k,q,[(X+.5,Z/1.2) for X,Y,Z in q])
            if end: face(k,[(l,a-.009,z),(l,b-.009,u),(l,b,u),(l,a,z)])
        for j in range(5):
            x=l+(r-l)*j/5
            X=l+(r-l)*(j+1)/5
            y,Y=(.065*j/5,.065*(j+1)/5) if end and style!='Flat' else (hem(x),hem(X))
            for z in (1.198,1.187):
                p=[(x,y,z),(X,Y,z),(X,.176,z),(x,.176,z)]
                q=p if z==1.198 else p[::-1]
                face(k,q,[(X+.5,.176-Y) for X,Y,Z in q])
            face(k,[(x,y,1.187),(X,Y,1.187),(X,Y,1.198),(x,y,1.198)])
            face(white,[(x,y+.014,1.2),(X,Y+.014,1.2),(X,Y+.025,1.2),(x,y+.025,1.2)])
    ends='a' if end else ''
    line(steel,(-w/2,.154,1.156),(w/2,.154,1.156),.018,10,ends)
    line(black,(-w/2,top-.039,.033),(w/2,top-.039,.033),.023,10,ends)
    if end:
        box(steel,0,.066,.046,.043,top-.076,.046)
        for y in (.111,top-.058):
            line(steel,(0,y,.02),(0,.155,1.151),.015,8)
        if barrel: tube(steel,[(0,roof(i/14)[0]-.033,.01+roof(i/14)[1]*.96) for i in range(15)],.016,7)
        for z,y in ((.046,.111),(1.151,.155)):
            line(black,(-.026,y,z),(.026,y,z),.022,10)
    finish_part('Awn'+style+('End' if end else 'Mid'),style.lower(),'end' if end else 'metre')

def signs():
    for end in (False,True):
        start()
        w=.045 if end else 1
        omit='r' if end else 'lr'
        box(steel,0,0,.104,w,.7,.104,omit)
        box(sign,0,.026,.119,w,.648,.019,omit)
        for y in (.013,.687):
            line(black,(-w/2,y,.107),(w/2,y,.107),.013,16,'a' if end else '')
            for y2 in (y-.006,y+.006):
                line(steel,(-w/2,y2,.116),(w/2,y2,.116),.004,12,'a' if end else '')
            for x in ([0] if end else [-.38,0,.38]):
                line(steel,(x,y,.116),(x,y,.12),.006,14)
        if end:
            box(black,-.009,0,.12,.027,.7,.032)
            for y in (.054,.646):
                line(steel,(-.013,y,.113),(-.013,y,.12),.008,12)
        for y in (.043,.657):
            line(shade(steel,.5),(-w/2,y,.118),(w/2,y,.118),.002,10,'a' if end else '')
        finish_part('SignEnd' if end else 'SignBox','sign','end' if end else 'metre')
    start()
    box(black,0,0,.86,.087,.7,.7)
    for s in (-1,1):
        box(sign,s*.045,.024,.836,.01,.652,.652)
        for y in (.051,.649):
            for z in (.213,.806):
                line(steel,(s*.047,y,z),(s*.054,y,z),.009,10)
    for y in (.079,.621):
        line(black,(0,y,0),(0,y,.17),.025,12,'b')
        box(black,0,y-.058,.027,.118,.116,.027)
        for x in (-.04,.04):
            line(steel,(x,y,.022),(x,y,.041),.012,8)
    finish_part('SignBlade','sign','sign')
    start()
    box(shade(brass,.37),0,0,.019,.5,.35,.019)
    box(brass,0,.006,.029,.488,.338,.015)
    for s in (-1,1):
        for y in (.03,.32):
            x=s*.218
            line(shade(brass,.46),(x,y,.028),(x,y,.036),.012,12)
            line(brass,(x,y,.035),(x,y,.04),.008,10)
        line(brass,(s*.235,.015,.029),(s*.235,.335,.029),.004,12)
    for y in (.015,.335):
        line(brass,(-.235,y,.029),(.235,y,.029),.004,12)
    finish_part('SignPlaque','sign','sign')

def build():
    for style in ('Flat','Barrel','Stripe'):
        for end in (False,True): awning(style,end)
    signs()
