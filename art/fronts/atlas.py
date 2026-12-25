"""One padded 2K atlas. Coordinates in pixels, top left, excluding the gutters."""
import subprocess
import numpy as np

def helper(*args,data=None):
    return subprocess.check_output(['/usr/bin/python3','-B','paint.py',*args],input=data)

def png(a):
    return helper('encode',str(len(a)),data=a.astype('uint8').tobytes())

def decode(data):
    return np.frombuffer(helper('decode',data=data),np.uint8).reshape(2048,2048,3)

rect={'ground':(8,8,672,928),'a':(696,8,664,752),'b':(1376,8,664,752),
      'stone':(1664,952,376,344),'metal':(1664,1312,376,168),'wood':(1664,1496,376,160)}
for i in range(3):
    rect['sign'+str(i)]=(696+i*452,790,432,138)
    rect['stock'+str(i)]=(8+552*i,952,536,704)
for i in range(4):
    rect['pane'+str(i)]=(8+i*512,1672,496,368)

def make(spec):
    raw=helper('paint',*spec['signs'])
    rng=np.random.default_rng(spec['seed'])
    maps=np.zeros((3,2048,2048,3),np.uint8)
    for tile,(ox,oy,w,h) in rect.items():
        y,x=np.mgrid[:h,:w].astype('f')
        u,v=(x+.5)/w,1-(y+.5)/h
        def noise(nx,ny):
            src=rng.standard_normal((ny+1,nx+1),dtype='f')
            i,j=(u*nx).astype(int),(v*ny).astype(int)
            a,b=u*nx-i,v*ny-j
            return (src[j,i]*(1-a)+src[j,i+1]*a)*(1-b)+(src[j+1,i]*(1-a)+src[j+1,i+1]*a)*b
        grain=rng.standard_normal(x.shape,dtype='f')
        grit=grain*4+noise(99,113)*4+noise(26,19)*3+noise(6,6)*4
        height=grit*.009
        ao,rough,metal=248+grit*.36,206+grit,0
        if tile in ('ground','a','b'):
            ground=tile=='ground'
            style=spec['kit']
            wall=np.array(spec['wall_rgb'])
            H=spec['ground' if ground else 'floor']
            n=round(H/spec['course'])
            m=round(spec['bay']/(spec['course']*2))
            row=(v*n).astype(int)
            col=(u*m+(row%2)*.5)%m
            d=np.minimum(np.abs(col-np.rint(col))*w/m,np.abs(v*n-np.rint(v*n))*h/n)
            wear=spec['wear']
            joint=np.clip(1.6-d+noise(92,76)*wear*.55,0,1)
            stone=rng.normal(0,3+wear*5,(n,m))[row,col.astype(int)]
            grime=np.maximum(0,noise(89,4)+.45)
            stain=grime*(3+16*np.exp(-abs(v-.255)*15))*(abs(u-.5)<.35)
            damp=(18+grime*9)*(1-v)**(6 if ground else 27)+10*v**26
            pits=np.minimum(0,noise(250,310)+1.04)*20
            # Flaking limewash thins to the blockwork below.
            paint=np.clip((noise(6,6)+noise(27,18)*.32+grain*.1+spec.get('plaster',-2))*6,0,1)
            face=(stone-joint*30+np.exp(-abs(d-2.2)*2)*10)*(1-paint)
            tone=face+grit*(.46+.6*wear)+wear*(pits-stain-damp+paint*7+noise(75,3)*2)
            if ground:
                tone-=wear*(np.maximum(0,noise(50,9)+1)*26+39)*(1-v)**8
            color=wall+tone[:,:,None]
            if style=='Glass':
                joint=np.clip(2.2-np.minimum(abs(u*2-np.round(u*2))*w/2,abs(v*4-np.round(v*4))*h/4),0,1)
                color=wall+((grit*.34-joint*69)[:,:,None])
                height=grain*.003-joint*.39
                rough,metal=107+grit,142
            if style=='Soviet9':
                edge=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))
                joint=np.clip(3.17-edge+grain*.14,0,1)
                runoff=grime*np.maximum(0,1-abs(u-.5)*1.6)*np.exp(-abs(v-.28)*7)
                repair=np.clip((noise(7,6)+noise(33,34)*.2-1.11)*11,0,1)
                color+=(-joint*63+repair*12-runoff*14+np.exp(-abs(edge-5))*13)[:,:,None]
                height+=repair*.23-joint*1.1
                ao-=joint*57
            if style=='Yard':
                dry=np.clip((paint-.36)*3,0,1)
                if ground: dry*=np.clip(v*3+noise(10,7)*.38-.3,0,1)
                color+=dry[:,:,None]*[19,32,48]
                color-=(1-dry)[:,:,None]*[16,18,19]
                height+=dry*1.13
            height=height*(.48+wear)+face*.013+pits*.01*wear
            ao=249-joint*23*(1-paint)-np.clip(-tone*.25,0,46)
        elif tile.startswith('pane'):
            k=int(tile[-1])
            curtain=(u<.11+.19*v*v)|(u>.93-.16*v*v)
            folds=np.cos(u*123+noise(8,4)*.36)*16+np.sin(u*54)*9
            color=[32,35,36]+(v*28+grit*.3)[:,:,None]
            if k==1:
                curtain=(v<.78)&(u<.75)
            if k==2:
                curtain=v>.43
                folds=12*np.sin(v*233)
            if k==3:
                curtain=u>.85
            color[curtain]=[139,127,110]+(folds+grain*4)[curtain,None]
            skyline=.42+.073*np.floor(noise(7,1)*2)+.06*u
            reflect=(v>skyline)*.34+v*.21
            color+=reflect[:,:,None]*[83,123,153]
            color-=(((u*7)%1<.41)&(v<skyline)&((v*6)%1<.73))[:,:,None]*[10,12,13]
            color*=(1-.39*(v**9+(1-v)**17)-.21*(2*u-1)**8)[:,:,None]
            if spec['kit']=='Glass':
                # A wavering reflection of the limestone block across the road.
                sx=u+.009*noise(3,4)+.027*v
                sy=v+.072*u+.007*noise(4,5)
                roof=[.72,.65,.095,.024][k]+.037*np.floor(sx*2)
                building=sy<roof
                windows=((sx*4)%1<.431)&((sy*4)%1<.627)
                tone=grit*.24+noise(5,1)*2+v*18+5*k
                color=[21,61,76]+tone[:,:,None]
                color[building]+=[28,19,9]
                color[building&windows]-=[18,16,12]
                color[abs(sy-roof)<.018]+=[13,10,7]
                color+=(noise(108,2)*1.4+np.sin(v*328)*1.35)[:,:,None]
            height=grain*.001
            ao,rough,metal=238,52+grain*3,53
        elif tile.startswith(('stock','sign')):
            off=int(tile[-1])*(432*138+536*704)+(432*138 if tile.startswith('stock') else 0)
            color=np.frombuffer(raw,dtype='uint8',offset=off*3,count=w*h*3).reshape(h,w,3)+grit[:,:,None]*.45
            if tile.startswith('stock'):
                color+=(v*.19+((v>.65-u*.12)&(u>.38))*.16)[:,:,None]*[68,105,135]
                rough,metal=50,43
            else:
                rough,metal=115,50
            height*=.07
        else:
            if tile=='metal':
                rough,metal=103+grit,133
                grit=grit*.55+noise(142,2)*3
            elif tile=='wood':
                grit+=noise(130,4)*11
                rough=149+grit
            else:
                grit+=np.minimum(0,grain+1.14)*20
            color=np.repeat((231+grit)[:,:,None],3,axis=2)
        dy,dx=np.gradient(height)
        normal=np.stack([-dx,dy,np.ones_like(dx)],axis=2)
        normal=127.5+127.5*normal/np.linalg.norm(normal,axis=2,keepdims=True)
        orm=np.stack(np.broadcast_arrays(ao,rough,metal,x)[:3],axis=2)
        for dst,a in zip(maps,(color,normal,orm)):
            dst[oy-8:oy+h+8,ox-8:ox+w+8]=np.pad(np.clip(a,0,255),((8,8),(8,8),(0,0)),mode='edge')
    return [png(a) for a in maps]
