"""M2 matched interior targets. Flo's Lobster."""
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
import json, math, sys
D = Path(__file__).resolve().parent
M = D.parent/'multilingual'
sys.path.insert(0,str(M))
import run as m
import validate as audit


def flags(a,b):
    if a == b: return 4
    if min(len(a),len(b)) < 3: return 0
    return int(a[:3]==b[:3]) + 2*(a[-3:]==b[-3:])


def shuffle(row,kind,rng,mat):
    n=len(row); order=list(range(n)); pools=defaultdict(list)
    for i,w in enumerate(row): pools[len(w)].append(i)
    links=[mat[i][i+2] for i in range(n-2)]
    for _ in range(19):
        if kind==0:
            order=list(range(n)); rng.shuffle(order)
        elif kind==1:
            for slots in pools.values():
                perm=slots.copy(); rng.shuffle(perm)
                for i,j in zip(slots,perm): order[i]=j
            assert all(len(row[i])==len(row[j]) for i,j in enumerate(order))
        else:
            for _ in range(5*n):
                i=rng.randrange(n); j=rng.randrange(n-1); j+=j>=i
                order[i],order[j]=order[j],order[i]
                for t in (i-2,i,j-2,j):
                    if 0<=t<n-2 and mat[order[t]][order[t+2]]!=links[t]:
                        order[i],order[j]=order[j],order[i]; break
            assert [mat[a][b] for a,b in zip(order,order[2:])]==links
        yield order


def gain(rows,rng=None):
    folds=[Counter() for _ in range(5)]; total=Counter()
    for _,f,row in rows:
        words=row.copy()
        if rng: rng.shuffle(words)
        for i,w in enumerate(words):
            x=(w[0],w[-1],min(7,len(w)))
            for key in (x,None): folds[f][key,i%2]+=1
    for fold in folds: total.update(fold)
    bits=0
    for fold in folds:
        train=total-fold
        def prob(x,y): return (train[x,y]+1)/(train[x,0]+train[x,1]+2)
        for (x,y),count in fold.items():
            if x is not None: bits+=count*math.log2(prob(x,y)/prob(None,y))
    return bits/(total[None,0]+total[None,1])


def add(counts,order,mat):
    for t in range(5,len(order)):
        for k in range(5): counts[k][mat[order[t]][order[t-k-1]]]+=1


def interior(text): return [(g,f,r[1:-1]) for g,f,r in text if len(r)>=8]


def measure(text):
    rows=interior(text)
    assert len({g for g,_,_ in rows})>=5 and {f for _,f,_ in rows}==set(range(5))
    words=sum(len(r) for _,_,r in rows); n=words-5*len(rows)
    rng=[Random(142320+k) for k in range(4)]
    counts=[[[0]*5 for _ in range(5)] for _ in range(4)]; moved=[0]*3
    for _,_,r in rows:
        mat=[[flags(a,b) for b in r] for a in r]
        add(counts[3],range(len(r)),mat)
        for k in range(3):
            for order in shuffle(r,k,rng[k],mat):
                moved[k]+=sum(r[i]!=r[j] for i,j in enumerate(order))
                add(counts[k],order,mat)
    out=dict(n=n,words=words,runs=len(rows),bits=gain(rows),
             shuffled_bits=sum(gain(rows,rng[3]) for _ in range(19))/19)
    for k,name in enumerate(('local','length','links','observed')):
        reps=19 if k<3 else 1
        assert all(sum(x)==n*reps for x in counts[k])
        out[name]={field:[sum(v for j,v in enumerate(x) if j&bit) for x in counts[k]]
                   for bit,field in [(1,'prefix'),(2,'suffix'),(4,'identity')]}
        if k<3: out[name]['changed']=moved[k]/(19*words)
    for field in ('prefix','suffix','identity'):
        assert out['links'][field][1]==19*out['observed'][field][1]
    return out


def analyse(rows,certain):
    import seal
    assert certain==136393
    prior=json.loads((M/'results.json').read_text()); audit.verify(prior)
    data=m.sources.verified(); he=data.pop('hebrew')
    data['hebrew']=[he[i] for i in (0,1,2,4,5)]
    data['hebrew_alt']=[he[i] for i in (0,3,2,4,5)]
    data['hebrew_fold']=data['hebrew']; data['latin_reduced']=data['latin_alc']
    inputs={}
    for s in 'AB':
        base=m.manuscript(rows,s); inputs[s]={'H':base}
        for name,books in data.items():
            trans={'latin_reduced':m.NOVOWELS,'hebrew_fold':m.FINALS}.get(name)
            inputs[s][name]=m.layout(base,books,0 if s=='A' else 6000,trans)
        assert inputs[s].keys()==prior['panels'][s].keys()
        for name,text in inputs[s].items():
            assert m.edges(text,seal.B)==prior['panels'][s][name]['observed']
    return dict(panels={s:{k:measure(t) for k,t in panels.items()} for s,panels in inputs.items()},
                prior=m.p.digest(M/'results.json'),protocol=m.p.digest(D/'PROTOCOL.md'),
                scorer=m.p.digest(Path(__file__)))


def check():
    m.check()
    assert flags('a','a')==4 and not flags('ab','abc') and flags('abcxdef','abcydef')==3
    assert not interior([(0,0,['a']*7)])
    row=['aaax','bbbx','aaay','bbby','aaaz','bbbz']
    t=[(i,i,['s']+row+['e']) for i in range(5)]
    x=measure(t); assert x['n']==5 and x['observed']['prefix']==[0,5,0,5,0]
    assert x['bits']>0 and x['observed']['suffix']==[0]*5
    assert measure([(i,i,['x']*9) for i in range(5)])['observed']['identity']==[10]*5


if __name__=='__main__':
    if not __debug__ or sys.version_info[:3]!=(3,12,3): raise SystemExit('Locked environment required')
    check()
    if not sys.argv[1:]: print('M1 and M2 fixtures passed')
    elif sys.argv[1:]==['--development']:
        try:
            m.p.collect,m.p.analyse=m.collect,analyse
            m.entry.run()
        except Exception: raise SystemExit('Blocked without releasing inputs') from None
    else: raise SystemExit('Unknown arguments')
