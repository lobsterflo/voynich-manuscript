import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, collections, random, math, re, statistics as st
random.seed(3)
R=[json.loads(l) for l in open(_REPO + '/research/results/H_records.jsonl')]
C=collections.Counter
P=[r for r in R if r['kind'].startswith('P')]
def toks(r): return [t for s in r['segments'] for t in s]
# 1. vertical identity by slot offset (left-aligned), single-segment consecutive lines on the same page
for lang in 'AB':
    S=[r for r in P if r['meta'].get('L')==lang]
    bypage=collections.defaultdict(list)
    for r in S:
        if len(r['segments'])==1: bypage[r['page']].append(r)
    obs=C(); nul=C(); cnt=C(); ncnt=C()
    for pg,L in bypage.items():
        for i in range(1,len(L)):
            if int(re.sub(r'\D','',L[i]['line']) or 0)-int(re.sub(r'\D','',L[i-1]['line']) or 0)!=1: continue
            a=toks(L[i]); b=toks(L[i-1])
            others=[toks(L[j]) for j in range(len(L)) if abs(j-i)>3]
            for k,t in enumerate(a):
                if not t or k==0 or k==len(a)-1: continue
                for d in range(-3,4):
                    if 1<=k+d<len(b)-1 and b[k+d]:
                        cnt[d]+=1; obs[d]+= b[k+d]==t
                    for o in random.sample(others,min(6,len(others))):
                        if 1<=k+d<len(o)-1 and o[k+d]:
                            ncnt[d]+=1; nul[d]+= o[k+d]==t
    print(lang,'identity with token at slot k+d one line up (edge tokens excluded) / same with far lines on the page:')
    print('   '+'  '.join('d=%+d %.2f (n=%d)'%(d,(obs[d]/cnt[d])/(nul[d]/ncnt[d]),obs[d]) for d in range(-3,4)))
# 2. consecutive line-final endings (rhyme-like pairing) and line-initial glyphs
for lang in 'AB':
    S=[r for r in P if r['meta'].get('L')==lang]
    bypage=collections.defaultdict(list)
    for r in S:
        T=[t for t in toks(r)]
        if T and T[-1] and T[0] and len(T)>=4: bypage[r['page']].append((T[0],T[-1]))
    for nm,fn in [('last 2 glyphs of line-final token',lambda x:x[1][-2:]),('whole line-final token',lambda x:x[1]),('first glyph of line',lambda x:x[0][0])]:
        out=[]
        for lag in (1,2,3):
            o=n=0; e=0
            for pg,L in bypage.items():
                v=[fn(x) for x in L]
                if len(v)<lag+3: continue
                c=C(v); m=len(v); pe=sum(k*(k-1) for k in c.values())/(m*(m-1))
                for i in range(lag,m): o+= v[i]==v[i-lag]; n+=1; e+=pe
            out.append('lag %d: %.2f (obs %d)'%(lag,o/e,o))
        print(lang,nm,'match ÷ page-level expectation:',' | '.join(out))
