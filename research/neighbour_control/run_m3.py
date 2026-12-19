"""M3: conditional pairing and local adjacency. Flo's Lobster."""
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
import json, sys
D=Path(__file__).resolve().parent
P=D.parent/'matched_lags'
sys.path.insert(0,str(P))
import score as prev
m=prev.m
F=('prefix','suffix','identity')
ARMS=('middle','middle_length','local','local_length')


def windows(rows):
    for g,_,r in rows:
        for i in range(5,len(r)):
            yield g,r[i-3:i+1]


def hits(w,d):
    masks=[prev.flags(w[i],d) for i in (2,1,0)]
    return [int(bool(mask&b)) for b in (1,2,4) for mask in masks]


def exact(rows,length):
    pools=defaultdict(list); by=defaultdict(Counter); size=Counter()
    for g,w in windows(rows):
        pools[g,w[2],len(w[3]) if length else 0].append(w)
    changed=possible=0; mobile=set()
    for (g,_,_),pool in pools.items():
        words=Counter(w[3] for w in pool); k=len(pool); size[g]+=k
        if len(words)>1: mobile.add(g); possible+=k
        for w in pool:
            changed+=1-words[w[3]]/k
            obs=hits(w,w[3]); exp=[0]*9
            for d,freq in words.items():
                for i,a in enumerate(hits(w,d)): exp[i]+=freq*a
            for i,a in enumerate(obs): by[g][i]+=a-exp[i]/k
    n=sum(size.values()); groups=list(size); rng=Random(142330)
    spread=[[] for _ in range(9)]
    for _ in range(999):
        draw=[rng.choice(groups) for _ in groups]; den=sum(size[g] for g in draw)
        for i in range(9): spread[i].append(100*sum(by[g][i] for g in draw)/den)
    return dict(delta=[sum(b[i] for b in by.values()) for i in range(9)],
                spread=[[sorted(a)[q] for q in (24,974)] for a in spread],
                possible=possible/n,changed=changed/n,supported=len(mobile)>=5)


def local(rows,length):
    rng=Random(142331+length); counts=[[0]*5 for _ in range(3)]
    moved=total=0; mobile=set()
    for g,_,r in rows:
        n=len(r); order=list(range(n)); lens=list(map(len,r))
        mat=[[prev.flags(a,b) for b in r] for a in r]
        links=[mat[t][t+1] for t in range(n-1)]
        for _ in range(39):
            for _ in range(5*n):
                i=rng.randrange(n); j=rng.randrange(n-1); j+=j>=i
                if length and lens[i]!=lens[j]: continue
                order[i],order[j]=order[j],order[i]
                for t in (i-1,i,j-1,j):
                    if 0<=t<n-1 and mat[order[t]][order[t+1]]!=links[t]:
                        order[i],order[j]=order[j],order[i]; break
            assert [mat[a][b] for a,b in zip(order,order[1:])]==links
            assert not length or [lens[j] for j in order]==lens
            for t in range(5,n):
                if r[t]!=r[order[t]]: moved+=1; mobile.add(g)
                total+=1
                for k in range(3): counts[k][mat[order[t]][order[t-1-k]]]+=1
    return dict(expected=[sum(a for j,a in enumerate(c) if j&bit)/39 for bit in (1,2,4) for c in counts],
                changed=moved/total,supported=len(mobile)>=5)


def measure(text):
    rows=prev.interior(text); assert len({g for g,_,_ in rows})>=5
    obs=[[0]*5 for _ in F]; n=0
    for _,_,r in rows:
        for i in range(5,len(r)):
            n+=1
            for k in range(5):
                a=prev.flags(r[i],r[i-k-1])
                for j,b in enumerate((1,2,4)): obs[j][k]+=bool(a&b)
    flat=[a for f in obs for a in f[:3]]
    out=dict(n=n,observed=dict(zip(F,obs)))
    for k,name in enumerate(ARMS):
        arm=exact(rows,k%2) if k<2 else local(rows,k%2)
        if 'expected' in arm: arm['delta']=[a-b for a,b in zip(flat,arm.pop('expected'))]
        assert all(abs(x)<1e-8 for x in arm['delta'][::3])
        out[name]=arm if arm['supported'] else None
    return out


def analyse(rows,certain):
    prior=json.loads((P/'results.json').read_text())
    assert m.p.digest(P/'results.json')=='205e4d184b9bb3d96aa70171740d530ff3efdfaaf94fb60440ca50592aa9b649'
    assert m.p.digest(P/'score.py')==prior['scorer']
    prev.measure=measure
    result=prev.analyse(rows,certain)
    for s,panels in result['panels'].items():
        for key,x in panels.items():
            old=prior['panels'][s][key]
            assert x['n']==old['n'] and x['observed']==old['observed']
    return dict(panels=result['panels'],m2=m.p.digest(P/'results.json'),
                scorer=m.p.digest(Path(__file__)),protocol=m.p.digest(D/'PROTOCOL.md'))


def check():
    prev.check()
    def fixture(pairs):
        return [(g,g,['q','r','s',a,'middle',d]) for g in range(5) for a,d in pairs]
    pairs=[('aaab','aaac'),('bbba','bbbc')]
    balanced=fixture(pairs+[(a,d) for (a,_),(_,d) in (pairs,pairs[::-1])])
    for length in (0,1):
        assert exact(balanced,length)['delta']==[0]*9
        assert exact(fixture(pairs),length)['delta'][1]==5
        assert exact(fixture(pairs[:1]),length)['changed']==0
        assert local(fixture([('z','z')]),length)['expected'][0]==0
    assert local([(0,0,['abc']*7)],False)['changed']==0


if __name__=='__main__':
    if not __debug__ or sys.version_info[:3]!=(3,12,3): raise SystemExit('Locked environment required')
    check()
    if not sys.argv[1:]: print('M1–M3 fixtures passed')
    elif sys.argv[1:]==['--development']:
        try:
            m.p.collect,m.p.analyse=m.collect,analyse
            m.entry.run()
        except Exception: raise SystemExit('Blocked without releasing inputs') from None
    else: raise SystemExit('Unknown arguments')
