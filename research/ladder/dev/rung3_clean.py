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
for seed,nw in ((21,3000),(22,6000)):
    rng=Random(seed); pool=[w for i in dv for w in texts[i]]; s=rng.randrange(len(pool)-nw); words=pool[s:s+nw]
    toks,truth=P.make_cipher(3,words,seed,units=b)
    vs=P.VerboseSolver(lm,toks,units,set(b),0.3,[fr[u]+1 for u in units])
    def acc(key):
        dec=[units[k] for k in key[vs.c[4:-1]]]
        return 1-sum(P.lev(a,b_) for a,b_ in zip(dec,truth))/sum(len(x) for x in truth)
    n=vs.N; t=time.time()
    fs=P.FastSolver(lm,toks,26,[lf[c]+1 for c in P.LETTERS])
    stage1=[]
    for r in range(4):
        k1,s1=fs.anneal(Random(seed*10+r),3000000,t_scale=0.1,t_ratio=1e-2)
        stage1.append((s1,acc(k1),k1))
    best1=max(stage1,key=lambda x:x[0])
    t1=time.time()-t
    k2,s2=vs.anneal(Random(seed),400000,start=best1[2],t_scale=0.05,t_ratio=1e-2)
    tk=vs.initial(); six={u:i for i,u in enumerate(units)}; tix={tt:i for i,tt in enumerate(vs.types)}
    for tok,u in zip(toks,truth): tk[tix[tok]]=six[u]
    em_true=P.Emission(tk,vs.counts,len(units),range(vs.T)).total()
    print(dict(words=nw,tokens=len(toks),types=vs.T,stage1=[(round(s/n,3),round(a,3)) for s,a,_ in stage1],
               stage1_secs=round(t1,1),final_acc=round(acc(k2),4),final_joint=round(s2/n,4),
               true_joint=round((vs.total(tk)+em_true)/n,4),total_secs=round(time.time()-t,1)),flush=True)
