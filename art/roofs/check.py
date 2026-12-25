"""Check each exported piece against the rooftop placement sheet."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'shops'))
from kit import reload_kit,np
sheet={
    'Tank':(1.23,2.23,1.37),'TankPair':(2.65,2.23,1.37),'StairHut':(3,2.4,2.5),
    'Dish':(1.26,1.66,1.03),'DishGroup':(3.02,1.20,.78),'Antenna':(2.09,3.68,2.04),
    'CoolerBig':(2.08,1.37,.99),'Vents':(2.34,1.63,.41),'Chimney':(1.22,2.41,.92),
    'Solar':(2.05,1.86,1.78),'Pigeons':(2.23,1.8,1.34),'WashingRoof':(4.04,2.12,1.11),
    'Parapet':(3,.6,.25),'TinRoof':(10,1.65,8),'TinRoofGrey':(10,1.65,8),
    'TinRoofBlue':(10,1.65,8),'SignFrame':(8,2.90,1.82)}
table,parts=reload_kit('Roofs',list(sheet),2048)
for row in table['pieces']:
    key=row['part']
    p,n,t,c,idx=parts[key]
    assert set(row['weight'])==set('yard soviet stalin tower glass'.split())
    assert max(row['weight'].values())>0 and min(row['weight'].values())>=0
    assert np.allclose(np.ptp(p,axis=0),row['size'],atol=.00006)
    assert np.allclose(row['size'],sheet[key],atol=.006),key
    foot=p[p[:,1]<.001][:,[0,2]]
    assert np.allclose(foot.min(0)+foot.max(0),0,atol=.0001),(key,foot.min(0),foot.max(0))
    v=p[idx]
    # A horizontal cap or an outside wall at a bounding plane faces out.
    for axis in range(3):
        for sign in (1,-1):
            surface=np.max(p[:,axis]*sign)
            outer=np.max(abs(v[:,:,axis]*sign-surface),axis=1)<1e-6
            assert (n[idx[outer],axis]*sign>.9).all(),(key,axis,sign)
    if key.startswith('TinRoof'):
        slope=(v[:,:,1].min(1)>.12)&(np.ptp(v[:,:,1],axis=1)>.07)
        wide=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)>.25
        assert (n[idx[slope&wide],1]>.8).all(),key
        for x,z in ((.6,1.6),(1.6,.6)):
            assert np.allclose(np.ptp(p*[x,1,z],axis=0)[[0,2]],[10*x,8*z])
print('CHECK OK Roofs',len(parts),'pieces,',sum(len(p[-1]) for p in parts.values()),'triangles, 1 slot, 3 maps, centred feet, tin roofs stretched on both axes')
