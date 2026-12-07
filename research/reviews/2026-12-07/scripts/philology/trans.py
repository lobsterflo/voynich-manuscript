import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, csv, random, collections, statistics as st, math
R=_REPO + '/research/'
recs=[json.loads(l) for l in open(R+'results/H_records.jsonl')]
faces={r['page']:r for r in csv.DictReader(open(R+'metadata_audit/faces.csv'))}
def toks(r): return [w for s in r['segments'] for w in s if w]
paras=[];cur=[]
for r in recs:
    if r['kind'][0]!='P': continue
    if cur and (cur[-1]['page']!=r['page'] or r['marker'] in '@*'): paras.append(cur);cur=[]
    cur.append(r)
    if '<$>' in r['body']: paras.append(cur);cur=[]
if cur: paras.append(cur)
for lang in 'AB':
    pair=collections.Counter();a=collections.Counter();b=collections.Counter()
    bysec=collections.defaultdict(lambda:[0,0.0])
    for p in paras:
        if faces[p[0]['page']]['currier_language_strict']!=lang: continue
        s=[toks(r)[0][0] for r in p[1:] if toks(r)]
        for x,y in zip(s,s[1:]): pair[(x,y)]+=1;a[x]+=1;b[y]+=1
        # per-section same-glyph obs vs within-paragraph expectation
        if len(s)>=3:
            c=collections.Counter(s);n=len(s)
            exp=sum(v*(v-1) for v in c.values())/n   # expected adjacent matches under random order = (n-1)*sum v(v-1)/(n(n-1))
            sec=faces[p[0]['page']]['illustration']; bysec[sec][0]+=sum(x==y for x,y in zip(s,s[1:])); bysec[sec][1]+=exp
    N=sum(pair.values()); gl=[g for g,_ in a.most_common(7)]
    print('==',lang,'N pairs',N,' rows: line n initial; cols: line n+1 initial; obs/exp(indep)')
    print('     '+'  '.join(f'{g:>5}' for g in gl))
    for x in gl: print(f'{x:>4} '+'  '.join(f'{pair[(x,y)]/(a[x]*b[y]/N):5.2f}' for y in gl), '  n=',a[x])
    print(' by section same-glyph obs / expected:',{k:(v[0],round(v[1],1),round(v[0]/v[1],2)) for k,v in bysec.items() if v[1]>5})
