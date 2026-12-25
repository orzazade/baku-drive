"""Paint the stone, timber, glazing and shop stock from scratch. UV origin bottom left."""
import numpy as np
import bpy

N = 512
COLORS = {
    'ashlar':'d6c7ae', 'trim':'e1d4bc', 'sand':'c8b79f', 'base':'837568',
    'iron':'343737', 'wood':'5e4333', 'brass':'d7aa63', 'paint':'243535',
    'glass':'435466', 'lace':'958e80', 'shop':'282423', 'door':'312629',
    'slate':'514e4b', 'red':'ab292f', 'cafe':'3e4145', 'leaf':'557735',
}

def rgb(code):
    return np.array(list(bytes.fromhex(code)), dtype=float)

def swatch(key, u, v):
    rng = np.random.default_rng(list(COLORS).index(key) + 81)
    def noise(w, h):
        a = rng.standard_normal((h,w))
        x, y = u*w, v*h
        i,j = x.astype(int)%w, y.astype(int)%h
        dx, dy = x%1, y%1
        return ((a[j,i]*(1-dx) + a[j,(i+1)%w]*dx)*(1-dy) +
                (a[(j+1)%h,i]*(1-dx) + a[(j+1)%h,(i+1)%w]*dx)*dy)
    grain = noise(6,8)*4 + noise(40,47)*3 + noise(126,160)*4 + noise(N,N)*7
    if key in ('wood','paint','red'):
        grain = noise(100,4)*6 + grain*.35
    if key in ('ashlar','base','trim','sand'):
        grain += np.minimum(0,noise(220,256)+.95)*28 + noise(63,3)*3
    if key == 'ashlar':
        row = np.floor(v*12)
        col = (u*4+.5*(row%2))%4
        grain += rng.normal(0,4,(12,4))[row.astype(int)%12,col.astype(int)]
        joint = np.minimum(np.minimum(col%1,1-col%1)*2,np.minimum(v*12%1,1-v*12%1))
        grain += np.where(joint<.018,-32,np.where(joint<.04,7,0))
        grain -= 26*(1-v)**12 + 33*v**10
        # Rain trails below the sill and uneven darkening at the ends of the stonework.
        weather=np.maximum(0,noise(70,3)+.5)*np.exp(-abs(u-.5)*3)
        grain -= weather*(3+20*np.exp(-abs(v-.195)*13))
        grain -= 10*np.maximum(0,noise(24,7))*(v**3+(1-v)**3)
    a = rgb(COLORS[key]) + grain[:,:,None]
    if key in ('glass','lace','shop','door','cafe'):
        # Layers of dark interior, a faded reflection of the opposite skyline and sky.
        skyline = .52+.10*np.sin(u*4)+.06*noise(6,1)
        curtain = np.cos(78*u+noise(7,3)*.35)
        a = rgb('3c4040') + (grain*.25+v*32)[:,:,None]
        if key in ('shop','door'):
            a = rgb('261d1a') + (noise(4,3)*6)[:,:,None]
            for y in (.18,.32,.46,.60):
                x = 0
                while x<1:
                    w,h = rng.uniform(.009,.04), rng.uniform(.067,.128)
                    colour = rng.choice(['824526','79543d','435550','906443','5d2820','ae8957'])
                    a[(u>x)&(u<x+w-.002)&(v>y)&(v<y+h)] = rgb(colour)
                    x += w
                a[(v>y-.018)&(v<y)] = rgb('533624')
                a += np.exp(-abs(v-y-.115)*30)[:,:,None]*rgb('381905')
            a[(abs(u-.5)<.015)|(abs(u-.18)<.01)|(abs(u-.82)<.01)] = rgb('251515')
            if key=='door':
                a[:,int(N*.13):int(N*.86)] *= .36
            for x in (.31,.78):
                d = np.hypot(u-x,(v-.73)*1.35)
                a += (np.exp(-12*d)*.45+(d<.008)*.66)[:,:,None]*rgb('ffc36a')
        elif key=='cafe':
            a=rgb('251e1c')+(noise(5,8)*6)[:,:,None]
            a += ((np.sin(u*67)*7+8)*(v<.8))[:,:,None]*np.array([1,.92,.8])
            for x in (.27,.5,.73):
                d=np.hypot(u-x,(v-.69+abs(x-.5)*.49)*1.37)
                a += (np.exp(-12*d)*.46+(d<.025)*.75)[:,:,None]*rgb('ffc67b')
                a[(abs(u-x)<.003)&(v>.69-abs(x-.5)*.49+.03)] = rgb('181513')
            a += (((v>.22)&(v<.26))|((v>.36)&(v<.39)))[:,:,None]*rgb('492715')
        else:
            fabric = (u < .08+.19*v**2)|(u>.91-.12*v) if key=='glass' else (v<.76)
            a[fabric] = rgb('ab9275') + (curtain*22+grain*.35)[fabric,None]
        a += (np.clip((v-skyline)*30,0,1)*.27+v*.18)[:,:,None]*rgb('6586a0')
        a -= (((u*6)%1<.44)&(v<skyline)&((v*5)%1<.77))[:,:,None]*rgb('090a0c')
        a *= (.66+.34*np.clip(np.minimum(u,1-u)*9,0,1)*(1-v**8))[:,:,None]
    return np.clip(a/255,0,1)

def make(path):
    image = bpy.data.images.new('Absheron',4*N,4*N,alpha=False)
    out = np.ones((4*N,4*N,4),np.float32)
    y,x = np.mgrid[0:N,0:N]
    for i,key in enumerate(COLORS):
        u,v = [np.clip((a-8+.5)/(N-16),0,.999999) for a in (x,y)]
        a = swatch(key,u,v)
        out[i//4*N:i//4*N+N,i%4*N:i%4*N+N,:3] = np.where(a>.04045,((a+.055)/1.055)**2.4,a/12.92)
    image.pixels.foreach_set(out.ravel())
    image.filepath_raw = str(path)
    image.file_format = 'PNG'
    image.save()
    image.pack()
    # Store tangent-space normals separately. Give the mortar and limestone pores
    # real lighting response without adding a mesh per stone.
    pixels=np.zeros_like(out)
    pixels[:,:,2:]=1
    pixels[:,:,:2]=.5
    for i in range(4):
        tile=out[:N,i*N:i*N+N,0]
        height=np.sqrt(tile)*.48
        if i==0:
            height-=np.maximum(.0,.66-np.sqrt(tile))*.95
        dy,dx=np.gradient(height)
        n=np.stack([-dx,-dy,np.full_like(dx,.27)],axis=2)
        pixels[:N,i*N:i*N+N,:3]=.5+.5*n/np.linalg.norm(n,axis=2,keepdims=True)
    normal=bpy.data.images.new('Carved limestone',4*N,4*N,alpha=False)
    normal.colorspace_settings.name='Non-Color'
    normal.pixels.foreach_set(pixels.ravel())
    normal.filepath_raw=str(path.with_name('stone_normal.png'))
    normal.file_format='PNG'
    normal.save()
    normal.pack()
    return image,normal
