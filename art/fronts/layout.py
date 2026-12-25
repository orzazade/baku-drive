"""A 24 m frontage, or a wrap-around 4 x 4 repeat, from the role table alone."""
import random

def layout(table,far=False):
    bay=table['bay']
    count=4 if far else round(24/bay)
    width=bay if far else 24/count
    assert .88<=width/bay<=1.12
    floors=4 if far else table['floors'][1] if table['floors'][1]<=7 else table['floors'][0]
    if not far: floors-=1
    rng=random.Random(153)
    parts=table['pieces']
    def choices(role):
        return [p for p in parts if p['role']==role]
    def pick(role,avoid=(),top=False):
        items=[p for p in choices(role) if p['part'] not in avoid and p.get('last',False)==top]
        assert items,(role,avoid)
        return rng.choices(items,[p['weight'] for p in items])[0]['part']
    h=table['floor']
    previous=[]
    for j in range(1 if far else 0,floors+1):
        row=[]
        y=table['ground']+(j-1)*h if j else 0
        if far: y=(j-1)*h
        for i in range(count):
            x=(i+.5-count/2)*width
            if not j:
                role=['shop','low','door','low','shop','shop','low','door','low'][i]
            elif j==floors and not far and any(p.get('last') for p in parts):
                role='window'
            else:
                balconies=(1,3) if table['kit']!='Glass' else (3,)
                role='balcony' if i%4 in balconies else 'window'
            avoid=row[-1:]+(row[:1] if far and i==count-1 else [])
            if role=='shop':
                avoid+= [p for p in row if any(k['part']==p for k in choices('shop'))]
            last=not far and j==floors and any(p.get('last') for p in parts)
            if role in ('window','balcony'):
                available=[p['part'] for p in choices(role) if p.get('last',False)==last]
                for candidate in (row[-2:-1]+previous[i:i+1]):
                    if set(available)-set(avoid)-{candidate}: avoid.append(candidate)
            key=pick(role,avoid,last)
            row.append(key)
            yield key,x,y,width/bay
            if j==1 and not far and choices('band'):
                yield pick('band'),x,y,width/bay
            if j==floors and not far:
                yield pick('top'),x,y+h,width/bay
            if table['kit']!='Glass' and role=='window' and (j*3+i)%5==1 and not last:
                yield choices('hang')[0 if j%3 else 2]['part'],x+width*.341,y+.32,width/bay
        previous=row
        if not far and j:
            for s in (-1,1):
                yield pick('corner'),s*(12-.22),y,1
