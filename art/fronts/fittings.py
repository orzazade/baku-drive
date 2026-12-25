"""Wall fittings. X centre, lowest point at Y zero, back at wall."""
from math import sin,cos,pi
from mesh import finish,box,line,path,face,panel

iron=finish('metal','393637')
tin=finish('metal','aaa89e')
enamel=finish('metal','edecdf')
yellow=finish('metal','d6a440')

def cooler(y=0):
    box(enamel,0,y+.245,.402,.808,.54,.374)
    for x in (-.28,.28):
        box(iron,x,y+.206,.426,.041,.039,.426,'b')
        line(iron,(x,y+.02,.015),(x,y+.22,.333),.017)
        box(iron,x,y,.031,.042,.268,.031,'b')
    def p(a,r,z):
        return (-.099+r*cos(a),y+.516+r*sin(a),z)
    for j in range(20):
        a,b=j*pi/10,(j+1)*pi/10
        face(iron,[p(0,0,.406),p(a,.222,.406),p(b,.222,.406)])
        for r in (.048,.09,.131,.169,.21):
            line(tin,p(a,r,.415),p(b,r,.415),.006,3)
        if j%2==0:
            line(enamel,p(a,.015,.424),p(a,.224,.424),.006,3)
    for j in range(11):
        box(tin,.261,y+.303+.026*j,.407,.138,.011,.005,'b')
    box(iron,.27,y+.653,.408,.124,.057,.006,'b')
    path(tin,[(.39,y+.561,.205),(.46,y+.553,.205),(.48,y+.221,.127),(.47,y+.113,0)],.017)

def pair():
    for j in range(11):
        h=.2+.29*(.5+.5*cos(7*j))
        box(finish('stone','938677' if j%2 else 'aa9986'),(j-5)*.022,.51-h,.003,.022,h,.003,'b')
    cooler(.289)
    cooler(1.136)
    box(iron,0,0,.004,.029,.25,.004,'b')

def dish():
    box(iron,0,0,.051,.115,.231,.051,'b')
    path(tin,[(0,.132,.051),(0,.123,.31),(0,.58,.31)],.029,8)
    def p(a,r,back):
        u,v=r*cos(a),r*sin(a)
        return (u+.18*v,.584+.91*v,.371-.36*v+.85*r*r-back)
    for i in range(24):
        a,b=i*pi/12,(i+1)*pi/12
        for back in (0,.023):
            tri=[p(0,0,back),p(a,.09,back),p(b,.09,back)]
            face(enamel,tri[::-1] if back else tri)
            for j in range(1,4):
                q=[p(a,j*.09,back),p(a,j*.09+.09,back),p(b,j*.09+.09,back),p(b,j*.09,back)]
                face(tin if back else enamel,q[::-1] if back else q)
        line(tin,p(a,.36,0),p(b,.36,0),.014,4)
    line(iron,(0,.272,.436),(.038,.467,.824),.015)
    box(tin,.038,.446,.87,.088,.09,.096)
    path(iron,[(0,.138,0),(.123,.051,.278),(.06,.341,.646),(.038,.467,.838)],.007)

def gas(w):
    line(yellow,(-w/2,.182,.102),(w/2,.182,.102),.034,12)
    for x in (-w*.38,-.15,.15,w*.38):
        line(iron,(x-.017,.182,.102),(x+.017,.182,.102),.048,10)
        box(iron,x,.087,.077,.032,.178,.077,'b')
    for x in (-.052,.052):
        line(yellow,(x-.024,.182,.102),(x+.024,.182,.102),.068,10)
        for a in range(6):
            y=.182+.054*sin(a*pi/3)
            z=.102+.054*cos(a*pi/3)
            line(iron,(x-.032,y,z),(x+.032,y,z),.009,6)
    line(yellow,(0,.182,.102),(0,.318,.102),.03,9)
    box(iron,0,.312,.147,.179,.03,.077)
    box(yellow,0,0,.04,.05,.182,.04,'b')

def cables(w):
    for i in range(4):
        path(iron if i!=1 else tin,[(j*(w-.024)/24,.38-(.113+i*.052)*(1-(j/12)**2),.108+.022*i) for j in range(-12,13)],.012,4)
    for s in (-1,1):
        box(iron,s*(w/2-.05),.281,.193,.032,.145,.193,'b')
    box(iron,0,0,.078,.166,.192,.078,'b')
    box(tin,0,.027,.09,.129,.143,.012,'b')
