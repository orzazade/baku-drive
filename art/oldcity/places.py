"""Multani and four independent lane props. Rebuild after OldCity."""
import gzip
from math import atan2,hypot
from craft import *
from build import plate
from wall import slit

def pictures():
    # One dressed bed cut from the same shell stone. Bake its arris into the
    # relief map so the long stretches of the caravanserai stay inexpensive.
    atlas.rect['ashlar']=(1032,1032,496,496)
    pics=mesh.load('OldCity')[2]
    y,x=np.mgrid[:496,:496]
    a=atlas.decode(pics[0])[8:504,8:504,0].astype(float)
    d=np.minimum(np.minimum(x,495-x)*.58,np.minimum(y,495-y)*.31)+(a-227)*.084
    h=np.clip((d-1)/5,0,1)*1.68+(a-227)*.012
    dy,dx=np.gradient(h)
    normal=127.5+127.5*mesh.unit(np.stack([-dx,dy,np.ones_like(dx)],2))
    shade=np.stack([249-np.maximum(0,5-d)*10,207+dx*7,x*0],2)
    stone=np.repeat((a-58*np.clip(1-d/3,0,1)+11*np.exp(-abs(d-4)))[:,:,None],3,2)
    for i,tile in enumerate((stone,normal,shade)):
        dest=atlas.decode(pics[i]).copy()
        dest[1024:1536,1024:1536]=np.pad(tile.clip(0,255),((8,8),(8,8),(0,0)),mode='edge')
        pics[i]=atlas.png(dest)
    return pics

def used_tiles(images,uv):
    # Preserve UVs but strip unused swatches from the individual prop files.
    result=[]
    for im,base in zip(images,[(0,0,0),(128,128,255),(255,190,0)]):
        cropped=np.empty_like(im)
        cropped[:]=base
        for x,y in np.unique((uv*4).astype(int),axis=0):
            region=np.s_[512*y:512*(y+1),512*x:512*(x+1)]
            cropped[region]=im[region]
        result.append(atlas.png(cropped))
    return result

def layout():
    src='../../mapdata/source/osm-central-baku-2026-12-23.json.gz'
    with gzip.open(src) as f: items=json.load(f)['elements']
    way=next(e for e in items if e['type']=='way' and e['id']==299450010)
    nodes={e['id']:(e['lat'],e['lon']) for e in items if e['type']=='node'}
    pts=np.array([nodes[i] for i in way['nodes'][:-1]])
    assert len(pts)==9 and way['nodes'][2]==3034448747
    lat,lon=(pts.min(0)+pts.max(0))*.5
    r=lat*pi/180
    ky=111132.954-559.822*cos(2*r)+1.175*cos(4*r)
    kx=111412.84*cos(r)-93.5*cos(3*r)
    # Qüllə lies west of the portal. Local +X is south, +Z is west.
    place=dict(name='Caravanserai',lat=round(float(lat),9),lon=round(float(lon),9),
               turn=270,replaces=[way['id']])
    return (pts-[lat,lon])*[-ky,-kx],place

def vault(w,spring,rise,top,front,rear,band):
    """Continuous intrados between two street faces. The mouth stays clear."""
    curve=head(w,spring,rise)
    for j,((x,y),(u,v)) in enumerate(zip(curve,curve[1:])):
        n=max(3,round((front-rear)/.47))
        for i in range(n):
            a=rear+i*(front-rear)/n
            b=rear+(i+1)*(front-rear)/n
            face(tint(('ashlar',sand[1]),rng.uniform(.53,.83)),[(x,y,a),(u,v,a),(u,v,b),(x,y,b)])
        for side,z in ((1,front),(-1,rear)):
            face(tint(sand,rng.uniform(.76,1.03)),[(x,y,z),(u,v,z),(u,top,z),(x,top,z)][::side])
    for s in (-1,1):
        start=len(mesh.verts)
        arch(w,0,spring,rise,band,.077,-.017)
        turn(start,0 if s==1 else pi,z=front if s==1 else rear)
        for j in range(round(spring/.28)):
            n=round(spring/.28)
            y,t=j*spring/n,(j+1)*spring/n
            m=round((front-rear)/.52)
            for i in range(m):
                a,b=rear+i*(front-rear)/m,rear+(i+1)*(front-rear)/m
                face(tint(('ashlar',sand[1]),rng.uniform(.6,.93)),[(s*w/2,y,a),(s*w/2,y,b),(s*w/2,t,b),(s*w/2,t,a)][::s])

def passage():
    # Three clear metres, plus two 40 cm piers that meet the house ends.
    vault(3,2.54,1.02,3.96,.69,-.69,.207)
    for side in (-1,1):
        start=len(mesh.verts)
        for j in range(14):
            for x in (-1.7,1.7):
                block(tint(sand,rng.uniform(.82,1.08)),x-.2,x+.2,j*3.96/14,(j+1)*3.96/14,.023)
        for i in range(8):
            block(lime,-1.9+.475*i,-1.425+.475*i,3.96,4.13,.103)
        turn(start,0 if side==1 else pi,z=.69)
        for j in range(12):
            y=4.13*j/12
            x=1.9*side
            face(sand,[(x,y,.69),(x,y,-.69),(x,y+4.13/12,-.69),(x,y+4.13/12,.69)][::side])
    box(lime,0,4.13,.812,3.8,.129,1.624,'u')
    for x in (-.991,.991):
        line(iron,(x,3.6,.815),(x,3.829,.815),.014)
        ring(gold,x,3.713,.821,.116,.018)
        plate(x,3.716,.752,.074)

