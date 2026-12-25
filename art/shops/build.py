"""Build Shops.glb at the front kits' wall plane."""
from kit import (Atlas,mesh,metal,wood,stone,shop_box as box,panel,face,turn,line,path,ink,iron,
                 tin,milk,gold,oak,Path,json,np,subprocess,pi,sin,cos)
from catalogue import shops
import trade

blades=['Money','Phone','Barber','Books','Tailor']
def textures():
    extras=['Rates']+blades+['Door'+str(i) for i in range(6)]+['Ruby','Indigo','Screen']
    raw=subprocess.check_output(['/usr/bin/python3','-B','paint.py',*extras])
    a=Atlas(4096)
    offset=0
    def insert(k,x,y,w,h,kind):
        nonlocal offset
        paint=np.frombuffer(raw,dtype=np.uint8,count=w*h*3,offset=offset).reshape(h,w,3)
        a.tile(k,x,y,w,h,kind,paint)
        offset+=w*h*3
    for i,k in enumerate(shops):
        x,y=8+i%6*672,8+i//6*752
        insert(k+'Sign',x,y,624,144,'sign')
        insert(k+'Room',x,y+160,560,560,'tin' if k in ('Tyres','Closed') else 'glass')
    for j,k in enumerate(extras):
        insert(k,8+256*j if j<12 else 1352+256*(j-12),3016 if j<12 else 2264,240,416,'glass' if k.startswith('Door') else 'sign')
    a.tile('wall',3384,3016,680,820,'wall')
    for j,k in enumerate(['metal','wood','stone','tin']):
        a.tile(k,8+j*806,3448,784,616,k)
    return a

def awning(k,y,depth,color):
    n={'Bread':13,'Tea':9,'Fruit':17,'Doner':8}.get(k,11)
    w=2.92 if k!='Doner' else 1.84
    x0=-w/2 if k!='Doner' else -.43
    fall=.38 if k in ('Fruit','Tea') else .32
    for j in range(n):
        a,b=x0+j*w/n,x0+(j+1)*w/n
        cloth=stone('f5dfae') if j%2 and k in ('Bread','Fruit','Flowers') else color
        def edge(t):
            return y-fall*(t*t if k=='Tea' else t)
        m=6 if k=='Tea' else 1
        for i in range(m):
            t,u=i/m,(i+1)/m
            p=[(a,edge(u),depth*u),(b,edge(u),depth*u),(b,edge(t),depth*t),(a,edge(t),depth*t)]
            face(cloth,p)
            face(cloth,[(x,h-.005,z) for x,h,z in p[::-1]])
        for i in range(5):
            def hem(t):
                return (a+(b-a)*t,y-fall-.095-(.061*sin(t*pi) if k in ('Tea','Bread','Flowers') else 0),depth)
            p,q=hem(i/5),hem((i+1)/5)
            f=[p,q,(q[0],y-fall,depth),(p[0],y-fall,depth)]
            face(cloth,f)
            face(cloth,[(x,h,z-.005) for x,h,z in f[::-1]])
            if k=='Tea': line(gold,p,q,.006,4)
    for x in (x0+.055,x0+w-.055):
        line(iron,(x,y-.56,0),(x,y-fall-.02,depth-.055),.017)
        line(iron,(x,y-.02,0),(x,y-fall-.02,depth-.055),.019)
    line(iron,(x0,y-fall-.025,depth-.028),(x0+w,y-fall-.025,depth-.028),.021,8)

def blade(k,x,y):
    front=.68 if k=='Phone' else .86
    if k=='Phone':
        x,y=1.381,2.062
    for dy in (.06,.65):
        box(iron,x,y+dy,.37,.047,.038,.37,'b')
    box(ink,x,y,front,.115,.76,front-.31,'lr')
    for s in (-1,1):
        a=x+s*.0575
        p=[(a,y,front),(a,y,.31),(a,y+.76,.31),(a,y+.76,front)]
        face(k,p if s>0 else p[::-1],[(0,0),(1,0),(1,1),(0,1)] if s>0 else [(1,1),(0,1),(0,0),(1,0)])

def shell(k,i,w,t):
    wall=('wall',tuple(mesh.srgb(['d4b58c','ccba94','e6dfca','c5b198','ac9983'][i%5])))
    for a,b,c,d in ((-1.5,-w/2,0,3.6),(w/2,1.5,0,3.6),(-w/2,w/2,0,.09),(-w/2,w/2,t,3.6)):
        pts=[(a,c,0),(b,c,0),(b,d,0),(a,d,0)]
        face(wall,pts,[(x/3+.5,y/3.6) for x,y,z in pts])
    panel(ink if k=='Tyres' else k+'Room',0,.09,-.4,w,t-.09)
    for s in (-1,1):
        box(ink,s*(w/2-.025),.09,.012,.05,t-.09,.412,'b')
        box(stone('988675'),s*(.75+w/4),0,.035,1.5-w/2,.32,.035,'bu')
    for y in (.09,t-.05): box(iron,0,y,.01,w,.05,.41,'b')
    box(stone('b1a392'),0,0,.17,w+.09,.09,.17,'bu')

