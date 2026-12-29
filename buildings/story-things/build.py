"""A hinged tea tin with folded letter. Draw in millimetres, export in metres."""
import sys
from pathlib import Path
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from printwork import maps, RECT

HINGE=(0,82.5,108)
Y=-2.5


def finish():
    mat=bpy.data.materials.new('PrintedTin')
    mat.use_nodes=True
    nodes,links=mat.node_tree.nodes,mat.node_tree.links
    bs=nodes['Principled BSDF']
    for name,pixels in zip(('Lithograph','Surface'),maps()):
        image=bpy.data.images.new(name,1024,1024,alpha=False)
        if name=='Surface': image.colorspace_settings.name='Non-Color'
        rgba=np.ones((1024,1024,4),'f')
        rgba[:,:,:3]=pixels/255.
        image.pixels.foreach_set(rgba.ravel())
        image.update()
        image.pack()
        tex=nodes.new('ShaderNodeTexImage')
        tex.image=image
        if name=='Lithograph':
            links.new(tex.outputs[0],bs.inputs['Base Color'])
        else:
            rgb=nodes.new('ShaderNodeSeparateColor')
            links.new(tex.outputs[0],rgb.inputs[0])
            links.new(rgb.outputs[1],bs.inputs['Roughness'])
            links.new(rgb.outputs[2],bs.inputs['Metallic'])
    return mat


