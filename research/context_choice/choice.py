"""C1 matched assignment. Flo's Lobster."""
from collections import Counter,defaultdict
from itertools import combinations
from pathlib import Path
from random import Random
from math import log2
from functools import lru_cache
import json,sys
D=Path(__file__).resolve().parent
R=D.parent
sys.path.insert(0,str(R/'position_paths'))
import paths_u3 as prev
p,m,u=prev.p,prev.m,prev.u
NAMES=('left','right','both','full')


def shape(w): return len(w),w[0],w[-1]


def slots(rows):
    for r,(g,f,line) in enumerate(rows):
        for i in range(1,len(line)-1):
            if len(line[i])>=3: yield g,f,r,i,line[i-1],line[i],line[i+1]


def features(side,w,neighbour):
    h=shape(w); a=neighbour[0 if side else -1]
    return w[-2 if side else 1],((side,h),(side,h,a),(side,h,a,neighbour))


def model(train):
    counts=defaultdict(Counter); alphabet=[set(),set()]
    for *_,l,w,r in train:
        for side,nb in enumerate((l,r)):
            y,keys=features(side,w,nb); alphabet[side].add(y)
            for k in keys: counts[k][y]+=1; counts[k][None]+=1
    @lru_cache(maxsize=60000)
    def score(l,w,r):
        edges=[]; full=0
        for side,nb in enumerate((l,r)):
            y,keys=features(side,w,nb); q=1/(len(alphabet[side])+1)
            for j,k in enumerate(keys):
                h=counts.get(k)
                if h: q=(h[y]+8*q)/(h[None]+8)
                if j==1: edges.append(log2(q))
            full+=log2(q)
        return (*edges,sum(edges),full)
    return score


def judge(score,a,b):
    l,x,r=a[-3:]; h,y,t=b[-3:]
    out=[]
    for i,j,k,v in zip(score(l,x,r),score(h,y,t),score(l,y,r),score(h,x,t)):
        d=(i+j)-(k+v); out.append(1 if abs(d)<=1e-10 else 2*int(d>0))
    return out


def clean(a,b):
    import seal
    return all(x!=y and not seal.B.edit1(x,y) for x in (a[-2],b[-2]) for y in (a[-3],a[-1],b[-3],b[-1]))


def pairs(test):
    pool=defaultdict(list)
    for a in test: pool[a[0],shape(a[-2])].append(a)
    for group in pool.values():
        for a,b in combinations(group,2):
            if a[2]!=b[2] and a[-2]!=b[-2]: yield a,b


def summarise(data,folds,eligible,used):
    if len(data)<5: return None
    n=sum(v['n'] for v in data.values()); rng=Random(142610); groups=list(data)
    result=dict(pairs=n,eligible=eligible,used=len(used),complete=len(set(folds.values()))==5)
    draws=[[rng.choice(groups) for _ in groups] for _ in range(999)]
    den=[2*sum(data[g]['n'] for g in draw) for draw in draws]
    for k in NAMES:
        dist=sorted(sum(data[g][k] for g in draw)/d for draw,d in zip(draws,den))
        wins=sum(sum(v[k]-v['n'] for g,v in data.items() if folds[g]==f)>0 for f in range(5))
        result[k]=dict(credit2=sum(v[k] for v in data.values()),ties=sum(v[k+'tie'] for v in data.values()),
                       balanced=sum(v[k]/(2*v['n']) for v in data.values())/len(groups),
                       spread=[dist[24],dist[974]],wins=wins)
    return result


def measure(rows):
    s=list(slots(rows)); store={k:defaultdict(Counter) for k in ('all','clean')}
    used={k:set() for k in store}; folds={}
    for f in range(5):
        score=model(a for a in s if a[1]!=f)
        for a,b in pairs(x for x in s if x[1]==f):
            g=a[0]; assert folds.setdefault(g,f)==f
            points=judge(score,a,b)
            for arm in ('all','clean'):
                if arm=='clean' and not clean(a,b): continue
                v=store[arm][g]; v['n']+=1; used[arm].update((a[2:4],b[2:4]))
                for name,val in zip(NAMES,points):
                    v[name]+=val; v[name+'tie']+=int(val==1)
        score.cache_clear()
    return {k:summarise(v,{g:folds[g] for g in v},len(s),used[k]) for k,v in store.items()}


def analyse(rows,certain):
    path=R/'position_paths/results.json'; old=json.loads(path.read_text())
    assert m.p.digest(path)=='cf8952bd6802d48478cd8cbda28dc0e1cbd7fd06853496e13bc85a5226555170'
    assert m.p.digest(Path(prev.__file__))==old['scorer']
    assert m.p.digest(Path(u.__file__))==json.loads((R/'productive_units/results.json').read_text())['scorer']
    assert m.p.digest(Path(p.__file__))==json.loads((R/'matched_lags/results.json').read_text())['scorer']
    p.measure=lambda t:t
    panels=p.analyse(rows,certain)['panels']
    for st,group in panels.items():
        for i,k in enumerate(('columns','machine')): group[k]=u.controls(group['H'],i)
        for name,text in group.items():
            assert sum(len(r) for _,_,r in text)==old['panels'][st][name]['sizes']['all_tokens']
            group[name]=measure(text)
    return dict(panels=panels,u3=m.p.digest(path),scorer=m.p.digest(Path(__file__)),protocol=m.p.digest(D/'PROTOCOL.md'))


def check():
    prev.check()
    a,b=list(slots([(0,0,['lll','aba','rrr']),(0,0,['kkk','aca','ttt'])]))
    score=model([a,b]*10)
    assert judge(score,a,b)==[2]*4 and judge(score,a,b)==judge(score,b,a)
    assert judge(score,a[:-2]+b[-2:-1]+a[-1:],b[:-2]+a[-2:-1]+b[-1:])==[0]*4
    assert judge(model([]),a,b)==[1]*4
    assert clean(a,b) and not clean(a[:-1]+('ab',),b) and not clean(a[:-1]+('aca',),b)
    assert len(list(pairs([a,b])))==1 and not list(pairs([a,(1,)+b[1:]]))
    assert not list(pairs([a,a[:3]+b[3:]])) and summarise({}, {},0,set()) is None


if __name__=='__main__':
    if not __debug__ or sys.version_info[:3]!=(3,12,3): raise SystemExit('Locked environment required')
    check()
    if not sys.argv[1:]: print('Prior fixtures, planted/reversed choices, ties, edit guard and exclusions passed')
    elif sys.argv[1:]==['--development']:
        try:
            m.p.collect,m.p.analyse=m.collect,analyse
            m.entry.run()
        except Exception as e:
            import traceback
            print(type(e).__name__,[t.lineno for t in traceback.extract_tb(e.__traceback__)],file=sys.stderr)
            raise SystemExit('Blocked without releasing inputs') from None
    else: raise SystemExit('Unknown arguments')
