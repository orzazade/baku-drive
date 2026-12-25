"""Assemble views, keeping all Mapillary pixels in the separate photo directory."""
from pathlib import Path
import json,math,re
from PIL import Image,ImageDraw,ImageFont
base=Path(__file__).resolve().parent
src=base/'target'
views=base/'views'
photo=views/'photo'
photo.mkdir(parents=True,exist_ok=True)
data=json.loads((base/'street.json').read_text())
stats=json.loads((src/'stats.json').read_text())
# Image key, crop centre in fractions of the source, crop size in short sides.
refs={
'LightPost':(530777121608243,.495,.47,.88),
'LightArm':(665479492629049,.6,.32,.6),
'LightWalk':(140206764744987,.25,.42,.46),
'SignNoStopping':(371575717490426,.55,.45,.86),
'SignNoEntry':(463947078171822,.14,.27,.52),
'SignDirections':(328136728929214,.42,.34,.68),
'SignParking':(313132403524815,.76,.49,.83),
'SignCrossing':(297553445173399,.78,.45,.37),
'SignPriority':(771757082468569,.876,.34,.34),
'SignStraightLeft':(771757082468569,.876,.4,.28),

'SignNoParking':(530777121608243,.095,.57,.35),
'SignOneWay':(3887990001295285,.721,.33,.32),
'SignPassEither':(770333692383557,.314,.508,.42),
'SignKeepRight':(1118442370251546,.758,.43,.32),
'SignWarnCrossing':(2868059923477023,.73,.53,.3),
'SignBusStop':(1260774512177250,.72,.39,.32),
'ManholeLid':(1418578055160321,.605,.9,.27),
'StreetDrain':(293552045750672,.375,.9,.32),
}
refs.update(LampOne=(159927006059679,.34,.508,.956),LampTwin=(304394387859381,.817,.245,.35),
            LampWall=(508269830299362,.251,.19,.263),LampBall=(223770712882410,.22,.695,.31),
            PoleWood=(458947878545766,.52,.522,.95),PoleConcrete=(4520751117939621,.226,.382,.65),
            JunctionBox=(1314989378901613,.464,.463,.45))
refs.update(SignStraightRight=(933093657232591,.576,.238,.21),SignStraight=(786671610506236,.79,.427,.23),
            SignYield=(933093657232591,.576,.283,.22))
refs.update(BusStop=(303939471267393,.769,.481,.566),LightBox=(459946878410144,.654,.535,.55),
            Billboard=(949814273996754,.869,.21,.47),Kiosk=(548648839854203,.834,.777,.42),
            Bollard=(303939471267393,.776,.684,.31),FenceIron=(282581393457846,.606,.619,.51),
            RailTube=(520507695644326,.334,.477,.341),PlanterStone=(520507695644326,.355,.51,.486),
            BinOrange=(1351178545250394,.908,.795,.366),BinYard=(117699070339741,.421,.623,.343),
            FlowerPot=(1151160028684410,.846,.534,.264),MetroArch=(496528108158650,.469,.391,.788),
            Station=(306699870829473,.248,.43,.425))
similar={'MetroSign':'Station','SignLeft':'SignStraightLeft','SignStop':'SignNoEntry'}
files={}
for folder in [base.parents[1]/'target/photos',base.parents[1]/'target/reference',src/'photo']:
    for p in folder.glob('*/*.jpg'):
        files[p.stem.split('_')[-1]]=p
def font(n):
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',n)
def resize(im,n):return im.resize((n,n),Image.Resampling.LANCZOS)
def crop(id,x,y,span):
    p=files[str(id)]
    credit=next(line for line in (p.parent/'CREDITS.txt').read_text().splitlines() if str(id) in line)
    author=credit.split(' by ')[-1].split('  https')[0]
    im=Image.open(p)
    w,h=im.size
    s=round(min(w,h)*span)
    x,y=max(0,min(w-s,int(w*x-s/2))),max(0,min(h-s,int(h*y-s/2)))
    return im.crop((x,y,x+s,y+s)),author
