import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, collections, random, math, statistics as st
random.seed(11)
R=[json.loads(l) for l in open(_REPO + '/research/results/H_records.jsonl')]
C=collections.Counter
P=[r for r in R if r['kind'].startswith('P')]
def toks(r): return [t for s in r['segments'] for t in s]
# ---- 1. prefix test: is line-initial token minus first glyph an attested interior type more often than interior tokens are?
for lang in 'AB':
    S=[r for r in P if r['meta'].get('L')==lang]
    interior=C(); li=[]; inter=[]
    for r in S:
        T=toks(r)
        for i,t in enumerate(T):
            if not t: continue
            if i==0: li.append(t)
            elif i<len(T)-1: inter.append(t); interior[t]+=1
    def rate(L,g,minus=1):
        sel=[t for t in L if t[0]==g and len(t)>=3]
        if not sel: return (0,0)
        # remainder attested as interior type (excluding self-count when token itself interior)
        return (sum(1 for t in sel if interior.get(t[1:],0)>=2)/len(sel), len(sel))
    def self_rate(L,g):
        sel=[t for t in L if t[0]==g and len(t)>=3]
        return sum(1 for t in sel if interior.get(t,0)>=(2 if L is li else 3))/max(1,len(sel))
    print(lang,'glyph: [line-initial: share whose remainder is an interior type (n) | whole token is interior type]  [interior: same]')
    for g in 'ydsoqtpkc':
        a=rate(li,g); b=rate(inter,g)
        print('  %s  line-init rem %.2f (n=%d) whole %.2f | interior rem %.2f (n=%d) whole %.2f'%(g,a[0],a[1],self_rate(li,g),b[0],b[1],self_rate(inter,g)))
# ---- 2. wrap test: could the first token of line n+1 have fitted at the end of line n?
def width(r): return len('.'.join(t if t else '???' for t in toks(r)))
for lang in 'AB':
    S=[r for r in P if r['meta'].get('L')==lang]
    bypage=collections.defaultdict(list)
    for r in S: bypage[r['page']].append(r)
    fit=0;n=0;lo=[];fl=[]; lastl=[]; nxt=[]
    for pg,L in bypage.items():
        clean=[len(r['segments'])==1 for r in L]
        W=[width(r) for r in L]
        for i in range(len(L)-1):
            if not(clean[i] and clean[i+1]): continue
            if '<$>' in L[i]['body'] or L[i+1]['marker']!='+': continue
            win=[W[j] for j in range(max(0,i-3),min(len(L),i+4)) if clean[j] and '<$>' not in L[j]['body']]
            if len(win)<4: continue
            Wmax=max(win); left=Wmax-W[i]; t=toks(L[i+1])[0]
            if not t: continue
            n+=1; lo.append(left); fl.append(len(t)); fit+= left>=len(t)+1
    def corr(x,y):
        mx=st.mean(x); my=st.mean(y)
        return sum((a-mx)*(b-my) for a,b in zip(x,y))/math.sqrt(sum((a-mx)**2 for a in x)*sum((b-my)**2 for b in y))
    print(lang,'line junctions',n,'| next first token would have fitted (leftover>=len+1, EVA chars, window max as margin): %.3f'%(fit/n),'| mean leftover %.2f'%st.mean(lo),'| corr(leftover, len next first) %.3f'%corr(lo,fl))
    # null: compare with a random interior token of the page instead of the actual next-first
    for thr in (0,2,4,6,8):
        sel=[f for l,f in zip(lo,fl) if l>=thr and l<thr+2]
        if sel: print('    leftover %d-%d: n=%d mean len of next first token %.2f'%(thr,thr+1,len(sel),st.mean(sel)))
