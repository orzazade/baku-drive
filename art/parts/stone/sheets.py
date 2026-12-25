"""Compose scale plates, comparison columns and the wall material swatches."""
from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
import json,shutil,sys
rows=json.loads(Path('parts.json').read_text())
font=lambda size:ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',size)
def board(w,h):
    return Image.new('RGB',(w,h),'#172128')
def text(b,x,y,s,n,color='#eadbbe'):
    ImageDraw.Draw(b).text((x,y),s,font=font(n),fill=color)
def render(k,d):
    return Image.open('target/'+k+str(d)+'.jpg')
def shrink(b,k,w):
    b.thumbnail((w,1900))
    b.save('target/'+k+'.jpg',quality=93)

def references():
    folder=Path('views/photo')
    folder.mkdir(exist_ok=True,parents=True)
    for name,source,span,area in [
        ('Hood','CityHall',900,(136,399,226,473)),
        ('Rose','Ismailiyya',845,(240,262,348,379)),
        ('Eaves','CityHall',900,(366,218,470,319)),
        ('Shield','CityHall',900,(354,276,445,361)),
        ('Rail','OperaTheatre',900,(335,331,462,451)),
        ('Post','Philharmonic',900,(232,384,341,525)),
        ('Gable','Ismailiyya',845,(36,113,219,282)),
        ('Mask','OperaTheatre',900,(252,155,372,267)),
        ('Round','CityHall',900,(404,275,522,403)),
        ('Band','CityHall',900,(193,430,303,501)),
        ('Pediment','40.37280_49.83700/02_2011037445717326',800,(281,140,360,258)),
        ('Urn','40.36690_49.83300/01_288739856056552',900,(719,0,891,155)),
        ('Scroll','OperaTheatre',900,(355,206,543,307)),
        ('Surround','40.37280_49.83700/02_2011037445717326',800,(103,6,165,119)),
        ('Stalin','house-stalin/484489409462729',340,(51,0,164,121))]:
        path=folder/(name+'.jpg')
        if not path.exists():
            folder_source=('../../places/target/photo/' if '/' not in source else
                           '../../../target/reference/' if source.startswith('house-') else '../../../target/photos/')
            im=Image.open(folder_source+source+'.jpg')
            im.crop(tuple(round(z*im.width/span) for z in area)).save(path,quality=94)

def ref(k):
    k=k.replace('Corner','')
    if k in ['TrimArch','TrimRich']: return 'Hood'
    if k in ['TrimHood','TrimPlain','TrimEars']: return 'Surround'
    if k in ['TrimStalin','Ledge','Quoin','BandWide']: return 'Stalin'
    if k in ['Garland','Relief','ButaPanel']: return 'Scroll'
    if k=='Urn': return 'Urn'
    if k in ['TrimKey','CapLeaf','CapIonic']: return 'Round'
    if k in ['TrimPediment','Gable']: return 'Pediment' if k=='TrimPediment' else 'Gable'
    if k in ['Medallion','Rosette','Shebeke']: return 'Rose'
    if k in ['Cartouche']: return 'Shield'
    if k=='Mask': return 'Mask'
    if k in ['Balustrade','Parapet','Canopy']: return 'Rail'
    if k in ['Band','Sill','SillBrackets']: return 'Band'
    if k in ['Column','Fluted','PostFoot','CapPlain','Pilaster']: return 'Post'
    return 'Eaves'

def plates():
    references()
    allparts=board(7*428+24,8*354+136)
    text(allparts,24,25,'BAKU    /    CUT LIMESTONE',44)
    text(allparts,24,82,'52 PARTS      •      1.75 m FIGURE      •      EYE 1.40 m      •      NOMINAL WIDTH × HEIGHT IN METRES',22,'#afc2c5')
    for j,r in enumerate(rows):
        k=r['part']
        x,y=24+j%7*428,133+j//7*354
        allparts.paste(render(k,4),(x,y))
        text(allparts,x,y+305,k,21)
        text(allparts,x+258,y+306,f"{r['w']:g} × {r['h']:g}",18,'#afc2c5')
    allparts.save('views/All.jpg',quality=95)
    for j in range(4):
        b=board(2120,7*346+96)
        text(b,12,15,'BAKU   /   CUT LIMESTONE     •     4 m    /    15 m    /    LOCAL REFERENCE',28)
        text(b,12,54,'Photographs by Sefer azeri and geomapper69   •   Crops and comparison plates CC BY-SA 4.0   •   See SOURCES.md',18,'#afc2c5')
        for i,row in enumerate(rows[13*j:13*j+13]):
            k=row['part']
            x,y=i%2*1060+10,i//2*346+96
            text(b,x,y,k,20)
            b.paste(render(k,4),(x,y+30))
            b.paste(render(k,15),(x+422,y+30))
            im=Image.open('views/photo/'+ref(k)+'.jpg')
            b.paste(ImageOps.fit(im,(192,300)),(x+844,y+30))
        b.save(f'views/photo/Comparison{j+1}.jpg',quality=92)
        shrink(b,'review'+str(j),1420)

def swatches():
    b=board(1610,7*264+90)
    text(b,18,17,'WALLS     /     TWO REPEATS                 DETAIL                         DIRECTX                    A  R  M',28)
    for j,(k,m) in enumerate(json.loads(Path('walls.json').read_text()).items()):
        y=80+j*264
        text(b,18,y+89,k,32)
        text(b,18,y+131,f'{m} m',22,'#afc2c5')
        for i,tag in enumerate(['color','normal','arm']):
            im=Image.open(f'walls/{k}/{tag}.jpg')
            if not i:
                a=im.resize((248,248),Image.Resampling.LANCZOS)
                b.paste(a,(205,y))
                b.paste(a,(453,y))
            b.paste(im.crop((764,894,1052,1142)),(716+i*297,y))
    b.save('views/Walls.jpg',quality=94)
def details():
    b=board(4*656+16,2*568+115)
    text(b,16,19,'CARVED DETAILS   /   BAKU LIMESTONE',38)
    text(b,16,72,'3 m   •   SIDE LIGHT   •   INDIVIDUAL CROPS',19,'#afc2c5')
    for i,k in enumerate(['Mask','Relief','ButaPanel','CapLeaf','CapIonic','Medallion','Cartouche','Shebeke']):
        x,y=16+i%4*656,112+i//4*568
        b.paste(render(k,'Detail'),(x,y))
        text(b,x,y+518,k,24)
    b.save('views/Carvings.jpg',quality=94)
    shrink(b,'checkDetails',1700)
if 'plates' in sys.argv: plates()
if 'details' in sys.argv: details()
if 'surfaces' in sys.argv: swatches()
if 'trial' in sys.argv:
    for k in ['WallNear','WallFar','Turn']:
        shutil.copyfile('target/'+k+'.jpg','views/'+k+'.jpg')
        shrink(Image.open('views/'+k+'.jpg'),'check'+k,1200)
