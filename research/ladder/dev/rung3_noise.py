import sys, time; sys.path.insert(0,'research/ladder')
import prototype as P, numpy as np
from random import Random
from collections import Counter
texts=P.french_texts(); tr,dv,_=P.split_texts(sorted(texts),'ladder-dev-v0')
train=[w for i in tr for w in texts[i]]
b=P.bigram_units(train); units=list(P.LETTERS)+b
lm=P.CharLM([np.array([P.L2I[c] for c in ''.join(texts[i])]) for i in tr],26,order=5)
seg=P.segment(train,set(b),0.3,Random(7)); fr=Counter(seg)
lf=Counter(c for w in train for c in w)
def merge_rare(toks, rare_max=2, common_min=5):
    """Relabel each rare token as the most frequent common token within edit distance 1 (if any)."""
    cnt=Counter(toks); common=sorted((t for t,c in cnt.items() if c>=common_min), key=lambda t:-cnt[t])
    bylen={}
    for t in common: bylen.setdefault(len(t),[]).append(t)
    repl={}
    for t,c in cnt.items():
        if c>rare_max: continue
        for L in (len(t)-1,len(t),len(t)+1):
            hit=next((u for u in bylen.get(L,[]) if P.lev(t,u)==1),None)
            if hit is not None: repl[t]=hit; break
    return [repl.get(t,t) for t in toks], len(repl), len(cnt)
rng=Random(23); pool=[w for i in dv for w in texts[i]]; s=rng.randrange(len(pool)-3000); fw=pool[s:s+3000]
toks,truth=P.make_cipher(3,fw,23,units=b,eps=0.02)
t=time.time(); toks2,nrep,ntypes=merge_rare(toks); tm=time.time()-t
vs=P.VerboseSolver(lm,toks2,units,set(b),0.3,[fr[u]+1 for u in units])
fs=P.FastSolver(lm,toks2,26,[lf[c]+1 for c in P.LETTERS])
st=max((fs.anneal(Random(230+r),3000000,t_scale=0.1,t_ratio=1e-2) for r in range(3)),key=lambda x:x[1])
k2,s2=vs.anneal(Random(23),400000,start=st[0],t_scale=0.05,t_ratio=1e-2)
dec=[units[k] for k in k2[vs.c[4:-1]]]
acc=1-sum(P.lev(a,b_) for a,b_ in zip(dec,truth))/sum(len(x) for x in truth)
print(dict(types_before=ntypes,relabelled=nrep,types_after=vs.T,merge_secs=round(tm,1),acc=round(acc,4),joint_per_token=round(s2/vs.N,4),secs=round(time.time()-t,1)))