def building():
    pts,place=layout()
    Path('places.json').write_text(json.dumps([place],indent=2)+'\n')
    # The footpath ends at vertex 2. Face 6 opens into the courtyard.
    entry=pts[2,0]
    def at(i,x):
        a,b=pts[i],pts[(i+1)%9]
        return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
    front=pts[2,1]+.274
    rear=at(6,entry)-.105
    for j,(a,b) in enumerate(zip(pts,np.roll(pts,-1,axis=0))):
        start=len(mesh.verts)
        dx,dz=b-a
        span=hypot(dx,dz)
        spans=[(0,span)]
        if j in (1,2,6):
            u,v=sorted((entry-a[0]+s*1.5)*span/dx for s in (-1,1))
            spans=[(l,r) for l,r in [(0,u),(v,span)] if r-l>.01]
        for l,r in spans:
            for row in range(-5,15):
                bottom=row*.29
                top=bottom+.29
                vents=[l+2.11+4.06*i for i in range(int((r-l)/4.06))] if row in (8,9) else []
                x=l
                for stop in [u-.066 for u in vents]+[r]:
                    n=max(1,round((stop-x)/rng.uniform(.49,.62)))
                    bounds=[x]+[x+(stop-x)*(i+rng.uniform(-.208,.208))/n for i in range(1,n)]+[stop]
                    for left,right in zip(bounds,bounds[1:]):
                        tone=.894+rng.gauss(0,.081)+.096*cos(left*1.44+row*.33)
                        tone-=.28*max(0,1-max(0,bottom)*.74)
                        panel(tint(('ashlar',sand[1]),tone),(left+right)/2,bottom,0,right-left,.29)
                    if stop!=r:
                        if row==8:
                            slit(stop+.066,bottom,top+.29,0,-.27)
                            panel(dark,stop+.066,bottom,-.27,.132,.58)
                        x=stop+.132
            n=round((r-l)/.74)
            for i in range(n):
                box(tint(sand,rng.uniform(.69,.97)),l+(i+.5)*(r-l)/n,4.35,.082,(r-l)/n,.194,.095,'blr')
        turn(start,-atan2(dz,dx),a[0],a[1])
    # Roof follows the two short wings and long side of the mapped U.
    for tri in [(0,1,8),(1,7,8),(1,2,7),(2,6,7),(2,3,6),(3,4,5),(3,5,6)]:
        face(shade,[(pts[i,0],4.544,pts[i,1]) for i in tri])
    start=len(mesh.verts)
    vault(3,1.97,1.723,4.37,front,rear,.177)
    for s in (-1,1):
        z=front if s==1 else rear
        offset=len(mesh.verts)
        for sign in (-1,1):
            for i in range(-5,15):
                k=tint(sand,rng.uniform(.76,.99) if i>3 else rng.uniform(.46,.73))
                box(k,sign*2.035,.2914*i,.017,1.07,.2914,.364,'butl' if sign==1 else 'butr')
                block(k,sign*2.035-.525,sign*2.035+.525,.2914*i,.2914*(i+1),.046)
            for j in range(15):
                k=tint(sand,rng.uniform(.79,.98) if j>3 else rng.uniform(.48,.73))
                box(k,sign*2.274,j*.288,.095,.596,.288,.092,'btu')
        box(sand,0,4.32,.103,5.21,.234,.485,'b')
        box(lime,0,4.554,.143,5.31,.188,.542)
        turn(offset,0 if s==1 else pi,z=z)
    # Open iron-bound timber doors are folded against the passage walls.
    for side in (-1,1):
        for i in range(10):
            box(tint(oak,rng.uniform(.67,.95)),side*1.456,0,front-.61-i*.135,.077,2.03,.132,'u')
        for y in (.19,.93,1.81):
            box(iron,side*1.397,y,front-.61,.048,.062,1.351)
        line(iron,(side*.433,2.83,front-.27),(side*.433,3.414,front-.27),.013)
    box(walnut,0,2.66,front-.228,1.452,.396,.082)
    panel('sign1',0,2.676,front-.22,1.412,.362)
    for j in range(16):
        z=rear+(front-rear)*j/16
        face(tint(sand,rng.uniform(.65,.88)),[(-1.5,.012,z+(front-rear)/16),(1.5,.012,z+(front-rear)/16),
                                              (1.5,.012,z),(-1.5,.012,z)])
    turn(start,0,x=entry)
    # Arched bays along the inward-facing side, with doors sheltered in the court.
    for u in (-16,-12,-8,-4,9,13,17):
        start=len(mesh.verts)
        arch(2.36,0,1.946,1.138,.212,.23,0)
        for (x,y),(a,b) in zip(head(2.36,1.946,1.138),head(2.36,1.946,1.138)[1:]):
            face(dark,[(x,0,.031),(a,0,.031),(a,b,.031),(x,y,.031)])
        panel(walnut,0,0,.057,1.338,2.264)
        frame(oak,0,0,.147,1.37,2.295,.079,.09)
        for x in (-.296,.296): frame(trim,x,.175,.095,.54,1.87,.031,.038)
        turn(start,pi,u,at(6,u))
    return entry,front

