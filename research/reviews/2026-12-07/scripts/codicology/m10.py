import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, collections, random, math, statistics as st
random.seed(8)
R=[json.loads(l) for l in open(_REPO + '/research/results/H_records.jsonl')]
C=collections.Counter
P=[r for r in R if r['kind'].startswith('P')]
def mi(pairs):
    n=len(pairs); a=C(x for x,_ in pairs); b=C(y for _,y in pairs); ab=C(pairs)
    return sum(c/n*math.log2(c*n/(a[x]*b[y])) for (x,y),c in ab.items())
for lang in 'AB':
    segs=[[t for t in s] for r in P if r['meta'].get('L')==lang for s in r['segments'] if s and all(s)]
    for nm,fn in [('whole',lambda t:t),('minus first glyph',lambda t:t[1:]),('minus last glyph',lambda t:t[:-1]),('body (minus both)',lambda t:t[1:-1])]:
        S=[[fn(t) for t in s if len(t)>=3] for s in segs]
        obs=sum(a==b for s in S for a,b in zip(s,s[1:])); nul=[]
        for _ in range(40):
            k=0
            for s in S:
                s2=s[:]; random.shuffle(s2); k+=sum(a==b for a,b in zip(s2,s2[1:]))
            nul.append(k)
        print(lang,'%-20s adjacent identical %4d ; ÷ within-segment shuffle %.2f ; types %d'%(nm,obs,obs/st.mean(nul),len(set(x for s in S for x in s))))
    # variant-family test: among adjacent pairs, is head choice predictable from previous last glyph WITHIN a fixed rest (body+tail)?
    pairs=collections.defaultdict(list)
    for s in segs:
        for a,b in zip(s,s[1:]):
            if len(b)>=3: pairs[b[1:]].append((a[-1],b[0]))
    tot=0;n=0;nulls=[0]*40
    for rest,L in pairs.items():
        if len(L)<20 or len(set(y for _,y in L))<2: continue
        tot+=mi(L)*len(L); n+=len(L)
        xs=[x for x,_ in L]; ys=[y for _,y in L]
        for k in range(40):
            random.shuffle(ys); nulls[k]+=mi(list(zip(xs,ys)))*len(L)
    allp=[p for L in pairs.values() for p in L]
    xs=[x for x,_ in allp]; ys=[y for _,y in allp]; g=[]
    for k in range(20): random.shuffle(ys); g.append(mi(list(zip(xs,ys))))
    print(lang,'head | previous final, conditional on the rest of the token (families with >=20 events): real-null %.3f bits over %d events ; unconditional over all events %.3f bits (n=%d)'%((tot-st.mean(nulls))/n,n,mi(allp)-st.mean(g),len(allp)))
