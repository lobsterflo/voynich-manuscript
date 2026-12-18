"""U2 unseen-word prediction. Flo's Lobster."""
from collections import Counter,defaultdict
from math import log2
from pathlib import Path
from random import Random
import sys,json
D=Path(__file__).resolve().parent
R=D.parent
sys.path.insert(0,str(R/'unit_sensitivity'))
import probe as u
p,m=u.p,u.m
ARMS=('bpe16','bpe50','rand16','rand50')
MODELS=('R','S')+ARMS


def controls(rows,kind):
    rng=Random(142600+kind); cols=defaultdict(list)
    if kind==0:
        for _,f,r in rows:
            for w in r:
                for i,c in enumerate(w): cols[f,len(w),i].append(c)
        for v in cols.values(): rng.shuffle(v)
    def make(w,f):
        if kind==0: return ''.join(cols[f,len(w),i].pop() for i in range(len(w)))
        return ''.join(chr(97+4*j+rng.randrange(4)) for j in range(3) for _ in range(2))
    result=[(g,f,[make(w,f) for w in r]) for g,f,r in rows]
    assert not any(cols.values())
    if kind==0:
        def profile(t): return Counter((f,len(w),i,c) for _,f,r in t for w in r for i,c in enumerate(w))
        assert profile(rows)==profile(result)
    return result


def encoders(train,test,f):
    # Index every visible prefix for rule replay at zero additional training weight.
    extra=test.copy(); targets={}; enc={}
    for w in sorted(train.keys()|test.keys()):
        for i in range(1,len(w)): extra[w[:i]]+=0
    for n,z,saved,_ in u.learn(train,extra,f):
        targets[n]=saved; enc['bpe'+str(n)]=z
    for n,z,_,_ in u.learn(train,extra,f,targets): enc['rand'+str(n)]=z
    return enc


def keys(prefix,remaining,enc):
    pos=(min(3,len(prefix)),min(3,remaining))
    raw=[('R',prefix[-i:] if i else '') for i in range(min(3,len(prefix))+1)]
    return raw+[('S',pos,prefix[-3:])]+[(k,pos,enc[k][prefix][-1] if prefix else '') for k in ARMS]


def fit(train,enc):
    table=defaultdict(Counter)
    for w,n in train.items():
        for i,c in enumerate(w):
            for key in keys(w[:i],len(w)-i-1,enc):
                table[key][c]+=n; table[key][None]+=n
    return table


def loss(w,table,enc):
    alpha=table['R','']; size=len(alpha); bits=[0.0]*6
    w=''.join(c if c in alpha else '\0' for c in w)
    for i,c in enumerate(w):
        ks=keys(w[:i],len(w)-i-1,enc); prob=1/size
        def update(key,q):
            h=table.get(key)
            return (h[c]+16*q)/(h[None]+16) if h else q
        for key in ks[:-5]: prob=update(key,prob)
        bits[0]-=log2(prob); slot=update(ks[-5],prob); bits[1]-=log2(slot)
        for j,key in enumerate(ks[-4:]): bits[2+j]-=log2(update(key,slot))
    return bits


def inventory(train,z):
    roles=[set() for _ in range(3)]; frames=defaultdict(set)
    for w in train:
        t=z[w]
        if len(t)==3:
            for j,c in enumerate(t): roles[j].add(c); frames[j,t[:j]+t[j+1:]].add(c)
    return roles,frames


def exchange(t,inv):
    roles,frames=inv
    return [int(all(c in roles[j] for j,c in enumerate(t)))]+[
        int(c in roles[j] and len(frames.get((j,t[:j]+t[j+1:]),()))>=2) for j,c in enumerate(t)]


