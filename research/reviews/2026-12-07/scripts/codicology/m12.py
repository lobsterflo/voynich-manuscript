import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, collections, random, math, re, statistics as st
random.seed(3)
R=[json.loads(l) for l in open(_REPO + '/research/results/H_records.jsonl')]
C=collections.Counter
P=[r for r in R if r['kind'].startswith('P')]
def toks(r): return [t for s in r['segments'] for t in s]
def lno(r): return int(re.sub(r'\D','',r['line']) or 0)
for lang in 'AB':
    d=collections.defaultdict(dict)
    for r in P:
        if r['meta'].get('L')!=lang: continue
        T=toks(r)
        if T and T[0] and r['marker']=='+': d[r['page']][lno(r)]=T[0][0]
    out=[]
    for lag in range(1,11):
        o=0;n=0;nul=[0]*100
        for pg,dd in d.items():
            pairs=[(a-lag,a) for a in dd if a-lag in dd]
            if not pairs: continue
            o+=sum(dd[x]==dd[y] for x,y in pairs); n+=len(pairs)
            keys=list(dd); vals=[dd[k] for k in keys]
            for k in range(100):
                random.shuffle(vals); m=dict(zip(keys,vals)); nul[k]+=sum(m[x]==m[y] for x,y in pairs)
        out.append('%d: %.2f (z %+.1f, n=%d)'%(lag,o/st.mean(nul),(o-st.mean(nul))/st.pstdev(nul),n))
    print(lang,'line-initial glyph match ratio by line lag |',' | '.join(out))