def jars():
    for x,z,h,k in [(-.421,-.112,.938,'b55e39'),(.242,-.178,1.077,'ae6845'),(.036,.346,.731,'cb8153')]:
        clay=finish('stone',k)
        profile=[(0,.169),(.039,.181),(.142,.209),(.341,.289),(.528,.316),(.65,.29),(.746,.247),
                 (.82,.151),(.91,.125),(.938,.15),(.976,.157),(1,.145),(1,.116),(.934,.109),(.868,.102),(.732,.219),(.49,.286),(.098,.12)]
        lathe(clay,x,z,[(y*h,r*h) for y,r in profile],18)
        for y,r in ((.529,.318),(.588,.306),(.751,.243)):
            lathe(tint(clay,.51),x,z,[(y*h,r*h),((y+.014)*h,(r-.004)*h)],18)
        for side in (-1,1):
            path(clay,[(x+side*h*u,y*h,z) for u,y in [(.136,.875),(.211,.898),(.264,.849),(.258,.784),(.223,.736)]],.022*h,7)
        for i in range(18):
            a,b=tau*i/18,tau*(i+1)/18
            face(dark,[(x,.098*h,z),(x+h*.12*cos(a),.098*h,z-h*.12*sin(a)),(x+h*.12*cos(b),.098*h,z-h*.12*sin(b))])

def rack():
    for s in (-1,1):
        box(oak,s*1.129,0,.049,.089,2.067,.098,'u')
        box(walnut,s*1.129,0,.357,.132,.084,.714,'u')
        for d in (-1,1):
            line(trim,(s*1.129,.059,d*.313),(s*1.129,.512,0),.034,6)
        lathe(gold,s*1.129,0,[(2.06,.038),(2.11,.059),(2.15,.035),(2.159,.008)])
    line(oak,(-1.217,1.948,0),(1.217,1.948,0),.046,12)
    for i,tile in enumerate(('indigo','silk','rust')):
        x=(i-1)*.699
        h=[1.483,1.766,1.341][i]
        drape(tile,x,1.989-h,.049,.658,h,True)
        drape(tile,x,1.509,-.053,.658,.48,True)
        box(walnut,x,1.97,.069,.655,.022,.143,'u')

def fountain():
    box(shade,0,0,.001,1.47,1.936,.051,'fu')
    for i in range(8):
        for j in range(3):
            block(tint(lime,rng.uniform(.7,.92)*(.63 if i<3 else 1)),-.736+j*.49,-.246+j*.49,i*.242,(i+1)*.242,.065)
    arch(.902,.436,1.348,.44,.126,.174,.062)
    box(sand,0,1.936,.138,1.53,.102,.153,'b')
    box(lime,0,2.038,.171,1.573,.067,.192,'b')
    plate(0,1.131,.139,.185)
    ring(gold,0,1.131,.189,.138,.011,24)
    path(copper,[(0,1.131,.153),(0,1.131,.327),(0,1.094,.378),(0,1.036,.378)],.033,12)
    line(gold,(-.077,1.214,.266),(.077,1.214,.266),.017,8)
    line(gold,(0,1.131,.266),(0,1.214,.266),.02,8)
    lathe(shade,0,.338,[(0,.236),(.069,.242),(.121,.156),(.302,.125),(.351,.237),(.419,.312),
                        (.512,.332),(.562,.319),(.562,.264),(.472,.242),(.39,.104)],24)
    lathe(finish('stone','817143'),0,.338,[(.555,.322),(.568,.325),(.568,.265)],24)
    for j in range(24):
        a,b=tau*j/24,tau*(j+1)/24
        face(finish('metal','426363'),[(0,.475,.338),(.244*cos(a),.475,.338-.244*sin(a)),(.244*cos(b),.475,.338-.244*sin(b))])

if __name__=='__main__':
    pics=[atlas.decode(p) for p in pictures()]
    for key,fn in [('Caravanserai',building),('StoneArch',passage),('Fountain',fountain),('Pots',jars),('CarpetRack',rack)]:
        mesh.make_part()
        fn()
        assert len(mesh.verts)<65536,(key,len(mesh.verts))
        p,n,t,c,idx=mesh.data()
        if key!='Caravanserai':
            for axis in (0,2):
                p[:,axis]-=(p[:,axis].max()+p[:,axis].min())*.5
        print(key,len(p),len(idx),p.min(0),p.max(0))
        save(key,{key:(p,n,t,c,idx)},used_tiles(pics,t))
