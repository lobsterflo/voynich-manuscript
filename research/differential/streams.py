"""D2 projected edit streams. Flo's Lobster. See D2.md."""
from collections import Counter
from math import log2,isclose
from pathlib import Path
from random import Random
from statistics import median
from string import ascii_lowercase as ABC
import json,platform,sys
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import words as w
from words import demo,digest,ROS


def metadata():
    return dict(author="Flo's Lobster",python=platform.python_version(),platform=platform.platform(),
                numpy=np.__version__,adapter=digest(Path(__file__)),protocol=digest(HERE/'D2.md'),
                codec=digest(HERE/'demo.py'),helpers=digest(HERE/'words.py'))


def project(a,b):
    e=demo.encode(a,b)
    assert demo.decode(a,e)==b
    p,n,u=e
    return (5 if a==b else min(p,4), u[:1], a[p:p+1] if n else '')


def quartets(row,rng=None):
    if rng is None:
        yield from zip(row,row[1:],row[2:],row[3:])
    else:
        for start in range(2):
            pairs=list(zip(row[start::2],row[start+1::2]))
            rng.shuffle(pairs)
            for left,right in zip(pairs,pairs[1:]):
                yield left+right


def size(a):
    return int(len(a)>3)+int(len(a)>5)


def event(a,b,c,d):
    return ((size(c),size(d)),(size(a),size(b)),a[0],b[0],project(a,b),project(b,c),project(c,d))


def features(obs,i):
    target,prior,a,b,left,middle,y=obs
    core=(target,prior,a==b)
    keys=[(),(target,),(target,prior),core]
    if i:
        x,z=(b,a) if i==1 else (a,b)
        keys.extend([core+(x,),core+(x,z)])
    return y[i],keys+[('E',target,left[i]),('J',target,middle[i])]


def fit(rows):
    lookup={}
    for x,keys in rows:
        for k in keys:
            h=lookup.get(k)
            if h is None: h=lookup[k]={None:0}
            h[None]+=1
            h[x]=h.get(x,0)+1
    return lookup


def probability(lookup,keys,x,n):
    q=1/n
    result=[]
    for j,k in enumerate(keys):
        h=lookup.get(k)
        p=q if not h else (h.get(x,0)+16*q)/(h[None]+16)
        if j<len(keys)-2: q=p
        if j==1 or j>=len(keys)-3: result.append(p)
    return result


def scores(folds,i):
    data=[[features(obs,i) for obs in fold] for fold in folds]
    totals=Counter(); wins=Counter()
    contrasts={'E_B':('B','E'),'E_R':('R','E'),'J_R':('R','J')}
    for f,test in enumerate(data):
        lookup=fit(obs for j,fold in enumerate(data) if j!=f for obs in fold)
        loss=Counter()
        for x,keys in test:
            probs=probability(lookup,keys,x,27 if i else 6)
            for arm,p in zip('BREJ',probs): loss[arm]-=log2(p)
        totals.update(loss)
        for k,(a,b) in contrasts.items(): wins[k]+=int(loss[a]>loss[b])
    n=sum(map(len,data))
    return dict(bits={k:v/n for k,v in totals.items()},wins=dict(wins),
                gains={k:(totals[a]-totals[b])/n for k,(a,b) in contrasts.items()})


def prepare(folds,kind=None,rng=None):
    batches=[]; counts=Counter()
    for fold in folds:
        batch=[]; contributing=0
        for group in fold:
            contributing+=int(any(len(row)>=4 for row in group))
            if kind in (0,1): group=w.surrogate(group,kind,rng)
            for row in group:
                counts['runs']+=1; counts['words']+=len(row)
                for a,b in zip(row,row[1:]):
                    p,u,v=project(a,b)
                    counts['edits']+=1; counts['nonidentity']+=int(p!=5); counts['zero']+=int(p==0)
                    for label,x,z in [('I',u,b),('D',v,a)]:
                        counts[label+'_nonempty']+=int(bool(x)); counts[label+'_initial']+=int(x==z[0])
                before=len(batch)
                batch.extend(event(*q) for q in quartets(row,rng if kind==2 else None))
                assert len(batch)-before==max(0,len(row)-3)
        assert contributing>=5
        batches.append(batch)
    counts['targets']=sum(map(len,batches))
    assert counts['targets']>=1000 and counts['words']-counts['runs']==counts['edits']
    return dict(counts=dict(counts),channels={k:scores(batches,i) for i,k in enumerate('PID')})


def compare(folds):
    result={'observed':prepare(folds)}
    for kind,name in enumerate(('permuted','mechanical','pairs')):
        runs=[prepare(folds,kind,Random(142200+3*r+kind)) for r in range(5)]
        assert all(z['counts']['targets']==result['observed']['counts']['targets'] for z in runs)
        result[name]={k:{m:[fn([z['channels'][k]['gains'][m] for z in runs]) for fn in (min,median,max)]
                         for m in ('E_B','E_R','J_R')} for k in 'PID'}
    return result


