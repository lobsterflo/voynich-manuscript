import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, csv, math, random, collections as C
ROOT=_REPO + '/'
faces={r['page']:r for r in csv.DictReader(open(ROOT+'research/metadata_audit/faces.csv'))}
recs=[json.loads(l) for l in open(ROOT+'research/results/H_records.jsonl')]
rng=random.Random(11)
prose=[r for r in recs if r['kind']=='P0']
def lang(r): return faces[r['page']]['currier_language_strict']
def first_tok(r):
    s=r['segments'][0] if r['segments'] else []
    return s[0] if s and s[0] else None
# paragraphs: runs within a page starting at a non-'+' marker; keep continuation lines only
def paragraphs(L):
    paras=[];cur=None;page=None
    for r in prose:
        if lang(r)!=L: continue
        if r['page']!=page or r['marker']!='+':
            cur=[];paras.append(cur);page=r['page']
            continue          # paragraph-opening line itself is left out
        cur.append(r)
    return [p for p in paras if len(p)>=2]
def ratio(paras,feat,lag,reps=300):
    seqs=[[feat(r) for r in p] for p in paras]
    def count(ss): return sum(1 for s in ss for i in range(len(s)-lag) if s[i] is not None and s[i]==s[i+lag])
    n=sum(1 for s in seqs for i in range(len(s)-lag) if s[i] is not None and s[i+lag] is not None)
    obs=count(seqs);nulls=[]
    for _ in range(reps):
        sh=[]
        for s in seqs:
            s2=s[:];rng.shuffle(s2);sh.append(s2)
        nulls.append(count(sh))
    m=sum(nulls)/reps;sd=(sum((v-m)**2 for v in nulls)/reps)**.5
    return obs,m,sd,n
for L in ('A','B'):
    P=paragraphs(L)
    print(L,'paragraphs',len(P),'continuation lines',sum(map(len,P)))
    feats={'init first glyph':lambda r:(first_tok(r) or [None])[0],
           'init first2':lambda r:(first_tok(r) or '')[:2] or None,
           'init token':first_tok,
           'init token minus first glyph':lambda r:(first_tok(r)[1:] if first_tok(r) and len(first_tok(r))>1 else None),
           'second tok first glyph':lambda r:(r['segments'][0][1][0] if r['segments'] and len(r['segments'][0])>1 and r['segments'][0][1] else None),
           'final last glyph':lambda r:(r['segments'][-1][-1][-1] if r['segments'] and r['segments'][-1] and r['segments'][-1][-1] else None)}
    for nm,f in feats.items():
        out=[]
        for lag in (1,2,3,4,5,6):
            o,m,sd,n=ratio(P,f,lag)
            out.append('L%d %.2f(z%+.1f)'%(lag,o/m if m else float('nan'),(o-m)/sd if sd else 0))
        print('  %-28s'%nm,' '.join(out))
    # transition matrix for line-initial first glyph
    f=feats['init first glyph']
    pairs=[(f(a),f(b)) for p in P for a,b in zip(p,p[1:]) if f(a) and f(b)]
    n=len(pairs);ca=C.Counter(a for a,_ in pairs);cb=C.Counter(b for _,b in pairs);cj=C.Counter(pairs)
    print('  n pairs',n,'marginal',[(g,round(c/n,3)) for g,c in cb.most_common(10)])
    rows=[]
    for (a,b),v in cj.items():
        e=ca[a]*cb[b]/n
        if e>=8: rows.append(((v-e)/math.sqrt(e),a,b,v,round(e,1)))
    rows.sort()
    print('  most under-represented',[(a+'>'+b,v,e) for z,a,b,v,e in rows[:8]])
    print('  most over-represented',[(a+'>'+b,v,e) for z,a,b,v,e in rows[-8:]])
    asym=[(abs(cj[(a,b)]-cj[(b,a)])/math.sqrt(cj[(a,b)]+cj[(b,a)]),a,b,cj[(a,b)],cj[(b,a)]) for a in ca for b in ca if a<b and cj[(a,b)]+cj[(b,a)]>=20]
    asym.sort(reverse=True)
    print('  order asymmetry top',[(a+b,x,y,round(z,1)) for z,a,b,x,y in asym[:6]])
    # same-diagonal detail
    print('  diagonal',[(g,cj[(g,g)],round(ca[g]*cb[g]/n,1)) for g,_ in cb.most_common(8)])
    # interior control: first glyph of token at slot 3 in consecutive lines
# by hand label within B / by section
for key in ('illustration','hand_strict'):
    groups=C.defaultdict(list)
    page=None;cur=None
    for r in prose:
        if r['page']!=page or r['marker']!='+':
            cur=[];groups[(lang(r),faces[r['page']][key])].append(cur);page=r['page'];continue
        cur.append(r)
    for g,P in sorted(groups.items()):
        P=[p for p in P if len(p)>=2]
        if sum(map(len,P))<150: continue
        o,m,sd,n=ratio(P,lambda r:(first_tok(r) or [None])[0],1)
        print(key,g,'lines',sum(map(len,P)),'lag1 ratio %.2f z %+.1f (obs %d exp %.1f)'%(o/m,(o-m)/sd,o,m))
