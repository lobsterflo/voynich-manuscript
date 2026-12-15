import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
# Crude search: additive value maps V(token)=sum_g w[g]*count_g mod m; objective = adjacent MI excess over within-line shuffles.
import json, math, collections as C, re, random, sys
import numpy as np
ROOT=_REPO + '/'
recs=[json.loads(l) for l in open(ROOT+'research/results/H_records.jsonl')]
U=re.compile('ckh|cth|cph|cfh|ch|sh|.')
L=sys.argv[1]; m=int(sys.argv[2]); seed=int(sys.argv[3])
rng=random.Random(seed); nrng=np.random.default_rng(seed)
segs=[s for r in recs if r['kind'][0]=='P' and r['meta'].get('L')==L for s in r['segments'] if len(s)>=2 and all(s)]
gl=sorted({u for s in segs for w in s for u in U.findall(w)})
gi={g:i for i,g in enumerate(gl)}
toks=[w for s in segs for w in s]
X=np.zeros((len(toks),len(gl)),dtype=np.int64)
for i,w in enumerate(toks):
    for u in U.findall(w): X[i,gi[u]]+=1
# adjacency index arrays (real) and shuffled variants
def adj(order_segs):
    a=[];b=[];pos=0
    idx=[]
    for s in order_segs:
        idx.append(s)
    return idx
offs=np.cumsum([0]+[len(s) for s in segs])
def pairs(perm=False):
    a=[];b=[]
    for k,s in enumerate(segs):
        ids=list(range(offs[k],offs[k+1]))
        if perm: rng.shuffle(ids)
        a+=ids[:-1]; b+=ids[1:]
    return np.array(a),np.array(b)
real=pairs(False); shuf=[pairs(True) for _ in range(4)]
def mi(v,pa,pb):
    j=np.bincount(v[pa]*m+v[pb],minlength=m*m).astype(float); n=j.sum(); j=j.reshape(m,m)
    pa_=j.sum(1); pb_=j.sum(0); nz=j>0
    return float((j[nz]/n*np.log2(j[nz]*n/(np.outer(pa_,pb_)[nz]))).sum())
def obj(w,target):
    v=(X@w)%m
    return mi(v,*target)-np.mean([mi(v,*s) for s in shuf]), len(np.unique(v))
def search(target,iters=6000):
    best=None
    for restart in range(4):
        w=nrng.integers(0,m,len(gl)); cur,_=obj(w,target)
        for it in range(iters):
            w2=w.copy(); w2[nrng.integers(len(gl))]=nrng.integers(0,m); c2,_=obj(w2,target)
            if c2>=cur: w,cur=w2,c2
        if best is None or cur>best[0]: best=(cur,w.copy())
    return best
b=search(real)
# control: treat one shuffled order as the "real" order, searched with the same budget
ctrl_target=pairs(True); c=search(ctrl_target)
v=(X@b[1])%m
print(f'{L} m={m}: tokens {len(toks)}, units {len(gl)}; best adjacent-value MI excess, real order {b[0]:.3f} (distinct values {len(np.unique(v))}, value entropy {-(np.bincount(v)/len(v)*np.log2(np.bincount(v)/len(v)+1e-300)).sum():.2f}); same search on a within-line shuffled order {c[0]:.3f}')
print('   weights:',{g:int(x) for g,x in zip(gl,b[1])})
