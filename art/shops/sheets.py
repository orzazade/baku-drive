"""Build inspection plates from the Blender renders and credited local crops."""
from pathlib import Path
import sys,json
from PIL import Image,ImageDraw,ImageFont,ImageOps
name=sys.argv[1]
items=json.loads(Path(name.lower()+'.json').read_text())['pieces']
refs=json.loads(Path('refs.json').read_text())
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',22)
def page(w,h):
    return Image.new('RGB',(w,h),'#172127')
def paste(im,src,x,y,w,h):
    im.paste(ImageOps.fit(Image.open(src),(w,h),method=Image.Resampling.LANCZOS),(x,y))
def label(im,x,y,s):
    ImageDraw.Draw(im).text((x,y),s,'#efdfc2',font=font)
out=Path('views/photo')
plate=page(2540,440*((len(items)+1)//2))
overview=page(480*5,434*((len(items)+4)//5))
for i,p in enumerate(items):
    k=p['part']
    x,y=i%2*1270,i//2*440
    label(plate,x+10,y+6,k+'    /    4 m')
    label(plate,x+494,y+6,'15 m')
    label(plate,x+980,y+6,'Baku' if name=='Shops' else 'Reference')
    for j,d in enumerate([4,15]): paste(plate,'target/'+k+str(d)+'.jpg',x+484*j,y+38,480,392)
    paste(plate,out/(refs[k]+'.jpg'),x+968,y+38,292,392)
    u,v=i%5*480,i//5*434
    paste(overview,'target/'+k+('Hill.jpg' if name=='Roofs' else '4.jpg'),u,v,478,390)
    label(overview,u+13,v+399,k)
overview.save('views/'+name+'.jpg',quality=93)
plate.save(out/'Parts.jpg',quality=92)
if name=='Shops':
    street=page(2490,661*(len(items)//5))
    for j in range(len(items)//5):
        y=j*661
        label(street,8,y+9,f'Baku    /    {j*15}–{j*15+15} m    /    eye 1.4 m    /    wall 5 m')
        label(street,1945,y+9,'Mapillary    /    CC BY-SA 4.0')
        paste(street,'target/Street%d.jpg'%j,0,y+44,1920,606)
        paste(street,out/(['May','Road','Rugs','Shutters'][j]+'.jpg'),1930,y+44,560,606)
    street.save(out/'Street.jpg',quality=94)
print('SHEETS OK',name,len(items),'comparisons')
