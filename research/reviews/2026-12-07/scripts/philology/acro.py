import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
# Reviewer's own rough measurement (NOT project code). Vertical sequence of line-initial glyphs.
import json, csv, re, random, collections, statistics as st, gzip, math
R=_REPO + '/research/'
recs=[json.loads(l) for l in open(R+'results/H_records.jsonl')]
faces={r['page']:r for r in csv.DictReader(open(R+'metadata_audit/faces.csv'))}
random.seed(11)
def toks(r): return [w for s in r['segments'] for w in s if w]
paras=[];cur=[]
for r in recs:
    if r['kind'][0]!='P': continue
    if cur and (cur[-1]['page']!=r['page'] or r['marker'] in '@*'): paras.append(cur);cur=[]
    cur.append(r)
    if '<$>' in r['body']: paras.append(cur);cur=[]
if cur: paras.append(cur)
def lagstats(seqs, lags=range(1,7), nperm=400):
    out={}
    for lag in lags:
        obs=sum(sum(a==b for a,b in zip(s,s[lag:])) for s in seqs)
        sims=[]
        for _ in range(nperm):
            t=0
            for s in seqs:
                sh=s[:];random.shuffle(sh); t+=sum(a==b for a,b in zip(sh,sh[lag:]))
            sims.append(t)
        m=st.mean(sims);sd=st.pstdev(sims)
        out[lag]=(obs,round(m,1),round(obs/m,3),round((obs-m)/sd,1))
    return out
def seqs_for(lang,f,drop_first=True,minlen=4,sel=None):
    S=[]
    for p in paras:
        if lang and faces[p[0]['page']]['currier_language_strict']!=lang: continue
        rows=p[1:] if drop_first else p
        s=[f(toks(r)) for r in rows if (sel(toks(r)) if sel else toks(r))]
        s=[x for x in s if x is not None]
        if len(s)>=minlen: S.append(s)
    return S
for lang in ('A','B'):
    print('==',lang)
    print(' line-initial first glyph   ',lagstats(seqs_for(lang,lambda t:t[0][:1])))
    print(' line-initial first 2 glyphs',lagstats(seqs_for(lang,lambda t:t[0][:2])))
    print(' line-initial whole token   ',lagstats(seqs_for(lang,lambda t:t[0])))
    print(' 2nd token first glyph      ',lagstats(seqs_for(lang,lambda t:t[1][:1],sel=lambda t:len(t)>1)))
    print(' 2nd token first 2 glyphs   ',lagstats(seqs_for(lang,lambda t:t[1][:2],sel=lambda t:len(t)>1)))
    print(' 3rd token first 2 glyphs   ',lagstats(seqs_for(lang,lambda t:t[2][:2],sel=lambda t:len(t)>2)))
    print(' line-final last glyph      ',lagstats(seqs_for(lang,lambda t:t[-1][-1:],drop_first=False)))
    print(' line-final last 2 glyphs   ',lagstats(seqs_for(lang,lambda t:t[-1][-2:],drop_first=False)))
    c=collections.Counter(x for s in seqs_for(lang,lambda t:t[0][:1]) for x in s); n=sum(c.values())
    print(' line-initial first-glyph freq:',[(k,round(v/n,3)) for k,v in c.most_common(12)])
    # per-glyph lag1
    S=seqs_for(lang,lambda t:t[0][:1]); pair=collections.Counter((a,b) for s in S for a,b in zip(s,s[1:])); tot=sum(pair.values())
    print(' lag1 same-glyph obs vs indep:',[(g,pair[(g,g)],round(tot*(c[g]/n)**2,1)) for g,_ in c.most_common(8)])
# horizontal control: first glyph of adjacent tokens within lines (interior)
for lang in ('A','B'):
    S=[[w[:2] for w in toks(r)[1:]] for p in paras if faces[p[0]['page']]['currier_language_strict']==lang for r in p if len(toks(r))>=5]
    print('horizontal interior first2',lang,lagstats(S,lags=(1,2,3),nperm=100))
# natural-language letter stream reference: identity at lag k / chance
fr=json.load(gzip.open(R+'old_french/analysis/corpus_words.json.gz'))
for name,path in (('french',R+'old_french/analysis/corpus_words.json.gz'),('latin',R+'corpora/latin_alc/words.json.gz'),('italian',R+'corpora/italian_wikisource/words.json.gz'),('german',R+'corpora/german_ref/words.json.gz')):
    d=json.load(gzip.open(path)); s=''.join(w for k in sorted(d)[:30] for w in d[k][:8000])
    c=collections.Counter(s);n=len(s);ch=sum((v/n)**2 for v in c.values())
    print(name,'letters lag ratio',[round(sum(a==b for a,b in zip(s,s[k:]))/(n-k)/ch,2) for k in range(1,7)])
    # word-initial letters only (acrostic of word initials)
    wi=''.join(w[0] for k in sorted(d)[:30] for w in d[k][:8000]);c=collections.Counter(wi);n=len(wi);ch=sum((v/n)**2 for v in c.values())
    print(name,'word-initials lag ratio',[round(sum(a==b for a,b in zip(wi,wi[k:]))/(n-k)/ch,2) for k in range(1,7)])
