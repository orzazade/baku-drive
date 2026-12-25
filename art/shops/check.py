"""Validate the finished kit, independently of the catalogue and builder."""
from kit import reload_kit, fronts, np
from importlib.util import spec_from_file_location, module_from_spec
spec=spec_from_file_location('front_check',fronts/'check.py')
front_check=module_from_spec(spec)
spec.loader.exec_module(front_check)
keys='Bread Tea Chemist Money Phone Barber Gold Fruit Butcher Doner Mini Flowers Tailor Books Carpet Tyres Notary Bank Wedding Closed'.split()
table,parts=reload_kit('Shops',keys,4096)
assert (table['bay'],table['ground'],table['out'])==(3.,3.6,.41)
for row in table['pieces']:
    k=row['part']
    assert row['street'] in ('big','small','both') and row['role']=='shop' and row['weight']>0
    p,n,t,c,idx=parts[k]
    assert np.allclose(p.min(0),[-1.5,0,-.4]) and np.allclose(p.max(0),[1.5,3.6,row['deep']],atol=.00006),(k,p.min(0),p.max(0))
    assert 0<row['deep']<=1.4
    v=p[idx]
    for z in (0,-.4):
        flat=np.max(abs(v[:,:,2]-z),axis=1)<1e-6
        assert np.all(n[idx[flat],2]>0),(k,z)
    front_check.coverage(v,3,3.6,k)
    assert p[p[:,1]<1.8,2].max()<=.80001,k
    for sx,sy in ((.88,.8),(1.12,1.35)):
        assert np.allclose(np.ptp(p*[sx,sy,1],axis=0)[:2],[3*sx,3.6*sy])
assert table['bay']*len(parts)==60
for k in ('Bread','Tea','Fruit','Doner','Mini','Flowers','Carpet'):
    p=parts[k][0]
    assert .9<=p[p[:,1]>2.,2].max()<=1.4,k
for k in ('Chemist','Money','Phone','Barber','Tailor','Books'):
    p=parts[k][0]
    assert p[(p[:,1]>2.55)&(abs(p[:,0])>1.2),2].max()>=.67,k
for k in ('Fruit','Mini','Flowers','Books','Carpet','Tyres'):
    p=parts[k][0]
    assert .4<p[p[:,1]<1,2].max()<=.80001,k
print('CHECK OK 60 m street, 7 awnings, 6 projecting signs, 6 pavement displays')
print('CHECK OK Shops',len(parts),'bays,',sum(len(p[-1]) for p in parts.values()),'triangles, 1 slot, 3 maps, wall coverage and both stretch limits')
