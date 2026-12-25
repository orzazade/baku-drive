"""Make a render index and paired street-photo comparisons from the latest import."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont,ImageOps
rows=json.loads(Path('parts.json').read_text())
out=Path('views')
photo=out/'photo'
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',18)
small=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',16)
def label(im,x,y,s,face=font,c='#efe8d9'):
    ImageDraw.Draw(im).text((x,y),s,c,font=face)
def board(w,h):
    return Image.new('RGB',(w,h),'#142028')
def render(name):
    path=Path('target')/(name+'.jpg')
    assert path.stat().st_mtime>=Path('Openings.glb').stat().st_mtime,name
    return Image.open(path)

def reference(p):
    k=p['of']
    if p['part']=='BarsBelly':return 'Belly'
    if p['top']!='flat' and p['role']=='window':
        if p['top']=='round' and p['frame']=='white':return 'Top'
        return p['top'].capitalize()
    if k=='shop':
        if p['part'].endswith('B'):return 'Stock'
        if p['part'].endswith('A'):return 'Dress'
        return 'Store'
    if k in ('wintall','win2') and p['frame']=='brown':return 'Timber'
    return dict(win1='Small',win2='Double',win3='Triple',wintall='Timber',wide='Strip',small='Small',
                windoor='Round',cellar='LowDetail',door='Door',doorsteel='Steel',doorglass='Stone',
                gate='Gate',garage='Shutters',passage='Passage',shopdoor='Stone',shut='Blind',bars='Bars',blind='Blind')[k]
def crop(k):
    folder=photo
    if k in ['Dress','Stock','Stone','Shutters']:folder=Path('../../shops/views/photo')
    if k=='LowDetail':folder=Path('../../fronts/views/photo')
    return Image.open(folder/(k+'.jpg'))

index=board(7*366,12*342+58)
label(index,12,15,'BAKU   /   OPENINGS      01 - 82       •       4 m from the wall       •       Eye 1.4 m       •       Figure 1.75 m')
# Chapters follow the selector table, keeping the comparisons readable at full size.
sections=[('Windows',0,20),('TallAndWide',20,39),('Arches',39,49),('Doors',49,62),
          ('Shops',62,76),('Grilles',76,82)]
for page,lo,hi in sections:
    plate=board(2*1112,((hi-lo+1)//2)*399+60)
    label(plate,12,14,'BAKU   /   '+page+'       •       Eye 1.4 m       •       Figure 1.75 m')
    label(plate,1720,14,'Photo crops   /   Mapillary   /   CC BY-SA 4.0')
    for i in range(lo,hi):
        p=rows[i]
        key=p['part']
        a=render(key+'4')
        b=render(key+'15')
        x,y=i%7*366,58+i//7*342
        index.paste(a.resize((360,300),Image.Resampling.LANCZOS),(x,y))
        label(index,x+8,y+307,key)
        label(index,x+247,y+308,f"{p['w']:g} × {p['h']:g} m",small,'#b2c7c9')
        x,y=(i-lo)%2*1112,(i-lo)//2*399+60
        label(plate,x+6,y,key+'    /    4 m')
        label(plate,x+440,y,'15 m')
        k=reference(p)
        label(plate,x+874,y,'Baku   /   '+k)
        for j,im in enumerate([a,b]):
            plate.paste(im.resize((429,358),Image.Resampling.LANCZOS),(x+j*434,y+30))
        ref=ImageOps.contain(crop(k),(230,358),Image.Resampling.LANCZOS)
        plate.paste(ref,(x+868+(230-ref.width)//2,y+30+(358-ref.height)//2))
    plate.save(photo/(page+'Parts.jpg'),quality=92)
index.save(out/'All.jpg',quality=94)
wall=board(1640,2420)
for i,dist in enumerate([6,20]):
    y=i*1210
    label(wall,12,y+13,f'BAKU   /   12 m trial wall      •      {dist} m from the wall      •      Eye 1.4 m      •      15 holes      •      Scale 0.8 to 1.3')
    wall.paste(render('Wall'+str(dist)),(0,y+50))
wall.save(out/'Wall.jpg',quality=95)
print('SHEETS OK',len(rows),'paired views with reference crops, All.jpg and Wall.jpg')
