"""Comparison plates. The reference crops stay in their own CC BY-SA directory."""
from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
import sys,json
root=Path('views/photo')
font=lambda size: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',size)
def fit(im,w,h):
    return ImageOps.fit(im,(w,h),method=Image.Resampling.LANCZOS)
def photo(name):
    return Image.open(root/(name+'Ref.jpg'))
def render(key,d):
    return Image.open('target/'+key+str(d)+'.jpg')
def sheet(name):
    table=json.loads(Path(name+'.json').read_text())
    ref=photo(name)
    items=table['pieces']
    cols=3
    board=Image.new('RGB',(cols*1040,((len(items)+cols-1)//cols)*380),'#202629')
    d=ImageDraw.Draw(board)
    for i,p in enumerate(items):
        x,y=i%cols*1040,i//cols*380
        key=p['part']
        d.text((x+12,y+6),key+'    /    4 m                                    15 m                           Mapillary',fill='#f2e4c8',font=font(19))
        for j,dist in enumerate((4,15)):
            board.paste(render(key,dist),(x+4+434*j,y+36))
        detail={'shop':'Shop','low':'Low','door':'Entry'}.get(p['role'])
        if key.endswith('Gate'): detail='Gate'
        if key.endswith('Corner') and name not in ('Tower','Stalin','Glass'): detail='Corner'
        if p['role']=='hang':
            detail=next(k for k in ('Cooler','Pair','Dish','Cables','Gas','Canopy') if key.endswith(k))
            if detail=='Pair': detail='Cooler'
        source=Image.open(root/(detail+'Detail.jpg')) if detail else ref
        board.paste(fit(source,160,336),(x+872,y+36))
    board.save(root/(name+'Parts.jpg'),quality=91)
    road=Image.new('RGB',(2408,1440),'#202629')
    d=ImageDraw.Draw(road)
    for x,dist in [(0,8),(1208,30)]:
        im=render(name,dist)
        road.paste(im,(x,55))
        d.text((x+20,9),f'{name}    /    24 m frontage    /    {dist} m from wall',fill='#f2e4c8',font=font(29))
    road.paste(fit(ref,799,527),(0,913))
    d.text((814,960),'Mapillary\nCC BY-SA 4.0\nSee SOURCES.md',fill='#f2e4c8',font=font(27))
    for j,tag in enumerate(('Color','Normal','Shade')):
        road.paste(Image.open(name+'_Far_'+tag+'.png').resize((326,326)),(1260+j*376,1109))
    road.save(root/(name+'Road.jpg'),quality=93)
    print('SHEETS OK',name,len(items),'pairs, 8 m and 30 m')

kits=['Soviet5','Tower','Stalin','Yard','Soviet9','Glass']

def catalogue():
    # The overview contains renders only. No Mapillary photos in this file.
    board=Image.new('RGB',(3440,3760),'#172228')
    d=ImageDraw.Draw(board)
    d.text((40,25),'BAKU    /    STREET FRONTS',font=font(63),fill='#ead6ab')
    count=0
    for j,name in enumerate(kits):
        x,y=40+1700*(j%2),150+1210*(j//2)
        table=json.loads(Path(name+'.json').read_text())
        items=table['pieces']
        count+=len(items)
        d.text((x,y),name,font=font(42),fill='#e4cf9c')
        d.text((x+430,y+11),f"{len(items)} pieces     /     {table['bay']:.1f} m bay     /     {table['ground']:.1f} m ground     /     {table['floor']:.1f} m upper",font=font(25),fill='#cedad9')
        n=6 if len(items)<=30 else 8
        for i,p in enumerate(items):
            u,v=x+i%n*(1668//n),y+74+i//n*224
            key=p['part']
            board.paste(fit(render(key,4),1668//n-38,187),(u,v))
            d.text((u+4,v+189),key,font=font(20 if n==6 else 16),fill='#f2eee4')
    d.text((3390,58),f'{count} parts     /     4 m     /     1.75 m figure',font=font(33),fill='#d4dddc',anchor='ra')
    board.save('views/All.jpg',quality=93)
    print('CATALOGUE OK',count,'parts')
if __name__=='__main__':
    if sys.argv[1]=='all':
        for name in kits: sheet(name)
        catalogue()
    else:
        sheet(sys.argv[1])
