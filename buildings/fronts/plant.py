"""Three planted mistakes; check.py must refuse each one. After a build: legion.py plant.py (or run.zsh plant.py)."""
import sys
import numpy as np
import check,mesh

real=check.load
def torn(q):
    # One triangle of a thin column is gone.
    p,n,t,c,i=q['StalinEyvan']
    mid=p[i].mean(1)
    j=np.flatnonzero((mid[:,2]>.95)&(abs(mid[:,1]-1.9)<.4)&(abs(abs(mid[:,0])-.415)<.08))[0]
    i=np.delete(i,j,0)
    keep=np.unique(i)
    new=np.zeros(len(p),int)
    new[keep]=np.arange(len(keep))
    q['StalinEyvan']=(p[keep],n[keep],t[keep],c[keep],new[i])
def double(q):
    # A closed block whose front lies in the front of the gate's outer moulding.
    p,n,t,c,i=q['StalinGate']
    mesh.make_part()
    mesh.box('stone',-1.53,2,.19,.03,.5,.05)
    a=mesh.data()
    q['StalinGate']=tuple(np.concatenate(z) for z in zip((p,n,t,c),a[:4]))+(np.concatenate([i.astype(int),a[4].astype(int)+len(p)]),)
def step(q):
    # The corner of the eave sits 2 mm too high.
    p,n,t,c,i=q['StalinCrownCornerB']
    p=p.copy()
    p[p[:,1]>.5,1]-=.002
    q['StalinCrownCornerB']=(p,n,t,c,i)
bad=0
for fault,word in ((torn,'open body'),(double,'two faces in one plane'),(step,'run in this street')):
    def load(name):
        doc,parts,pics=real(name)
        parts=dict(parts)
        fault(parts)
        return doc,parts,pics
    check.load=load
    if fault is step:
        # Its own height would be noticed first; the joint is what is tried here.
        spec=next(s for s in check.json.loads(check.Path('Stalin.json').read_text())['pieces'] if s['part']=='StalinCrownCornerB')
        run=lambda: check.rich_piece(spec,load('Stalin')[1],3.2,.41)
    else: run=lambda: check.check('Stalin')
    try: run()
    except AssertionError as e:
        ok=word in str(e)
        print('refused' if ok else 'refused for another reason',fault.__name__,str(e)[:150])
        bad+=not ok
    else:
        print('NOT SEEN',fault.__name__)
        bad+=1
sys.exit(bad)
