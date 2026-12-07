import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, csv, random, collections, statistics as st, math
R=_REPO + '/research/'
recs=[json.loads(l) for l in open(R+'results/H_records.jsonl')]
faces={r['page']:r for r in csv.DictReader(open(R+'metadata_audit/faces.csv'))}
random.seed(3)
def toks(r): return [w for s in r['segments'] for w in s if w]
paras=[];cur=[]
for r in recs:
    if r['kind'][0]!='P': continue
    if cur and (cur[-1]['page']!=r['page'] or r['marker'] in '@*'): paras.append(cur);cur=[]
    cur.append(r)
    if '<$>' in r['body']: paras.append(cur);cur=[]
if cur: paras.append(cur)
def H(c):
    n=sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values())
def MI(pairs):
    j=collections.Counter(pairs);a=collections.Counter(x for x,_ in pairs);b=collections.Counter(y for _,y in pairs)
    return H(a)+H(b)-H(j)
def realnull(groups, nperm=300):
    # groups: list of (xs, ys) aligned; null permutes ys within group
    obs=MI([(x,y) for xs,ys in groups for x,y in zip(xs,ys)]); sims=[]
    for _ in range(nperm):
        pr=[]
        for xs,ys in groups:
            sh=ys[:];random.shuffle(sh);pr+=list(zip(xs,sh))
        sims.append(MI(pr))
    m=st.mean(sims); return f'real-null {obs-m:+.3f} bits (obs {obs:.3f}, null {m:.3f}, z {(obs-m)/st.pstdev(sims):.1f}, n {sum(len(g[0]) for g in groups)})'
for lang in 'AB':
    P=[[toks(r) for r in p[1:] if toks(r)] for p in paras if faces[p[0]['page']]['currier_language_strict']==lang]
    P=[p for p in P if len(p)>=3]
    print('==',lang)
    print(' first(tok1 line n) -> first(tok1 line n+1):',realnull([([a[0][0] for a in p[:-1]],[b[0][0] for b in p[1:]]) for p in P]))
    print(' last(tok1 line n)  -> first(tok1 line n+1):',realnull([([a[0][-1] for a in p[:-1]],[b[0][0] for b in p[1:]]) for p in P]))
    print(' last(final tok n)  -> first(tok1 line n+1):',realnull([([a[-1][-1] for a in p[:-1]],[b[0][0] for b in p[1:]]) for p in P]))
    print(' first(tok2 line n) -> first(tok2 line n+1):',realnull([([a[1][0] for a in p[:-1] ],[b[1][0] for b in p[1:]]) for p in P if all(len(x)>1 for x in p)]))
    print(' first(tok1 n) -> first(tok1 n+2)          :',realnull([([a[0][0] for a in p[:-2]],[b[0][0] for b in p[2:]]) for p in P if len(p)>=4]))
    print(' first2(tok1 n) -> first2(tok1 n+1)        :',realnull([([a[0][:2] for a in p[:-1]],[b[0][:2] for b in p[1:]]) for p in P]))
    # horizontal comparison with same estimator: within-line prev last -> first, prev first -> first; null permutes within line
    L=[t for p in P for t in p if len(t)>=4]
    print(' horizontal last->first (interior)          :',realnull([([w[-1] for w in t[1:-1]],[w[0] for w in t[2:]]) for t in L],nperm=60))
    print(' horizontal first->first (interior)         :',realnull([([w[0] for w in t[1:-1]],[w[0] for w in t[2:]]) for t in L],nperm=60))
    print(' horizontal first(tok1)->first(tok2)        :',realnull([([t[0][0] for t in p],[t[1][0] for t in p]) for p in P if all(len(x)>1 for x in p)]))
