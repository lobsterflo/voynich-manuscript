import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
# Reviewer's own rough measurements (NOT project code). Read-only on the repository.
import json, csv, re, random, collections, statistics as st, gzip, sys
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from syllib import syllabify
R=_REPO + '/research/'
recs=[json.loads(l) for l in open(R+'results/H_records.jsonl')]
faces={r['page']:r for r in csv.DictReader(open(R+'metadata_audit/faces.csv'))}
random.seed(7)
def toks(r): return [w for s in r['segments'] for w in s if w]
# paragraphs
paras=[];cur=[]
for r in recs:
    if r['kind'][0]!='P': continue
    if cur and (cur[-1]['page']!=r['page'] or r['marker'] in '@*'): paras.append(cur);cur=[]
    cur.append(r)
    if '<$>' in r['body']: paras.append(cur);cur=[]
if cur: paras.append(cur)
print('paragraphs',len(paras),'lines',sum(map(len,paras)))
# ---- M1 rhyme: last-k glyph match of line-final tokens at line lag 1,2 vs within-paragraph shuffle
for lang in 'AB':
    for k in (1,2,3):
        obs=collections.Counter();nul=collections.Counter();n=collections.Counter()
        for p in paras:
            if faces[p[0]['page']]['currier_language_strict']!=lang: continue
            body=[toks(r)[-1][-k:] for r in p[:-1] if toks(r) and len(toks(r)[-1])>=k]   # drop paragraph-final line
            if len(body)<4: continue
            for lag in (1,2):
                obs[lag]+=sum(a==b for a,b in zip(body,body[lag:])); n[lag]+=len(body)-lag
                for _ in range(200):
                    sh=body[:];random.shuffle(sh)
                    nul[lag]+=sum(a==b for a,b in zip(sh,sh[lag:]))/200
        print(f'rhyme {lang} last{k}: lag1 obs/null={obs[1]/nul[1]:.3f} (n={n[1]}, obs={obs[1]}), lag2 obs/null={obs[2]/nul[2]:.3f}')
# same for first tokens (anaphora) for comparison
for lang in 'AB':
    obs=collections.Counter();nul=collections.Counter()
    for p in paras:
        if faces[p[0]['page']]['currier_language_strict']!=lang: continue
        body=[toks(r)[0][:2] for r in p[1:] if toks(r)]
        if len(body)<4: continue
        for lag in (1,2):
            obs[lag]+=sum(a==b for a,b in zip(body,body[lag:]))
            for _ in range(200):
                sh=body[:];random.shuffle(sh); nul[lag]+=sum(a==b for a,b in zip(sh,sh[lag:]))/200
    print(f'line-initial first2 {lang}: lag1 {obs[1]/nul[1]:.3f} lag2 {obs[2]/nul[2]:.3f}')
# ---- M2 labels: recurrence of label tokens in same-page prose vs other pages of same illustration class
prose=collections.defaultdict(list);labels=collections.defaultdict(list)
for r in recs:
    (prose if r['kind'][0]=='P' else labels if r['kind'][0]=='L' else collections.defaultdict(list))[r['page']].extend(toks(r))
alltoks=[t for p in prose.values() for t in p]
print('label tokens',sum(map(len,labels.values())),'mean len',st.mean(len(t) for l in labels.values() for t in l),'prose mean len',st.mean(map(len,alltoks)))
freq=collections.Counter(alltoks)
labt=[t for l in labels.values() for t in l]
print('label tokens that are prose types anywhere: %.3f ; label types hapax-in-labels share %.3f'%(sum(t in freq for t in labt)/len(labt), sum(1 for v in collections.Counter(labt).values() if v==1)/len(set(labt))))
by=collections.defaultdict(lambda:[0,0,0.0,0])
for pg,ls in labels.items():
    ill=faces[pg]['illustration']; own=prose.get(pg,[])
    if len(own)<30: continue
    others=[q for q in prose if q!=pg and faces[q]['illustration']==ill and len(prose[q])>=len(own)]
    if not others: continue
    so=set(own); hit=sum(t in so for t in ls)
    base=st.mean(sum(t in set(random.sample(prose[q],len(own))) for t in ls) for q in others for _ in range(5))
    b=by[ill]; b[0]+=len(ls); b[1]+=hit; b[2]+=base; b[3]+=1
for ill,(n,h,b,k) in by.items(): print(f'labels sect {ill}: pages {k}, label tokens {n}, same-page prose hits {h} ({h/n:.3f}), other-page baseline {b:.1f} ({b/n:.3f}), ratio {h/max(b,1e-9):.2f}')
# ---- M3 raggedness of non-final lines (glyph-count proxy), no drawing interruptions
def width(r):
    b=re.sub(r'<[^>]*>','',r['body']).replace('!','').replace('%','').strip()
    return len(b)
tw=[len(t)+1 for t in alltoks]
def slack_sim(units_per_word, W, n=4000):
    out=[];used=0
    for wu in units_per_word:
        need=sum(random.choice(tw) for _ in wu)
        if used+need>W and used>0:
            out.append(used);used=0
            if len(out)>=n: break
        used+=need
    return out
fr=json.load(gzip.open(R+'old_french/analysis/corpus_words.json.gz'));ws=[w for k in sorted(fr)[:40] for w in fr[k][:5000]]
for ill in ('T','S','B','H'):
    rel=[];ws_=[]
    for p in paras:
        if faces[p[0]['page']]['illustration']!=ill: continue
        body=[r for r in p[:-1] if '-' not in r['body']]
        if len(body)<5: continue
        w=[width(r) for r in body]; m=st.median(w); ws_.append(m)
        rel+= [(x-m)/m for x in w]
    if not rel: continue
    W=st.median(ws_)
    def rsd(x):
        m=st.median(x); return st.pstdev([(v-m)/m for v in x])
    print(f'ragged {ill}: lines {len(rel)}, median width {W} chars (~{W/st.mean(tw):.1f} tokens), sd of relative width {st.pstdev(rel):.3f}, share >15% short {sum(v<-0.15 for v in rel)/len(rel):.3f}; '
          f'sim sd: words {rsd(slack_sim([[w] for w in ws],W)):.3f}, syllables {rsd(slack_sim([syllabify(w) for w in ws],W)):.3f}, letters {rsd(slack_sim([list(w) for w in ws],W)):.3f}; '
          f'sim share >15% short: letters {(lambda x:(sum((v-st.median(x))/st.median(x)<-0.15 for v in x)/len(x)))(slack_sim([list(w) for w in ws],W)):.3f}')