def entrance(k,i,w,t,door,sill,frame):
    dw=.89 if abs(door)<.5 else .84
    dz=[-.09,-.18,.015,-.26,-.052][i%5]
    top=[2.32,2.44,2.57,2.28][i%4]
    panel('Door'+str(i%6),door,.139,dz,dw,top-.139)
    for s in (-1,1):
        x=door+s*dw/2
        box(frame,x,.13,dz+.045,.071,top-.13,.445+dz,'b')
        box(ink,x,.13,.026,.033,t-.13,.05)
        a,b=sorted((s*w/2,x))
        if b-a<.13: continue
        wx=(a+b)/2
        box(frame,wx,.13,.04,b-a,sill-.13,.44,'b')
        box(tin,wx,sill,.084,b-a,.032,.415)
        if sill>.46:
            box(ink,wx,.185,.047,b-a-.07,sill-.24,.007,'b')
            box(frame,wx,.203,.051,b-a-.112,sill-.276,.004,'b')
        if k in ('Tea','Bread','Barber','Chemist','Butcher'):
            n={'Tea':4,'Bread':2,'Barber':3}.get(k,2)
            for j in range(1,n):
                box(frame,a+j*(b-a)/n,sill,.034,.036,t-sill,.081)
        if k=='Tea':
            for j in range(4):
                box(frame,wx,1.85+j*.19,.046,b-a,.03,.06)
    box(frame,door,top-.055,dz+.048,dw,.062,.125)
    box(frame,door,.14,dz+.028,dw,.14+.064*(i%4),.047)
    box(frame,0,top+.026,.04,w,.06,.085)
    if i%3==0: box(frame,door,.94,dz+.032,dw,.055,.087)
    hx=door+(.29 if door<0 else -.29)
    for y in (.89,1.36): box(tin,hx,y,dz+.126,.035,.024,.126)
    line(gold if i%2 else tin,(hx,.86,dz+.13),(hx,1.412,dz+.13),.018,10)
    for y in (.39,1.19,2.01):
        box(tin,2*door-hx+(.106 if hx<door else -.106),y,dz+.061,.026,.096,.022)