credits={}
ink='#18252d'
paper='#faf8f2'
names=list(data)
columns=7
overview=Image.new('RGB',(columns*283+24,math.ceil(len(names)/columns)*319+87),paper)
banner=ImageDraw.Draw(overview)
banner.text((18,14),'BAKI    /    Küçə',ink,font(32))
banner.text((312,22),f'{len(data)} pieces     ·     1.75 m scale figure     ·     4 m from the street edge',ink,font(18))
rows=['# Street dimensions','','Metres in Blender axes. Height is above road level. Width and depth include all overhangs.','','| Piece | Width × depth × height | Triangles | Slots |','|---|---|---:|---:|']
for i,name in enumerate(names):
    if i%5==0:
        sheet=Image.new('RGB',(1140,64+416*min(5,len(names)-i)),paper)
        d=ImageDraw.Draw(sheet)
        for x,title in zip((16,388,760),('4 m   /   driver','15 m   /   driver','Baku   /   Mapillary   ·   CC BY-SA 4.0')):
            d.text((x,14),title,ink,font(17))
    y=49+i%5*416
    row=data[name]
    w,h,z=(row[k] for k in ('width','depth','height'))
    dims=f'{w:g} × {h:g} × {z:g}'
    tris,slots=stats[name]
    rows.append(f'| {name} | {dims} | {tris:,} | {slots} |')
    near=Image.open(src/f'{name}4.jpg')
    far=Image.open(src/f'{name}15.jpg')
    x1,y1=16+283*(i%columns),71+319*(i//columns)
    overview.paste(resize(near,273),(x1,y1))
    banner.text((x1,y1+279),name,ink,font(17))
    d.text((16,y),name,ink,font(21))
    d.text((388,y+1),dims+' m',ink,font(17))
    sheet.paste(resize(near,362),(16,y+30))
    sheet.paste(resize(far,362),(388,y+30))
    key=re.sub('(Red|Green)$','',name)
    id,*box=refs[similar.get(key,key)]
    path=photo/f'{i//5+1:02}.jpg'
    if str(id) in files:
        pic,author=crop(id,*box)
        credits[id]=author
        sheet.paste(resize(pic,362),(760,y+30))
        title=('Related  ·  ' if key in similar else '')+f'{author}  /  {id}'
        d.text((760,y+3),title,ink,font(14))
    elif not path.exists():raise FileNotFoundError(id)
    else:
        old=Image.open(path)
        sheet.paste(old.crop((760,y,1122,y+392)),(760,y))
    if i%5==4 or i==len(names)-1:sheet.save(path,quality=94,subsampling=0)
overview.save(views/'Street.jpg',quality=94,subsampling=0)
(base/'Dimensions.md').write_text('\n'.join(rows)+'\n')
if set(credits)=={v[0] for v in refs.values()}:
    lines=['# Baku photo comparisons','','The comparison sheets in this directory are licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The photographs are cropped and resized from Mapillary. The other two columns are renders of the street kit. Related marks the closest available example when a particular item was missing.','']
    for key,(id,*_) in refs.items():
        lines.append(f'- {key} · [{credits[id]} on Mapillary](https://www.mapillary.com/app/?pKey={id})')
    (photo/'CREDITS.md').write_text('\n'.join(lines)+'\n')
print('Sheets:',len(names),'pairs and one overview')

closeups=['LightPost','SignDirections','LampTwin','LampOne','ManholeLid','FenceIron','Kiosk','Steps']
details=Image.new('RGB',(4*504+14,2*540+15),paper)
labels=ImageDraw.Draw(details)
for i,key in enumerate(closeups):
    x=14+(i%4)*504
    y=14+(i//4)*540
    path=views/'Steps.jpg' if key=='Steps' else src/f'{key}Detail.jpg'
    details.paste(resize(Image.open(path),490),(x,y))
    labels.text((x,y+498),key if key!='Steps' else 'MetroArch',ink,font(18))
details.save(views/'Details.jpg',quality=95,subsampling=0)
