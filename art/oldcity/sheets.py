"""Comparison plates, with Mapillary pixels kept under photo/."""
import json,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
def plate(name,keys):
    n=(len(keys)+1)//2
    im=Image.new('RGB',(1520,n*244),'#22252a')
    d=ImageDraw.Draw(im)
    for j,(key,ref) in enumerate(keys):
        x,y=(j//n)*760,j%n*244
        d.text((x+7,y+3),key,font=font,fill='#f4dbb7')
        for offset,label,p in [(0,'4 m',f'target/{key}4.jpg'),(268,'15 m',f'target/{key}15.jpg'),(536,'Reference',f'photo/{ref}.jpg')]:
            w=264 if offset<536 else 213
            im.paste(ImageOps.fit(Image.open(p),(w,206)),(x+offset,y+29))
            d.text((x+offset+w-6,y+4),label,font=font,fill='#eee',anchor='rt')
    im.save('views/photo/'+name+'.jpg',quality=93)

def all_parts(keys):
    w=5
    im=Image.new('RGB',(w*332,((len(keys)+w-1)//w)*287),'#1f2429')
    d=ImageDraw.Draw(im)
    for j,key in enumerate(keys):
        x,y=(j%w)*332,j//w*287
        d.text((x+8,y+6),key,font=font,fill='#f4dbb7')
        im.paste(Image.open(f'target/{key}4.jpg').resize((328,256)),(x,y+28))
    im.save('views/All.jpg',quality=94)

keys=[]
for name in sys.argv[1:]:
    if name=='OldCity':
        parts=json.loads(Path('OldCity.json').read_text())['pieces']
        refs=dict(shop='Shop',door='Door',window='Shutters',balcony='Gallery',hang='Lamp',corner='Stone',wall='Stone',top='Stone',low='Arch')
        special=dict(Tea='Tea',Iron='Arch',Carved='Carved',Vine='Shutters',Gas='Gas',Shebeke='Lattice',Arch='Arch',Bench='Stone')
        items=[(p['part'],special.get(p['part'][7:],refs[p['role']])) for p in parts]
    if name=='Wall':
        items=[(p['name'],'Tower' if p['name']=='WallTower' else 'Wall') for p in json.loads(Path('Wall.json').read_text())]
    if name=='Places':
        items=[('Caravanserai','Multani'),('StoneArch','Passage'),('Pots','Pottery'),('Fountain','Fountain'),('CarpetRack','Shop')]
    plate(name,items)
    keys.extend(k for k,r in items)
if set(sys.argv[1:])=={'OldCity','Wall','Places'}:
    assert len(set(keys))==len(keys)==33
    all_parts(keys)
    print('CATALOGUE OK 33 named pieces')
