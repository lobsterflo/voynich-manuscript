import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, collections, random, math, re, statistics as st
random.seed(9)
R=[json.loads(l) for l in open(_REPO + '/research/results/H_records.jsonl')]
C=collections.Counter
P=[r for r in R if r['kind'].startswith('P')]
def toks(r): return [t for s in r['segments'] for t in s]
def lno(r): return int(re.sub(r'\D','',r['line']) or 0)
prev=None
for r in P:
    r['pf']= r['marker']!='+' or prev is None or prev['page']!=r['page'] or '<$>' in prev['body']
    prev=r
def mi(pairs):
    n=len(pairs); a=C(x for x,_ in pairs); b=C(y for _,y in pairs); ab=C(pairs)
    return sum(c/n*math.log2(c*n/(a[x]*b[y])) for (x,y),c in ab.items())
for lang in 'AB':
    S=[r for r in P if r['meta'].get('L')==lang]
    d=collections.defaultdict(dict)
    for r in S:
        T=toks(r)
        if len(T)>=4 and T[0] and T[1]: d[r['page']][lno(r)]=(r['pf'],T[0][0],T[1][0],T[0])
    for nm,ix in [('line-initial glyph',1),('2nd-token initial (control)',2)]:
        pairs=[(dd[a-1][ix],dd[a][ix]) for dd in d.values() for a in dd if a-1 in dd and not dd[a][0] and not dd[a-1][0]]
        obs=mi(pairs); xs=[x for x,_ in pairs]; ys=[y for _,y in pairs]; nul=[]
        for _ in range(200): random.shuffle(ys); nul.append(mi(list(zip(xs,ys))))
        off=[p for p in pairs if p[0]!=p[1]]
        print(lang,nm,'consecutive continuation lines n=%d: MI %.3f, shuffle mean %.3f sd %.3f -> real-null %.3f bits ; same-glyph share %.3f'%(len(pairs),obs,st.mean(nul),st.pstdev(nul),obs-st.mean(nul),1-len(off)/len(pairs)))
    pairs=[(dd[a-1][1],dd[a][1]) for dd in d.values() for a in dd if a-1 in dd and not dd[a][0] and not dd[a-1][0]]
    n=len(pairs); a_=C(x for x,_ in pairs); b_=C(y for _,y in pairs); ab=C(pairs)
    gl=[g for g,_ in a_.most_common(8)]
    print('   obs/exp table (rows: line above; cols: line below) for',gl)
    for x in gl: print('   ',x,' '.join('%5.2f'%(ab[(x,y)]/(a_[x]*b_[y]/n)) for y in gl),' n=%d'%a_[x])
    h=-sum(c/n*math.log2(c/n) for c in b_.values()); print('   entropy of continuation-line initial glyph %.2f bits, inventory with share>=1%%: %d'%(h,sum(c/n>=0.01 for c in b_.values())))
# marginal single-glyph columns in label records
seqs=collections.defaultdict(list)
for r in R:
    if r['kind'].startswith('L'):
        T=[t for t in toks(r)]
        if len(T)==1 and T[0] and len(T[0])==1: seqs[r['page']].append(T[0])
        elif len(T)==1 and T[0] is None and len(re.sub(r'<[^>]*>|[!\s]','',r['body']))<=2: seqs[r['page']].append('?')
for pg,s in seqs.items():
    if len(s)>=5: print('single-glyph label column',pg,''.join(s))
