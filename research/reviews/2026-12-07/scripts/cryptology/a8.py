import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, math, collections as C, re, random
import numpy as np
ROOT=_REPO + '/'
recs=[json.loads(l) for l in open(ROOT+'research/results/H_records.jsonl')]
rng=random.Random(11); U=re.compile('ch|sh|.')
def H(c):
    n=sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values() if v)
def MI(p): return H(C.Counter(x for x,_ in p))+H(C.Counter(y for _,y in p))-H(C.Counter(p))
def onset(w,norm):
    u=U.findall(w)
    if norm and len(u)>1 and u[0] in 'ydst' and u[1] in ('ch','sh','o'): return u[1]
    return u[0]
for L in ('A','B'):
    bypage=C.defaultdict(list)
    for r in recs:
        if r['kind'][0]!='P' or r['meta'].get('L')!=L: continue
        t=[x for s in r['segments'] for x in s]
        if t and t[0] and t[-1]: bypage[r['page']].append((t[0],t[-1],r['marker']))
    for norm in (False,True):
        def pr(shuffle):
            out=[]
            for p,ls in bypage.items():
                firsts=[x[0] for x in ls]
                if shuffle: firsts=rng.sample(firsts,len(firsts))
                for k in range(len(ls)-1):
                    if ls[k+1][2]=='+': out.append((ls[k][1][-1],onset(firsts[k+1],norm)))
            return out
        real=MI(pr(False)); nl=[MI(pr(True)) for _ in range(200)]
        print(L,'normalised onset' if norm else 'raw first unit',f'n={len(pr(False))} cross-line MI {real:.4f} null {np.mean(nl):.4f}+-{np.std(nl):.4f}')