def synthetic(arm):
    rng=Random(142190+arm)
    def word(): return ''.join(rng.choice(ABC[:8]) for _ in range(6))
    def row():
        if arm: return [word() for _ in range(10)]
        pos=rng.randrange(1,5); letter=rng.randrange(8); offset=rng.randrange(1,8)
        out=[]
        for _ in range(5):
            a=word(); a=a[:pos]+ABC[letter]+a[pos+1:]
            b=a[:pos]+ABC[(letter+offset)%8]+a[pos+1:]
            assert project(a,b)==(pos,b[pos],a[pos])
            out.extend((a,b));pos=pos%4+1;letter=(letter+1)%8
        return out
    return w.split([[row() for _ in range(100)] for _ in range(15)])


def calibration():
    assert digest(ROS/'transfer.py')=='18ce1133533d65ca8b781137dd33f542458485789a90dadbc5e1778b02944616'
    import transfer
    positive,independent=[prepare(synthetic(i)) for i in range(2)]
    groups=[list(w.runs(ws[:1500])) for ws in transfer.inputs()]
    assert len(groups)==15 and all(len(g)==1 for g in groups)
    french=compare(w.split([[g[0][j:j+10] for j in range(0,len(g[0]),10)] for g in groups]))
    gate={}
    for k in 'PID':
        pos=positive['channels'][k]; null=independent['channels'][k]
        gate[k]=all(pos['gains'][m]>.05 and pos['wins'][m]==3 and null['gains'][m]<=.02 for m in ('E_B','E_R'))
    return dict(metadata(),positive=positive,independent=independent,french=french,gate=gate,
                comparator=digest(ROS/'transfer.py'))


def development():
    path=HERE/'streams_cal.json'; cal=json.loads(path.read_text())
    assert cal['gate']==dict.fromkeys('PID',True)
    assert all(cal[k]==v for k,v in metadata().items() if k!='platform')
    assert digest(ROS/'preview_v2.py')=='273be40b90278e403a866be3d7d99e4ab0f84d2ff4882af116e23cd0f1ea0727'
    assert digest(ROS.parent/'program/seal_v2.py')=='a0125fa6818586c41dbc9be860545c970cc783511f15307aa670307ade1dc3bd'
    import preview_v2 as entry,preview
    def analyse(rows,certain):
        assert len(rows)==81 and certain==136393
        order=sorted(rows,key=str); Random(14175).shuffle(order)
        groups=[rows[g] for g in order]
        assert sum(len(x) for g in groups for run in g for x in run)==certain
        data=compare(w.split(groups));lead={}
        for k in 'PID':
            z=data['observed']['channels'][k]
            french=cal['french']['observed']['channels'][k]['gains']
            lead[k]=all(z['wins'][m]==3 and z['gains'][m]>max(0,french[m],*(data[c][k][m][2] for c in ('permuted','mechanical','pairs'))) for m in ('E_B','E_R'))
        return dict(metadata(),calibration=digest(path),lead=lead,certain_components=certain,**data)
    preview.frames,preview.analyse=w.runs,analyse
    entry.run()


def check():
    assert digest(HERE/'words.py')=='aa1f7e7fadc0a838d010e2f98dcbe2afe6828aa806111d0529a40197fd425e28'
    w.check()
    assert project('ab','ab')==(5,'','') and project('abc','axbc')==(1,'x','')
    assert project('abc','ac')==(1,'','b') and project('abcde','abcdef')==(4,'f','')
    assert project('ax','bx')==(0,'b','a')
    for n in range(20):
        for rng in (None,Random(1)):
            z=list(quartets(list(range(n)),rng)); assert len(z)==max(0,n-3)
            assert all(len(set(q))==4 and q[0]+1==q[1] and q[2]+1==q[3] for q in z)
    for i,alphabet in enumerate((list(range(6)),[*ABC,''],[*ABC,''])):
        x,keys=features(event('abc','axc','xy','xz'),i)
        lookup=fit([(x,keys)])
        sums=[probability(lookup,keys,v,len(alphabet)) for v in alphabet]
        assert len(sums[0])==4 and all(isclose(sum(col),1) for col in zip(*sums))
        b,r,e,j=probability(lookup,keys,x,len(alphabet))
        assert isclose(b,(1+16*((1+16/len(alphabet))/17))/17) and isclose(e,(1+16*r)/17) and e==j
        assert features(event('abc','axc','xy','xa'),i)[1]==keys


if __name__=='__main__':
    if not __debug__ or platform.python_version()!='3.12.3' or platform.python_implementation()!='CPython' or np.__version__!='2.4.6':
        raise SystemExit('Use locked CPython with assertions')
    check()
    if not sys.argv[1:]: print('Stream fixtures passed')
    elif sys.argv[1:]==['--calibration']: print(json.dumps(calibration(),sort_keys=True,indent=2,allow_nan=False))
    elif sys.argv[1:]==['--development']:
        try: development()
        except Exception: raise SystemExit('Blocked; no data released') from None
    else: raise SystemExit('Unknown arguments')
