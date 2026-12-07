import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, csv, math, random, collections as C
ROOT=_REPO + '/'
faces={r['page']:r for r in csv.DictReader(open(ROOT+'research/metadata_audit/faces.csv'))}
recs=[json.loads(l) for l in open(ROOT+'research/results/H_records.jsonl')]
rng=random.Random(3)
prose=[r for r in recs if r['kind']=='P0']
def lang(r): return faces[r['page']]['currier_language_strict']
def MI(pairs):
    n=len(pairs); a=C.Counter(x for x,_ in pairs); b=C.Counter(y for _,y in pairs); j=C.Counter(pairs)
    return sum(v/n*math.log2(v*n/(a[x]*b[y])) for (x,y),v in j.items())
for L in ('A','B'):
    paras=[];page=None
    for r in prose:
        if lang(r)!=L: continue
        if r['page']!=page or r['marker']!='+':
            cur=[];paras.append(cur);page=r['page'];continue
        if len(r['segments'])==1 and len(r['segments'][0])>=6 and all(r['segments'][0]): cur.append(r['segments'][0])
    paras=[p for p in paras if len(p)>=3]
    # (1) does the line-initial glyph predict the line's interior? null: permute initial glyphs among lines of the paragraph
    def stat(perm):
        out={}
        for nm,f in (('first glyph of token 2',lambda s:s[1][0]),('first glyph of token 3',lambda s:s[2][0]),('last glyph of token 1',lambda s:s[0][-1]),('2nd glyph of token 1',lambda s:s[0][1] if len(s[0])>1 else '_'),('last glyph of token 3',lambda s:s[2][-1]),('line-final last glyph',lambda s:s[-1][-1])):
            pairs=[]
            for p in paras:
                ini=[s[0][0] for s in p]
                if perm: rng.shuffle(ini)
                pairs+=[(g,f(s)) for g,s in zip(ini,p)]
            out[nm]=MI(pairs)
        return out
    obs=stat(False);nulls=[stat(True) for _ in range(200)]
    print(L,'lines',sum(map(len,paras)))
    for nm in obs:
        v=[x[nm] for x in nulls];m=sum(v)/len(v);sd=(sum((y-m)**2 for y in v)/len(v))**.5
        print('  line-initial glyph -> %-24s MI %.4f null %.4f sd %.4f  excess %.4f (z %+.1f)'%(nm,obs[nm],m,sd,obs[nm]-m,(obs[nm]-m)/sd))
    # (2) initial glyph vs line index within paragraph
    def idxmi(perm):
        pairs=[]
        for p in paras:
            ini=[s[0][0] for s in p]
            if perm: rng.shuffle(ini)
            pairs+=[(min(i,7),g) for i,g in enumerate(ini)]
        return MI(pairs)
    o=idxmi(False);v=[idxmi(True) for _ in range(300)];m=sum(v)/len(v);sd=(sum((y-m)**2 for y in v)/len(v))**.5
    print('  line index in paragraph -> initial glyph: MI %.4f null %.4f sd %.4f (z %+.1f)'%(o,m,sd,(o-m)/sd))
    # (3) last line of paragraph vs others
