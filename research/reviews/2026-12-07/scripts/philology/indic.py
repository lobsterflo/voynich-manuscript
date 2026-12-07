import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
# Reviewer's own rough measurement (NOT project code). Does the line-initial glyph predict the rest of the line?
import json, csv, random, collections, statistics as st, math
R=_REPO + '/research/'
recs=[json.loads(l) for l in open(R+'results/H_records.jsonl')]
faces={r['page']:r for r in csv.DictReader(open(R+'metadata_audit/faces.csv'))}
random.seed(5)
def toks(r): return [w for s in r['segments'] for w in s if w]
paras=[];cur=[]
for r in recs:
    if r['kind'][0]!='P': continue
    if cur and (cur[-1]['page']!=r['page'] or r['marker'] in '@*'): paras.append(cur);cur=[]
    cur.append(r)
    if '<$>' in r['body']: paras.append(cur);cur=[]
if cur: paras.append(cur)
def G(labels, bags):
    tab=collections.defaultdict(collections.Counter)
    for l,b in zip(labels,bags): tab[l].update(b)
    col=collections.Counter();
    for c in tab.values(): col.update(c)
    N=sum(col.values()); g=0.0
    for l,c in tab.items():
        n=sum(c.values())
        for k,v in c.items(): g+=v*math.log2(v*N/(n*col[k]))
    return g/N   # plug-in MI (bits per interior item) between label and item
def test(lang, labelf, bagf, minl=6, nperm=300):
    groups=[]
    for p in paras:
        if faces[p[0]['page']]['currier_language_strict']!=lang: continue
        rows=[toks(r) for r in p[1:]]; rows=[t for t in rows if len(t)>=minl]
        if len(rows)>=3: groups.append(([labelf(t) for t in rows],[bagf(t) for t in rows]))
    labs=[l for g in groups for l in g[0]]; bags=[b for g in groups for b in g[1]]
    obs=G(labs,bags); sims=[]
    for _ in range(nperm):
        sl=[]
        for g in groups:
            x=g[0][:];random.shuffle(x);sl+=x
        sims.append(G(sl,bags))
    m=st.mean(sims);sd=st.pstdev(sims)
    return f'obs {obs:.4f} null {m:.4f} excess {obs-m:.4f} z {(obs-m)/sd:.1f} (lines {len(labs)})'
for lang in 'AB':
    print('==',lang)
    print(' initial glyph of tok1 -> first glyphs of tokens 3..n :',test(lang,lambda t:t[0][0],lambda t:[w[0] for w in t[2:]]))
    print(' initial glyph of tok2 -> first glyphs of tokens 4..n :',test(lang,lambda t:t[1][0],lambda t:[w[0] for w in t[3:]]))
    print(' initial glyph of tok3 -> first glyphs of tokens 5..n :',test(lang,lambda t:t[2][0],lambda t:[w[0] for w in t[4:]]))
    print(' initial glyph of tok1 -> all glyphs of tokens 3..n   :',test(lang,lambda t:t[0][0],lambda t:[c for w in t[2:] for c in w]))
    print(' initial glyph of tok2 -> all glyphs of tokens 4..n   :',test(lang,lambda t:t[1][0],lambda t:[c for w in t[3:] for c in w]))
    print(' initial glyph of tok1 -> last glyphs of tokens 3..n  :',test(lang,lambda t:t[0][0],lambda t:[w[-1] for w in t[2:]]))
    print(' initial glyph of tok2 -> last glyphs of tokens 4..n  :',test(lang,lambda t:t[1][0],lambda t:[w[-1] for w in t[3:]]))
    # is tok1 minus its first glyph a normal token? share of line-initial tokens whose remainder is an attested interior type vs same for interior tokens
    interior=collections.Counter(w for p in paras if faces[p[0]['page']]['currier_language_strict']==lang for r in p for w in toks(r)[1:])
    first=[toks(r)[0] for p in paras if faces[p[0]['page']]['currier_language_strict']==lang for r in p[1:] if toks(r)]
    inter=[w for p in paras if faces[p[0]['page']]['currier_language_strict']==lang for r in p for w in toks(r)[1:]]
    def share(ws,f): 
        ws=[w for w in ws if len(w)>=3]; return round(sum(f(w) for w in ws)/len(ws),3)
    print(' line-initial tokens: whole is interior type',share(first,lambda w:interior[w]>0),'; stripped of first glyph is interior type',share(first,lambda w:interior[w[1:]]>0))
    samp=random.sample(inter,min(len(inter),5000))
    print(' interior tokens:     whole is other-interior type',share(samp,lambda w:interior[w]>1),'; stripped is interior type',share(samp,lambda w:interior[w[1:]]>0))
    for g in 'oydsqct':
        f=[w for w in first if w[0]==g and len(w)>=3]; i=[w for w in samp if w[0]==g and len(w)>=3]
        if len(f)>20 and len(i)>20: print(f'   {g}: line-initial n={len(f)} stripped-attested {sum(interior[w[1:]]>0 for w in f)/len(f):.2f} whole-attested {sum(interior[w]>0 for w in f)/len(f):.2f} | interior n={len(i)} stripped-attested {sum(interior[w[1:]]>0 for w in i)/len(i):.2f}')
    print(' mean length line-initial',round(st.mean(map(len,first)),2),'interior',round(st.mean(map(len,inter)),2))
