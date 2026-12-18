"""U3 · path counts given length. Flo's Lobster."""
from collections import Counter,defaultdict
from itertools import product
from math import log2
from pathlib import Path
import sys,json
D=Path(__file__).resolve().parent
R=D.parent
sys.path.insert(0,str(R/'productive_units'))
import run_u2 as u
p,m=u.p,u.m


def pos(i,n): return min(i,3),min(n-1-i,3)


def fit(train):
    tables=defaultdict(Counter)
    for w,count in train.items():
        for i,c in enumerate(w):
            v=pos(i,len(w)); ctx=w[max(0,i-2):i]
            for k in ('all',ctx[-1:],(0,v,''),(1,v,ctx[-1:]),(2,v,ctx)):
                tables[k][c]+=count
    return {k:(h,sum(h.values())) for k,h in tables.items()}


def paths(tab,n,order):
    states={'':1}
    for i in range(n):
        new=Counter(); v=pos(i,n)
        for ctx,count in states.items():
            for c in tab.get((order,v,ctx),({},0))[0]:
                new[(ctx+c)[-order:] if order else '']+=count
        states=new
    return sum(states.values())


def score(w,tab):
    alpha=tab['all'][0]; ctx=''; ok=[True]*3; loss=[0.]*3
    for i,raw in enumerate(w):
        c=raw if raw in alpha else '\0'; v=pos(i,len(w))
        q=1/(1+len(alpha))
        def update(key,q):
            h,n=tab.get(key,({},0)); return (h.get(c,0)+16*q)/(n+16)
        q=update(ctx[-1:],update('all',q)); loss[0]-=log2(q)
        for j,suffix in enumerate(('',ctx[-1:],ctx)):
            k=j,v,suffix
            ok[j]&=c in tab.get(k,({},0))[0]
            if j:
                if j==1 or i>=2: q=update(k,q)
                loss[j]-=log2(q)
        ctx=(ctx+c)[-2:]
    assert ok[0]>=ok[1]>=ok[2]
    return ok,loss


def measure(rows,ref,machine):
    sizes=Counter(); out=defaultdict(Counter); support=defaultdict(set)
    for f in range(5):
        train=Counter(w for _,a,r in rows if a!=f for w in r)
        groups=defaultdict(set); test=Counter()
        for g,a,r in rows:
            if a==f:
                test.update(r)
                for w in r: groups[w].add(g)
        new={w:n for w,n in test.items() if w not in train}; assert train and new
        tab=fit(train); vocab=Counter(map(len,train))
        sizes.update(types=len(new),tokens=sum(new.values()),all_tokens=sum(test.values()),all_types=len(test),
                     unknown=sum(c not in tab['all'][0] for w in new for c in w))
        counts={}
        for n in sorted(set(map(len,test))):
            a,b,c=counts[n]=[paths(tab,n,j) for j in range(3)]
            assert a>=b>=c>=vocab[n]
            if machine: assert n==6 and a==b==c==4096
        sums={'tokens':[0.]*3,'types':[0.]*3}
        for w,freq in test.items():
            n=len(w); ok,loss=score(w,tab)
            if w in train: assert all(ok)
            for label,weight in [('tokens',freq),('types',int(w in new))]:
                if weight==0: continue
                support[label].update(groups[w]); z=out[label]
                for j,bit in enumerate(loss):
                    sums[label][j]+=weight*bit; z['accept'+str(j)]+=weight*ok[j]
                    if ok[j]: support[label+str(j)].update(groups[w])
            for order in (1,2):
                if not ok[order]: continue
                z=out['common'+str(order)]
                z.update(n=freq,components=n*freq,empty=freq*int(not vocab[n]),
                         vocab=freq*log2(max(1,vocab[n])))
                for j in range(order+1): z[str(j)]+=freq*log2(counts[n][j])
        for label,s in sums.items():
            for j,b in enumerate(s):
                out[label]['loss'+str(j)]+=b
                if j: out[label]['wins'+str(j)]+=int(b<s[j-1])
    assert sizes==ref['sizes']
    for label in ('tokens','types'):
        assert len(support[label])>=5
        for j in range(3):
            if len(support[label+str(j)])<5:
                out[label]['accept'+str(j)]=None
                if label=='tokens' and j: out.pop('common'+str(j),None)
    return dict(sizes=sizes,**out)


def analyse(rows,certain):
    path=R/'productive_units/results.json'; old=json.loads(path.read_text())
    assert m.p.digest(path)=='0da2cc75c37ac0b81d3a4758707a2a02579c164db8dd3fdb599d56e6a92d1d21'
    assert m.p.digest(Path(u.__file__))==old['scorer']
    prev=json.loads((R/'matched_lags/results.json').read_text()); assert m.p.digest(Path(p.__file__))==prev['scorer']
    p.measure=lambda t:t
    panels=p.analyse(rows,certain)['panels']
    for st,group in panels.items():
        for i,k in enumerate(('columns','machine')): group[k]=u.controls(group['H'],i)
        for name,text in group.items(): group[name]=measure(text,old['panels'][st][name],name=='machine')
    return dict(panels=panels,u2=m.p.digest(path),scorer=m.p.digest(Path(__file__)),protocol=m.p.digest(D/'PROTOCOL.md'))


def check():
    u.check()
    tab=fit(Counter(['aba','bbb','aab','abb','bba','abbaaba','bbbbbbb']))
    for n in range(1,10):
        hits=Counter()
        for w in product('ab',repeat=n):
            flags,_=score(''.join(w),tab)
            hits.update(i for i,ok in enumerate(flags) if ok)
        assert all(paths(tab,n,j)==hits[j] for j in range(3))
    assert paths(tab,1,1)==0 and not any(score('?',tab)[0])
    assert all(v>0 for v in score('?',tab)[1])
    machine=fit(Counter(''.join(w) for w in product('abcd','abcd','efgh','efgh','ijkl','ijkl')))
    assert all(paths(machine,6,j)==4096 for j in range(3))


if __name__=='__main__':
    if not __debug__ or sys.version_info[:3]!=(3,12,3): raise SystemExit('Locked environment required')
    check()
    if not sys.argv[1:]: print('Prior fixtures, exhaustive path counts, unsupported lengths, unknowns and machine passed')
    elif sys.argv[1:]==['--development']:
        try:
            m.p.collect,m.p.analyse=m.collect,analyse
            m.entry.run()
        except Exception as e:
            import traceback
            print(type(e).__name__,[t.lineno for t in traceback.extract_tb(e.__traceback__)],file=sys.stderr)
            raise SystemExit('Blocked without releasing inputs') from None
    else: raise SystemExit('Unknown arguments')