def details(k,c):
    if k=='Mini': trade.market()
    elif k=='Flowers': trade.flowers()
    elif k=='Tailor': trade.tailor()
    elif k=='Books': trade.books()
    elif k=='Carpet': trade.carpet()
    elif k=='Notary': trade.notary()
    elif k=='Bank': trade.bank()
    elif k=='Wedding': trade.wedding()
    elif k=='Bread':
        for j in range(3):
            box(oak,.425,.66+j*.38,-.025,1.52,.048,.34)
            for i in range(4):
                turn(stone(['e6a74d','d28b40','edbe75'][(i+j)%3]),-.127+i*.36,.708+j*.38,-.19,[(0,.13),(.041,.164),(.089,.12),(.094,.087)],10)
    elif k=='Tea':
        box(oak,-.43,.803,.11,1.49,.04,.43)
        for x,f in ((-.81,gold),(-.141,tin)):
            turn(f,x,.843,-.116,[(0,.119),(.047,.135),(.09,.06),(.148,.08),(.197,.15),(.31,.183),(.44,.161),(.49,.114),(.51,.153),(.56,.072),(.64,.064)],16)
            for s in (-1,1):
                path(oak,[(x+s*.15,1.26,-.116),(x+s*.247,1.271,-.116),(x+s*.239,1.17,-.116),(x+s*.16,1.16,-.116)],.021,6)
            path(f,[(x,1.04,0),(x,1.04,.113),(x,.983,.113)],.016,8)
            line(ink,(x-.046,1.091,.11),(x+.046,1.091,.11),.012)
            line(f,(x,1.04,.11),(x,1.091,.11),.01)
    elif k=='Chemist':
        g=metal('19dc6d')
        box(iron,1.35,2.91,.56,.044,.07,.56,'b')
        box(g,1.35,2.84,.91,.15,.225,.69)
        for y in (2.60,3.065): box(g,1.35,y,.678,.15,.24,.226,'u' if y>3 else 't')
        for x in (-1.349,1.349): box(metal('168456'),x,.1,.065,.095,2.63,.065,'b')
        box(g,0,1.235,.047,2.69,.072,.012)
    elif k=='Money':
        box(ink,.437,1.063,.106,1.02,1.41,.163)
        panel('Rates',.437,1.114,.107,.958,1.315)
        for j in range(7): box(tin,-.68+(j-3)*.091,.43,-.186,.018,1.85,.021)
    elif k=='Phone':
        for j in range(3):
            box(ink,-.456,.707+j*.46,-.146,1.58,.036,.18)
            for m in range(7):
                x=-1.125+m*.22
                y=.743+j*.46
                box([tin,ink,gold][(m+j)%3],x,y,-.18,.15,.264,.031)
                panel(metal(['317899','454680','87365a','226665'][(m+j)%4]),x,y+.023,-.179,.131,.213)
    elif k=='Barber':
        x=1.345
        for y in (1.2,2.16):
            box(iron,x,y,.284,.055,.06,.284,'b')
            turn(tin,x,y,.264,[(0,.086),(.04,.135),(.107,.118)],14)
        for j in range(32):
            for i in range(18):
                def point(a,h): return (x+.104*sin(a*pi/9+h*.2225),1.307+h*.02675,.264+.104*cos(a*pi/9+h*.2225))
                face([metal('aa2524'),milk,metal('274381'),milk][(i*4//18)%4],[point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1)])
    elif k=='Gold':
        for x in (-.84,.94):
            for m in range(2):
                y=.855+.567*m
                box(ink,x,y,.023,.58,.055,.34)
                turn(ink,x,y+.055,-.162,[(0,.1),(.241,.154),(.299,.09),(.365,.062)],14)
                path(gold,[(x+.106*cos(a*pi/16),y+.348-.212*sin(a*pi/16),-.073+.061*sin(a*pi/16)) for a in range(17)],.009,5)
                box(gold,x,y+.111,.009,.042,.043,.021)
    elif k=='Fruit':
        for j in range(2):
            for i in range(3):
                x,y,z=-1.024+i*.562,.29+j*.343,.748-j*.342
                box(iron,x,0,z-.032,.49,y,.24,'u')
                for m in range(3): box(oak,x,y+.052*m,z,.546,.043,.32)
                for a in range(4):
                    for b in range(2):
                        turn(stone(['bd3431','e99c28','93ac44','c4471d','a2b64b','e5b136'][j*3+i]),x+(a-1.5)*.128,y+.111+.015*sin(a*7+b),z-.085-.15*b,[(0,.044),(.057,.069),(.108,.038)],6)
    elif k=='Butcher':
        for s in (-1,1):
            for i in range(3):
                for j in range(4):
                    box(milk,s*(.577+i*.22),.15+j*.184,.064,.214,.178,.023,'b')
            box(c,s*.823,.894,.099,.692,.065,.169)
    elif k=='Doner':
        box(tin,.478,.924,.31,1.68,.101,.71,'b')
        box(ink,.69,1.025,-.253,.812,1.276,.126)
        for i in range(9): box(metal('ec6022'),.69,1.15+i*.117,-.237,.706,.037,.019)
        line(tin,(.69,1.027,-.029),(.69,2.354,-.029),.022,10)
        for j in range(17):
            r=.108+.008*j+.009*sin(13*j)
            turn(stone(['91411e','a95a2c','ce8243'][j%3]),.69,1.139+j*.058,-.024,[(0,r-.012),(.053,r)],14)
        for y in (1.04,2.28): box(tin,.69,y,.219,.664,.069,.554)

def build():
    a=textures()
    parts={}
    table=dict(kit='Shops',bay=3.,ground=3.6,out=.41,pieces=[])
    for i,(k,(_,_,_,bg,fg,door,w,sill,depth,street,weight)) in enumerate(shops.items()):
        mesh.make_part()
        c=metal(bg)
        frame=[wood('7e4328'),wood('533123'),milk,metal('2e4556'),ink,ink,gold,metal('517043'),milk,metal('992e1d'),
               milk,wood('f0ccbb'),wood('4f7775'),wood('794934'),wood('4b3020'),iron,
               wood('452e25'),tin,metal('d7b994'),iron][i]
        t=2.77 if depth else [2.72,2.8,2.92][i%3]
        shell(k,i,w,t)
        if k in ('Tyres','Closed'): trade.roller(k,w,t)
        elif k!='Bank': entrance(k,i,w,t,door,sill,frame)
        width=[2.69,2.48,2.94,2.18,2.82][i%5]
        h=min(.603,3.51-t)
        if k=='Notary': h=.437
        if k=='Closed': width,h=2.759,.435
        if k=='Wedding':
            width=2.941
            for s in (-1,1):
                box(milk,s*1.409,.059,.091,.138,t-.059,.09,'b')
                for j in range(9):
                    def curve(a):
                        return (s*(.998+.411*cos(a*pi/18)),t-.426+.426*sin(a*pi/18),.079)
                    line(gold,curve(j),curve(j+1),.027,6)
        if k=='Tailor': width=2.134
        box(c,0,t,.142,width,h,.142,'bf')
        panel(k+'Sign',0,t,.142,width,h)
        if i%3!=2:
            for y in (t-.016,t+h): box(gold if i in (1,6) else tin,0,y,.162,width+.046,.021,.074)
        if k in blades: blade(k,-1.339 if door>0 or k in ('Barber','Money') else 1.354,2.63)
        if depth: awning(k,t-.029,depth,stone('bd3321' if k=='Doner' else bg))
        details(k,c)
        data=mesh.data()
        parts[k]=data
        print(k,len(data[-1]),flush=True)
        table['pieces'].append(dict(part=k,role='shop',weight=weight,deep=round(float(data[0][:,2].max()),4),street=street))
    mesh.save('Shops',parts,a.images())
    Path('shops.json').write_text(json.dumps(table,indent=2)+'\n')
if __name__=='__main__': build()
