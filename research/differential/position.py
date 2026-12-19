"""D3: descriptive position-only preview. Flo's Lobster. See POSITION.md."""
from pathlib import Path
from random import Random
from statistics import median
from math import isclose
import json,platform,sys
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import streams as s
from streams import digest,w,ROS


def position(a,b):
    if a==b: return 5
    k=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
    return min(k,4)


def obs(a,b,c,d):
    return ((s.size(c),s.size(d)),(s.size(a),s.size(b)),a[0],b[0],
            (position(a,b),),(position(b,c),),(position(c,d),))


def prepare(folds,kind=None,rng=None):
    batches=[]; all_edits=[0]*6; targets=[0]*6; words=runs=0
    for fold in folds:
        batch=[]
        assert sum(any(len(row)>=4 for row in g) for g in fold)>=5
        for g in fold:
            if kind in (0,1): g=w.surrogate(g,kind,rng)
            for row in g:
                words+=len(row);runs+=1
                if kind is None:
                    for a,b in zip(row,row[1:]):
                        p=position(a,b)
                        assert p==(5 if a==b else min(w.demo.encode(a,b)[0],4))
                        all_edits[p]+=1
                start=len(batch)
                for q in s.quartets(row,rng if kind==2 else None):
                    event=obs(*q); targets[event[-1][0]]+=1; batch.append(event)
                assert len(batch)-start==max(0,len(row)-3)
        batches.append(batch)
    assert sum(targets)>=1000
    score=s.scores(batches,0)
    if kind is not None: return score['gains']
    assert sum(all_edits)==words-runs
    return dict(words=words,runs=runs,all_edits=all_edits,targets=targets,score=score)


def compare(folds):
    data={'observed':prepare(folds)}
    for kind,name in enumerate(('permuted','mechanical','pairs')):
        runs=[prepare(folds,kind,Random(142200+3*r+kind)) for r in range(5)]
        data[name]={m:[fn([r[m] for r in runs]) for fn in (min,median,max)] for m in ('E_B','E_R','J_R')}
    return data


def equal(a,b):
    if isinstance(a,dict): return a.keys()==b.keys() and all(equal(a[k],b[k]) for k in a)
    if isinstance(a,list): return len(a)==len(b) and all(equal(x,y) for x,y in zip(a,b))
    if isinstance(a,float): return isclose(a,b,abs_tol=1e-10,rel_tol=0)
    return a==b


def check():
    assert digest(HERE/'streams.py')=='c1ffeed7b74b64faf11245e5fe0d0d85deb85fc57cb7d42e694d2fd2308e620b'
    assert digest(HERE/'streams_cal.json')=='b71d1a4f3a81880ca716fb588a33c52722862788260aeac73afdeb5fc5fb1fe6'
    assert digest(ROS/'preview_v2.py')=='273be40b90278e403a866be3d7d99e4ab0f84d2ff4882af116e23cd0f1ea0727'
    assert digest(ROS.parent/'program/seal_v2.py')=='a0125fa6818586c41dbc9be860545c970cc783511f15307aa670307ade1dc3bd'
    s.check()
    cal=json.loads((HERE/'streams_cal.json').read_text())
    assert cal['gate']==dict(P=True,I=False,D=False) and cal['comparator']==digest(ROS/'transfer.py')
    for i,k in enumerate(('positive','independent')):
        assert equal(prepare(s.synthetic(i))['score'],cal[k]['channels']['P'])
    import transfer
    groups=[list(w.runs(ws[:1500])) for ws in transfer.inputs()]
    assert len(groups)==15 and all(len(g)==1 for g in groups)
    fr=compare(w.split([[g[0][j:j+10] for j in range(0,len(g[0]),10)] for g in groups]))
    old=cal['french']; result=fr['observed']
    assert equal(result['score'],old['observed']['channels']['P'])
    assert result['all_edits'][0]==19194 and result['all_edits'][5]==13
    assert all(equal(fr[k],old[k]['P']) for k in ('permuted','mechanical','pairs'))
    return result


def development(fr):
    import preview_v2 as entry,preview
    def analyse(rows,certain):
        assert len(rows)==81 and certain==136393
        order=sorted(rows,key=str); Random(14175).shuffle(order)
        data=compare(w.split([rows[g] for g in order]))
        r=data['observed']; assert r['words']==27006 and r['runs']==3931 and r['all_edits'][5]==218
        z=r['score']
        lead=all(z['wins'][m]==3 and z['gains'][m]>max(0,fr['score']['gains'][m],*(data[k][m][2] for k in ('permuted','mechanical','pairs'))) for m in ('E_B','E_R'))
        return dict(data,lead=lead,french=fr,adapter=digest(Path(__file__)),protocol=digest(HERE/'POSITION.md'),
                    scorer=digest(HERE/'streams.py'),calibration=digest(HERE/'streams_cal.json'),certain=certain)
    preview.frames,preview.analyse=w.runs,analyse
    entry.run()


if __name__=='__main__':
    if not __debug__ or platform.python_version()!='3.12.3' or platform.python_implementation()!='CPython' or np.__version__!='2.4.6':
        raise SystemExit('Use locked CPython with assertions')
    fr=check()
    if not sys.argv[1:]: print('All D2 P benchmarks reproduced')
    elif sys.argv[1:]==['--development']:
        try: development(fr)
        except Exception: raise SystemExit('Blocked; no data released') from None
    else: raise SystemExit('Unknown arguments')
