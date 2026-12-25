"""Build the kit overview. Private comparison strips are optional and never go into git."""
import json,sys,subprocess
from pathlib import Path

root=Path(__file__).resolve().parent
views=root/'views'
private=root/'target/photo'
names=[item['name'] for item in json.loads((root/'places.json').read_text())]
labels=['Ismailiyya','City Hall','Philharmonic','Nizami Museum','Opera Theatre','Drama Theatre',
        'Palace of the Shirvanshahs','Muhammad Mosque','Juma Mosque','Sabunchu Station',
        'Central Station','Taza Pir Mosque']
def montage(paths,out,layout,size,labels=None):
    args=['magick','montage','-background','#18212a','-fill','#f1e6cd',
          '-font','/System/Library/Fonts/Avenir Next.ttc','-pointsize','23']
    for j,path in enumerate(paths):
        if labels:args+=['-label',labels[j]]
        args.append(str(path))
    subprocess.run([*args,'-tile',layout,'-geometry',size,'-quality','92',str(out)],check=True)
    print('Wrote',out)

montage([views/(k+'.jpg') for k in names],views/'Places.jpg','3x','600x400+6+6',labels)
if '--compare' in sys.argv:
    for name in names:
        ref=private/(name+'.jpg')
        montage([ref,views/(name+'.jpg'),views/(name+'Street.jpg'),views/(name+'Near.jpg')],
                private/(name+'Compare.jpg'),'4x1','520x360+3+3',['Reference','Model','15 m','4 m'])
