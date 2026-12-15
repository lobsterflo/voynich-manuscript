import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, csv, math, random, collections as C, sys
ROOT=_REPO + '/'
faces={r['page']:r for r in csv.DictReader(open(ROOT+'research/metadata_audit/faces.csv'))}
recs=[json.loads(l) for l in open(ROOT+'research/results/H_records.jsonl')]
rng=random.Random(7)
def H(c):
    n=sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values() if v)
def MI(pairs):
    n=len(pairs); a=C.Counter(x for x,_ in pairs); b=C.Counter(y for _,y in pairs); j=C.Counter(pairs)
    return sum(v/n*math.log2(v*n/(a[x]*b[y])) for (x,y),v in j.items())
def mi_excess(pairs, reps=200):
    xs=[x for x,_ in pairs]; ys=[y for _,y in pairs]; obs=MI(pairs); nulls=[]
    for _ in range(reps):
        rng.shuffle(ys); nulls.append(MI(list(zip(xs,ys))))
    m=sum(nulls)/reps; sd=(sum((v-m)**2 for v in nulls)/reps)**.5
    return obs-m, sd, len(pairs)
prose=[r for r in recs if r['kind'][0]=='P']
labels=[r for r in recs if r['kind'][0]=='L']
def lang(r): return faces[r['page']]['currier_language_strict']
# ---------- M1 labels
ptoks=[w for r in prose for s in r['segments'] for w in s if w]
pc=C.Counter(ptoks)
ltoks=[w for r in labels for s in r['segments'] for w in s if w]
ncert=[sum(1 for s in r['segments'] for w in s if w) for r in labels]
print('M1 label records',len(labels),'tokens',len(ltoks),'records by token count',sorted(C.Counter(ncert).items())[:8])
for k in (1,5,20,100):
    print('  k>=%d: label tokens with prose type count>=k: %.3f | prose tokens (leave-one-out): %.3f'%(k,sum(pc[w]>=k for w in ltoks)/len(ltoks),sum(pc[w]-1>=k for w in ptoks)/len(ptoks)))
