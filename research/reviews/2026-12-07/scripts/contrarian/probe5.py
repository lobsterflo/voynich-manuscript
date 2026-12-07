import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, csv, math, gzip, collections as C, sys
import numpy as np
ROOT=_REPO + '/'
faces={r['page']:r for r in csv.DictReader(open(ROOT+'research/metadata_audit/faces.csv'))}
recs=[json.loads(l) for l in open(ROOT+'research/results/H_records.jsonl')]
def lang(r): return faces[r['page']]['currier_language_strict']
def ca(pairs,minc=30,label=''):
    a=C.Counter(x for x,_ in pairs); b=C.Counter(y for _,y in pairs)
    xs=[k for k,v in a.items() if v>=minc]; ys=[k for k,v in b.items() if v>=minc]
    M=np.zeros((len(xs),len(ys)))
    for (x,y),v in C.Counter(pairs).items():
        if x in xs and y in ys: M[xs.index(x),ys.index(y)]=v
    n=M.sum(); P=M/n; r=P.sum(1); c=P.sum(0)
    S=(P-np.outer(r,c))/np.sqrt(np.outer(r,c))
    U,s,Vt=np.linalg.svd(S,full_matrices=False)
    inertia=s**2; mi=float((P[P>0]*np.log2(P[P>0]/np.outer(r,c)[P>0])).sum())
    k=min(len(xs),len(ys))-1
    ox=[xs[i] for i in np.argsort(U[:,0]/np.sqrt(r))]; oy=[ys[i] for i in np.argsort(Vt[0]/np.sqrt(c))]
    print('%-34s n=%6d dims=%dx%d MI=%.3f  inertia share axis1 %.2f axis2 %.2f axis3 %.2f (of %d axes)'%(label,int(n),len(xs),len(ys),mi,inertia[0]/inertia.sum(),inertia[1]/inertia.sum(),inertia[2]/inertia.sum(),k))
    return ox,oy
for L in ('A','B'):
    pairs=[]
    for r in recs:
        if r['kind'][0]!='P' or lang(r)!=L: continue
        for s in r['segments']:
            for x,y in zip(s,s[1:]):
                if x and y: pairs.append((x[-1],y[0]))
    ox,oy=ca(pairs,label='Voynich %s last->first'%L)
    print('    axis-1 order of endings:',' '.join(ox),'| of starts:',' '.join(oy))
    # coalesced ch/sh starts
    import re
    pairs=[]
    for r in recs:
        if r['kind'][0]!='P' or lang(r)!=L: continue
        for s in r['segments']:
            for x,y in zip(s,s[1:]):
                if x and y: pairs.append((x[-1],re.findall('ch|sh|.',y)[0]))
    ox,oy=ca(pairs,label='Voynich %s last->first (ch/sh)'%L)
    print('    axis-1 order of endings:',' '.join(ox),'| of starts:',' '.join(oy))
words=json.loads(gzip.decompress(open(ROOT+'research/old_french/analysis/corpus_words.json.gz','rb').read()))
ws=[]
for k in sorted(words)[:12]: ws+=words[k][:20000]
ca([(a[-1],b[0]) for a,b in zip(ws,ws[1:])],label='French word last->next first')
ca([(w[i],w[i+1]) for w in ws for i in range(len(w)-1)],label='French within-word letter digraph')
lw=json.loads(gzip.decompress(open(ROOT+'research/corpora/latin_alc/words.json.gz','rb').read()))
ls=[]
for k in sorted(lw)[:12]: ls+=lw[k][:20000]
ca([(a[-1],b[0]) for a,b in zip(ls,ls[1:])],label='Latin word last->next first')
ca([(w[i],w[i+1]) for w in ls for i in range(len(w)-1)],label='Latin within-word letter digraph')
