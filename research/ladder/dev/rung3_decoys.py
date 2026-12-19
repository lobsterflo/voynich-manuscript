import sys, time, gzip, json; sys.path.insert(0,'research/ladder')
import prototype as P, numpy as np
from random import Random
from collections import Counter
from pathlib import Path
texts=P.french_texts(); tr,dv,_=P.split_texts(sorted(texts),'ladder-dev-v0')
train=[w for i in tr for w in texts[i]]
b=P.bigram_units(train); units=list(P.LETTERS)+b
lm=P.CharLM([np.array([P.L2I[c] for c in ''.join(texts[i])]) for i in tr],26,order=5)
seg=P.segment(train,set(b),0.3,Random(7)); fr=Counter(seg)
lf=Counter(c for w in train for c in w)
lat=json.loads(gzip.decompress(Path('research/corpora/latin_alc/words.json.gz').read_bytes()))
latw=[w2 for w2 in (''.join(c for c in w.lower() if c in P.L2I) for w in lat['Albat_Stellarum_la']) if w2]
def solve(words, seed, eps=0.0, shuffle=False):
    toks,truth=P.make_cipher(3,words,seed,units=b,eps=eps)
    if shuffle:
        rr=Random(seed); idx=list(range(len(toks))); rr.shuffle(idx); toks=[toks[i] for i in idx]; truth=[truth[i] for i in idx]
    vs=P.VerboseSolver(lm,toks,units,set(b),0.3,[fr[u]+1 for u in units])
    fs=P.FastSolver(lm,toks,26,[lf[c]+1 for c in P.LETTERS])
    st=max((fs.anneal(Random(seed*10+r),3000000,t_scale=0.1,t_ratio=1e-2) for r in range(3)),key=lambda x:x[1])
    k2,s2=vs.anneal(Random(seed),400000,start=st[0],t_scale=0.05,t_ratio=1e-2)
    dec=[units[k] for k in k2[vs.c[4:-1]]]
    acc=1-sum(P.lev(a,b_) for a,b_ in zip(dec,truth))/sum(len(x) for x in truth)
    return round(acc,4), round(s2/vs.N,4), round(s2/sum(len(units[k]) for k in k2[vs.c[4:-1]]),4)
rng=Random(23); pool=[w for i in dv for w in texts[i]]; s=rng.randrange(len(pool)-3000); fw=pool[s:s+3000]
t=time.time(); print('french noisy eps=0.02: acc, joint/token, joint/char', solve(fw,23,eps=0.02), round(time.time()-t), flush=True)
t=time.time(); print('latin decoy (French LM): acc, joint/token, joint/char', solve(latw[:3000],24), round(time.time()-t), flush=True)
t=time.time(); print('french, tokens shuffled (message-free): acc, joint/token, joint/char', solve(fw,25,shuffle=True), round(time.time()-t), flush=True)
