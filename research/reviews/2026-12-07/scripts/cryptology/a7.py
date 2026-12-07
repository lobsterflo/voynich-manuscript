import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, math, collections as C, re, random
import numpy as np
ROOT=_REPO + '/'
recs=[json.loads(l) for l in open(ROOT+'research/results/H_records.jsonl')]
rng=random.Random(9)
def H(c):
    n=sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values() if v)
def MI(p): return H(C.Counter(x for x,_ in p))+H(C.Counter(y for _,y in p))-H(C.Counter(p))
def first(w, mode):
    if mode=='raw': return w[0]
    if mode=='q->o': return 'o' if w[0]=='q' else w[0]
    if mode=='strip q':  # q removed: first glyph of remainder
        w2=w[1:] if w[0]=='q' and len(w)>1 else w; return w2[0]
for L in ('A','B'):
    segs=[s for r in recs if r['kind'][0]=='P' and r['meta'].get('L')==L for s in r['segments'] if len(s)>=2 and all(s)]
    for mode in ('raw','q->o','strip q'):
        def ex(order):
            return MI([(a[-1],first(b,mode)) for s in order for a,b in zip(s,s[1:])])
        real=ex(segs); null=np.mean([ex([rng.sample(s,len(s)) for s in segs]) for _ in range(20)])
        print(L,mode,'last->first MI excess',round(real-null,4))
    # line-initial vs interior first-glyph JSD after q->o and stripping y/d/s/t before ch/sh/o
    def jsd(a,b):
        na,nb=sum(a.values()),sum(b.values()); s=0
        for k in set(a)|set(b):
            p,q=a.get(k,0)/na,b.get(k,0)/nb; m=(p+q)/2
            if p: s+=.5*p*math.log2(p/m)
            if q: s+=.5*q*math.log2(q/m)
        return s
    U=re.compile('ch|sh|.')
    def norm(w):
        u=U.findall(w)
        if len(u)>1 and u[0] in 'ydst' and u[1] in ('ch','sh','o'): u=u[1:]
        return u[0]
    fi,ii,fn,inn=C.Counter(),C.Counter(),C.Counter(),C.Counter()
    for r in recs:
        if r['kind'][0]!='P' or r['meta'].get('L')!=L: continue
        t=[x for s in r['segments'] for x in s]
        if len(t)<3 or not all(t): continue
        fi[U.findall(t[0])[0]]+=1; fn[norm(t[0])]+=1
        for x in t[1:]: ii[U.findall(x)[0]]+=1; inn[norm(x)]+=1
    print(L,'line-start JSD (coalesced first unit) raw',round(jsd(fi,ii),3),'after stripping y/d/s/t before ch/sh/o everywhere',round(jsd(fn,inn),3))