single=[w for r in labels for s in [[w for s in r['segments'] for w in s if w]] if len(s)==1 for w in s]
print('  single-token labels',len(single),'share with prose count 0: %.3f, >=20: %.3f'%(sum(pc[w]==0 for w in single)/len(single),sum(pc[w]>=20 for w in single)/len(single)))
print('  mean len label %.2f single-label %.2f prose %.2f'%(sum(map(len,ltoks))/len(ltoks),sum(map(len,single))/len(single),sum(map(len,ptoks))/len(ptoks)))
print('  label first glyph top',C.Counter(w[0] for w in single).most_common(6),'prose first glyph top',[(g,round(c/len(ptoks),3)) for g,c in C.Counter(w[0] for w in ptoks).most_common(6)])
top=[w for w,_ in pc.most_common(30)]
print('  share of single labels in prose top-30 types: %.3f ; prose share of top-30: %.3f'%(sum(w in top for w in single)/len(single),sum(pc[w] for w in top)/len(ptoks)))
# ---------- lines
def flat(r): return [w for s in r['segments'] for w in s]   # None kept
for L in ('A','B'):
    pr=[r for r in prose if lang(r)==L]
    within=[];cross=[]
    for i,r in enumerate(pr):
        for s in r['segments']:
            for a,b in zip(s,s[1:]):
                if a and b: within.append((a,b))
        if i+1<len(pr):
            n=pr[i+1]
            if n['page']==r['page'] and n['marker']=='+' and len(r['segments'])==1 and len(n['segments'])==1:
                a=r['segments'][0][-1]; b=n['segments'][0][0]
                if a and b: cross.append((a,b))
    feats={'last->first':(lambda a:a[-1],lambda b:b[0]),
           'last->second':(lambda a:a[-1],lambda b:b[1] if len(b)>1 else '_'),
           'penult->first':(lambda a:a[-2] if len(a)>1 else '_',lambda b:b[0]),
           'penult->second':(lambda a:a[-2] if len(a)>1 else '_',lambda b:b[1] if len(b)>1 else '_'),
           'last2->first2':(lambda a:a[-2:],lambda b:b[:2]),
           'penult->third':(lambda a:a[-2] if len(a)>1 else '_',lambda b:b[2] if len(b)>2 else '_'),
           'last->last':(lambda a:a[-1],lambda b:b[-1]),
           'first->first':(lambda a:a[0],lambda b:b[0])}
    print('M2',L,'within pairs',len(within),'cross-line pairs',len(cross))
    for name,(f,g) in feats.items():
        c=mi_excess([(f(a),g(b)) for a,b in cross])
        ws=[]
        for _ in range(20):
            sub=rng.sample(within,len(cross)); ws.append(mi_excess([(f(a),g(b)) for a,b in sub],reps=30)[0])
        print('   %-15s cross %.4f (null sd %.4f)   within-matched mean %.4f [min %.4f max %.4f]'%(name,c[0],c[1],sum(ws)/len(ws),min(ws),max(ws)))
    # ---------- M3/M4 vertical edges
    bypage=C.defaultdict(list)
    for r in pr:
        t=[w for w in flat(r) if w]
        if len(t)>=3 and r['kind']=='P0': bypage[r['page']].append(t)
    def vert(feat,lag):
        obs=0;n=0;exp=0.
        for pg,ls in bypage.items():
            v=[feat(t) for t in ls]
            if len(v)<lag+3: continue
            m=sum(v[i]==v[i+lag] for i in range(len(v)-lag)); k=len(v)-lag
            c=C.Counter(v); N=len(v); pm=sum(x*(x-1) for x in c.values())/(N*(N-1))
            obs+=m;n+=k;exp+=pm*k
        return obs,exp,n
    for nm,feat in (('line-final last glyph',lambda t:t[-1][-1]),('line-final last2',lambda t:t[-1][-2:]),('line-final token',lambda t:t[-1]),
                    ('line-initial first glyph',lambda t:t[0][0]),('line-initial first2',lambda t:t[0][:2]),('second-token first glyph',lambda t:t[1][0])):
        out=[]
        for lag in (1,2,3,4):
            o,e,n=vert(nm and feat,lag); out.append('lag%d %.3f (obs %d, n %d)'%(lag,o/e if e else float('nan'),o,n))
        print('M3',L,nm,' | '.join(out))
    # couplet parity: match rate for line pairs (2k,2k+1) vs (2k+1,2k+2) counted from paragraph start is unknown; use page index parity
    for nm,feat in (('line-final last2',lambda t:t[-1][-2:]),):
        ev=[0,0];od=[0,0]
        for pg,ls in bypage.items():
            v=[feat(t) for t in ls]
            for i in range(len(v)-1):
                (ev if i%2==0 else od)[0]+=v[i]==v[i+1]; (ev if i%2==0 else od)[1]+=1
        print('M3',L,'parity match rate even-start %.3f odd-start %.3f'%(ev[0]/ev[1],od[0]/od[1]))
    # M4 acrostic: MI between successive line-initial first glyphs, permutation within page
    seqs=[[t[0][0] for t in ls] for ls in bypage.values() if len(ls)>=4]
    pairs=[(a,b) for s in seqs for a,b in zip(s,s[1:])]
    obs=MI(pairs); nulls=[]
    for _ in range(200):
        pp=[]
        for s in seqs:
            s2=s[:]; rng.shuffle(s2); pp+=list(zip(s2,s2[1:]))
        nulls.append(MI(pp))
    m=sum(nulls)/len(nulls); sd=(sum((v-m)**2 for v in nulls)/len(nulls))**.5
    ini=C.Counter(t[0][0] for ls in bypage.values() for t in ls); inter=C.Counter(w[0] for ls in bypage.values() for t in ls for w in t[1:-1])
    print('M4',L,'line-initial first-glyph entropy %.2f (interior first glyph %.2f); successive-line MI %.4f, within-page-shuffle null %.4f sd %.4f, n=%d'%(H(ini),H(inter),obs,m,sd,len(pairs)))
    fin=C.Counter(t[-1][-1] for ls in bypage.values() for t in ls); interl=C.Counter(w[-1] for ls in bypage.values() for t in ls for w in t[1:-1])
    print('   line-final last-glyph entropy %.2f (interior last %.2f)'%(H(fin),H(interl)))
    # M5 tokens per line
    cnt=C.Counter(len(flat(r)) for r in pr if r['kind']=='P0' and r['marker']=='+')
    n=sum(cnt.values()); mean=sum(k*v for k,v in cnt.items())/n
    print('M5',L,'tokens/line (P0 continuation) mean %.2f sd %.2f'%(mean,(sum(v*(k-mean)**2 for k,v in cnt.items())/n)**.5),sorted(cnt.items()))