def measure(rows,old=None):
    sizes=Counter(); scores={k:Counter() for k in MODELS}; support=defaultdict(set)
    for f in range(5):
        train=Counter(w for _,a,r in rows if a!=f for w in r)
        test=Counter(w for _,a,r in rows if a==f for w in r)
        new={w:n for w,n in test.items() if w not in train}; assert new
        sizes.update(types=len(new),tokens=sum(new.values()),all_tokens=sum(test.values()),all_types=len(test))
        alpha=set(''.join(train)); extra=test.copy()
        for w in new:
            mapped=''.join(c if c in alpha else '\0' for c in w)
            extra[mapped]+=0
            sizes['unknown']+=mapped.count('\0')
        enc=encoders(train,extra,f); table=fit(train,enc)
        groups=defaultdict(set)
        for g,a,r in rows:
            if a==f:
                for w in r:
                    if w in new: groups[w].add(g); support['all'].add(g)
        for k,z in enc.items():
            q=scores[k]; inv=inventory(train,z)
            for corpus,name in ((train,'training'),(test,'units')):
                q[name]+=sum(n*len(z[w]) for w,n in corpus.items())
            for w in new:
                if len(z[w])!=3: continue
                support[k].update(groups[w]); q['triples']+=1
                for key,val in zip(('roles','first','middle','last'),exchange(z[w],inv)):
                    q[key]+=val
        sums=[0.]*6
        for w,n in new.items():
            for i,b in enumerate(loss(w,table,enc)):
                sums[i]+=b; scores[MODELS[i]]['token_bits']+=b*n
        for i,k in enumerate(MODELS):
            scores[k]['type_bits']+=sums[i]
            if i: scores[k]['wins']+=int(sums[i]<sums[int(i>1)])
    assert len(support['all'])>=5
    for k in ARMS:
        if old is not None:
            for a in ('training','units'): assert scores[k][a]==old[k][a]
        if len(support[k])<5:
            for a in ('triples','roles','first','middle','last'): scores[k].pop(a,None)
    return dict(sizes=sizes,scores=scores)


def analyse(rows,certain):
    old=json.loads((R/'unit_sensitivity/results.json').read_text())
    assert m.p.digest(R/'unit_sensitivity/results.json')=='e250df9dd9f0f1f5352a4f8f126b4974f5ef67c2f61bc0336c533758b97741d8'
    assert m.p.digest(Path(u.__file__))==old['scorer']
    p.measure=lambda t:t
    panels=p.analyse(rows,certain)['panels']
    for st,group in panels.items():
        real=group['H']
        for name in list(group): group[name]=measure(group[name],old['panels'][st][name])
        for i,k in enumerate(('columns','machine')): group[k]=measure(controls(real,i))
    return dict(panels=panels,u1=m.p.digest(R/'unit_sensitivity/results.json'),
                scorer=m.p.digest(Path(__file__)),protocol=m.p.digest(D/'PROTOCOL.md'))


def check():
    u.check()
    t=['abc','axc','qyr']; z={w:tuple(w) for w in t}
    assert exchange(tuple('ayc'),inventory(t,z))==[1,0,1,0]
    train=Counter({chr(1000+i)+'z':1 for i in range(65)})
    enc=encoders(train,Counter({'\0':1}),0); w=chr(1000)+'z'
    assert len(enc['bpe16'][w])==1 and keys(w[0],0,enc)[-4][-1]==w[0]
    table=fit(train,enc); assert all(b>0 for b in loss('?',table,enc))
    assert len(keys('',0,enc))==6
    controls([(0,0,['abc','bbc'])],0)


if __name__=='__main__':
    if not __debug__ or sys.version_info[:3]!=(3,12,3): raise SystemExit('Locked environment required')
    check()
    if not sys.argv[1:]: print('M1–M3 and U1–U2 fixtures passed')
    elif sys.argv[1:]==['--development']:
        try:
            m.p.collect,m.p.analyse=m.collect,analyse
            m.entry.run()
        except Exception as e:
            import traceback
            print(type(e).__name__,[t.lineno for t in traceback.extract_tb(e.__traceback__)],file=sys.stderr)
            raise SystemExit('Blocked without releasing inputs') from None
    else: raise SystemExit('Unknown arguments')