class Part:
    def __init__(self):
        self.v=[]
        self.faces=[]
        self.uv=[]
        self.flat=[]

    def row(self,points):
        ids=list(range(len(self.v),len(self.v)+len(points)))
        self.v.extend(points)
        return ids

    def face(self,indices,part,uv,flat=False):
        x,y,r,t=RECT[part]
        self.faces.append(indices)
        self.uv.extend(((np.array(uv)*[r-x,t-y]+[x,y])/1024).tolist())
        self.flat.append(flat)

    def planar(self,ids,tile):
        self.face(ids,tile,[(.5+self.v[i][0]/249,.5+(self.v[i][1]-Y)/165) for i in ids],True)

    def shell(self,levels,lid=False):
        # Each corner has five arcs. Extra stations down the flats carry shallow dents.
        prev=None
        for a,d,z,r,finish in levels:
            pts=[]
            for k in range(4):
                signx,signy=((1,-1),(1,1),(-1,1),(-1,-1))[k]
                for angle in np.linspace((k-1)*np.pi/2,k*np.pi/2,6):
                    pts.append([signx*(a-r)+r*np.cos(angle),signy*(d-r)+r*np.sin(angle)+Y,z])
                for t in np.linspace(1/7,6/7,6):
                    if k%2: pts.append([signx*(1-2*t)*(a-r),Y+signy*d,z])
                    else: pts.append([signx*a,Y+signy*(1-2*t)*(d-r),z])
            if not lid:
                for p in pts:
                    x,y,_=p
                    if y<-70:
                        p[1]+=3.1*np.exp(-((x+77)/24)**2-((z-38)/17)**2)
                    if x>102:
                        p[0]-=2.25*np.exp(-((y-32)/22)**2-((z-67)/15)**2)
            cur=self.row(pts)
            if prev is None:
                self.planar(cur[::-1],'metal')
            else:
                for j in range(len(cur)):
                    h=(j+1)%len(cur)
                    ids=[prev[j],prev[h],cur[h],cur[j]]
                    face=((j-3)//12)%4
                    tile=finish
                    if finish=='wrap': tile='end' if face%2==0 else 'front'
                    uv=[]
                    for idx in ids:
                        px,py,pz=self.v[idx]
                        u=.5+(py-Y)/165 if face%2==0 else .5+px/250
                        if face in (1,2): u=1-u
                        v=pz/109 if finish=='wrap' else ((pz-104)/16 if finish=='band' else pz/123)
                        uv.append((u,v))
                    self.face(ids,tile,uv)
            prev=cur
        self.planar(cur,'lid' if lid else 'metal')

    def barrel(self,start,end,r):
        rows=[]
        for x in (start,end):
            rows.append(self.row([(x,HINGE[1]+r*np.cos(a),108+r*np.sin(a))
                                  for a in np.arange(16)*np.pi/8]))
        for i in range(16):
            j=(i+1)%16
            self.face([rows[0][i],rows[0][j],rows[1][j],rows[1][i]],'seam',
                      [(.1,i/16),(.1,(i+1)/16),(.9,(i+1)/16),(.9,i/16)])
        for ids in (rows[0][::-1],rows[1]):
            self.face(ids,'seam',[(.5+(self.v[i][1]-82.5)/6,.5+(self.v[i][2]-108)/6) for i in ids],True)

    def make(self,name,mat,origin=(0,0,0)):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(((np.array(self.v)-origin)*.001).tolist(),[],self.faces)
        uv=mesh.uv_layers.new()
        uv.data.foreach_set('uv',np.array(self.uv,'f').ravel())
        for f,flat in zip(mesh.polygons,self.flat): f.use_smooth=not flat
        mesh.materials.append(mat)
        mesh.update()
        obj=bpy.data.objects.new(name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.location=np.array(origin)*.001
        obj.select_set(True)
        return obj

    def tab(self,x0,x1,y0,y1,z0,z1):
        v=self.row([(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
        for i in range(4):
            j=(i+1)%4
            self.face([v[i],v[j],v[j+4],v[i+4]],'seam',[(0,0),(1,0),(1,1),(0,1)],True)
        for ids in (v[3::-1],v[4:]):
            self.face(ids,'seam',[(0,0),(1,0),(1,1),(0,1)],True)


def letter():
    # One continuous accordion sheet, three rounded folds with a gap between leaves.
    paper=Part()
    rows=[(-44,0),(44,0)]
    for k in range(3):
        s=(-1)**k
        rows.extend((s*(44+.83*np.sin(t)),1.66*k+.83*(1-np.cos(t))) for t in np.linspace(0,np.pi,7)[1:])
        rows.append((-44*s,1.66*(k+1)))
    xs=np.linspace(-93,93,12)
    grid=np.array([[(x,y,z+3.5+1.3*(x/93)**4+.37*(y/44)**2) for x in xs] for y,z in rows])
    grid=grid@np.array([[.995,.0999,0],[-.0999,.995,0],[0,0,1]])
    for i in range(len(rows)):
        right=paper.row(grid[i])
        if i:
            for j in range(len(xs)-1):
                v=(i-1)/(len(rows)-1)
                t=i/(len(rows)-1)
                u=j/(len(xs)-1)
                w=(j+1)/(len(xs)-1)
                paper.face([left[j],left[j+1],right[j+1],right[j]],'paper',[(u,v),(w,v),(w,t),(u,t)],True)
        left=right
    return paper


def build(out):
    bpy.ops.object.select_all(action='DESELECT')
    mat=finish()
    body,lid=Part(),Part()
    body.shell([(121,78.5,0,10,'metal'),(123,80.5,0,11,'seam'),(124,81.5,1.4,12,'seam'),
                (124,81.5,3.1,12,'seam'),(122.5,80,4.5,11,'seam')]+
               [(122.5,80,z,11,'wrap') for z in (6,19,33,44,57,67,80,94,103,108)]+
               [(122.5,80,110,11,'seam'),(121.6,79.1,111,10.1,'seam'),
                (120.7,78.2,110,9.2,'seam'),(120.7,78.2,108.2,9.2,'metal')]+
               [(121.7,79.2,z,10.2,'metal') for z in (107,94,80,67,57,44,33,19,6,3)]+
               [(120.1,77.6,2.2,9,'metal')])
    lid.shell([(121.9,79.4,118.3,11,'metal'),(123.3,80.8,116.5,12,'metal'),
               (123.3,80.8,105,12,'metal'),(124.3,81.8,104.2,13,'seam'),
               (125,82.5,105,13.5,'seam'),(125,82.5,106.3,13.5,'seam'),
               (124.6,82.1,107,13,'seam'),(124.6,82.1,117,13,'band'),
               (124.2,81.7,118.8,12,'band'),(123,80.5,120,11,'seam'),
               (121.4,78.9,120,10,'seam'),(120.7,78.2,119.2,9,'seam')],True)
    for x in (-68,68):
        body.barrel(x-22,x+22,1.17)
        for dx in (-14,14):
            body.barrel(x+dx-6.45,x+dx+6.45,2.5)
            body.tab(x+dx-6,x+dx+6,77.1,82.6,102.4,104.05)
            body.tab(x+dx-6,x+dx+6,81.5,82.6,103.9,107.3)
        lid.barrel(x-7.2,x+7.2,2.47)
        lid.tab(x-7,x+7,79.3,82.6,108,109.5)
    body.make('TeaTin',mat)
    lid.make('TeaTinLid',mat,HINGE)
    sheet=letter().make('TeaTinLetter',mat,(0,0,6))
    # Solidify the open sheet in Blender so both sides have their own normals.
    solid=sheet.modifiers.new('Paper stock','SOLIDIFY')
    solid.thickness=.00022
    bpy.context.view_layer.objects.active=sheet
    bpy.ops.object.modifier_apply(modifier=solid.name)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
                              export_image_format='AUTO',export_yup=True)
    print('WROTE',out,out.stat().st_size,'bytes')


if __name__=='__main__':
    options=dict(a.split('=',1) for a in sys.argv[sys.argv.index('--')+1:] if '=' in a) if '--' in sys.argv else {}
    build(Path(options.get('out',ROOT/'TeaTin.glb')).resolve())
