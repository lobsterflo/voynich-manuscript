import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, collections, random, math, re, statistics as st
random.seed(3)
R=[json.loads(l) for l in open(_REPO + '/research/results/H_records.jsonl')]
C=collections.Counter
P=[r for r in R if r['kind'].startswith('P')]
def toks(r): return [t for s in r['segments'] for t in s if True]
def lno(r): return int(re.sub(r'\D','',r['line']) or 0)
prev=None
for r in P:
    r['pf']= r['marker']!='+' or prev is None or prev['page']!=r['page'] or '<$>' in prev['body']
    prev=r
def run(S,fn,lags=(1,2,3,4),need_cont=True,nperm=200):
    bypage=collections.defaultdict(list)
    for r in S:
        T=toks(r)
        if len(T)>=4 and all(T[:2]) and T[-1]:
            bypage[r['page']].append((lno(r),r['pf'],fn(T)))
    res={}
    for lag in lags:
        o=0; n=0; nul=[0]*nperm
        for pg,L in bypage.items():
            idx={a:(pf,v) for a,pf,v in L}
            pairs=[]
            for a,(pf,v) in idx.items():
                if a-lag in idx:
                    # continuation chain: no paragraph start between a-lag+1..a
                    if need_cont and any((b not in idx) or idx[b][0] for b in range(a-lag+1,a+1)): continue
                    pairs.append((a-lag,a))
            if not pairs: continue
            # null: permute values among non-paragraph-first lines of the page
            keys=[a for a,(pf,v) in idx.items() if not pf or not need_cont]
            vals=[idx[a][1] for a in keys]
            o+=sum(idx[x][1]==idx[y][1] for x,y in pairs); n+=len(pairs)
            for k in range(nperm):
                random.shuffle(vals); m=dict(zip(keys,vals))
                nul[k]+=sum(m.get(x,idx[x][1])==m.get(y,idx[y][1]) for x,y in pairs)
        mu=st.mean(nul); sd=st.pstdev(nul)
        res[lag]=(o,n,o/mu,(o-mu)/sd)
    return res
for lang in 'AB':
    S=[r for r in P if r['meta'].get('L')==lang]
    for nm,fn in [('first glyph of line-initial token',lambda T:T[0][0]),
                  ('first glyph of 2nd token (control)',lambda T:T[1][0]),
                  ('last glyph of line-final token',lambda T:T[-1][-1]),
                  ('line-initial token minus first glyph',lambda T:T[0][1:]),
                  ('whole line-initial token',lambda T:T[0])]:
        res=run(S,fn)
        print(lang,'%-38s'%nm,' | '.join('lag %d: ratio %.2f z %+.1f (obs %d/%d)'%(l,r[2],r[3],r[0],r[1]) for l,r in res.items()))
# by hand label within B and by section
for key,vals in [('H',['1','2','3','4','5','X']),('I',['H','B','S','P','C','T'])]:
    for v in vals:
        S=[r for r in P if r['meta'].get(key)==v]
        if len(S)<150: continue
        res=run(S,lambda T:T[0][0],lags=(1,2))
        print('first glyph of line, %s=%s:'%(key,v),' | '.join('lag %d: ratio %.2f z %+.1f (obs %d/%d)'%(l,r[2],r[3],r[0],r[1]) for l,r in res.items()))
# which glyphs: transition table for consecutive continuation lines in B
S=[r for r in P if r['meta'].get('L')=='B']
bypage=collections.defaultdict(dict)
for r in S:
    T=toks(r)
    if len(T)>=4 and T[0]: bypage[r['page']][lno(r)]=(r['pf'],T[0][0])
pair=C(); a_=C(); b_=C()
for pg,d in bypage.items():
    for a in d:
        if a-1 in d and not d[a][0]:
            pair[(d[a-1][1],d[a][1])]+=1
n=sum(pair.values())
for (x,y),c in pair.items(): a_[x]+=c; b_[y]+=c
print('B diagonal obs/exp by glyph:',' '.join('%s %.2f (%d)'%(g,pair[(g,g)]/(a_[g]*b_[g]/n),pair[(g,g)]) for g in 'oqsdytplkc' if a_[g]*b_[g]/n>3))
