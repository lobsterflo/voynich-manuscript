import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, gzip, random, collections as C
ROOT=_REPO + '/'
rng=random.Random(1)
def stats(ws,n):
    ws=ws[:n]; c=C.Counter(ws); r=sorted(c.values(),reverse=True)
    rep=sum(a==b for a,b in zip(ws,ws[1:])); exp=sum(v*(v-1) for v in c.values())/(n*(n-1))*(n-1)
    return len(c)/n, sum(v==1 for v in r)/len(c), sum(r[:10])/n, sum(r[:100])/n, rep/exp if exp else 0
for name,path in (('Latin','research/corpora/latin_alc/words.json.gz'),('French','research/old_french/analysis/corpus_words.json.gz'),('Italian','research/corpora/italian_wikisource/words.json.gz'),('German','research/corpora/german_ref/words.json.gz')):
    W=json.loads(gzip.decompress(open(ROOT+path,'rb').read()))
    ks=[k for k in sorted(W) if len(W[k])>=23000]
    rng.shuffle(ks)
    for n in (11044,22778):
        rows=[stats(W[k],n) for k in ks[:12]]
        m=[sum(r[i] for r in rows)/len(rows) for i in range(5)]
        print('%-8s n=%5d texts=%2d  types/token %.3f  hapax share %.3f  top10 %.3f  top100 %.3f  adjacent-repeat ratio %.2f'%(name,n,len(rows),*m))
print('Voynich  A: 0.292 0.698 0.161 0.455 1.12 | B: 0.210 0.670 0.147 0.478 1.00 (ledger L4, L15)')
