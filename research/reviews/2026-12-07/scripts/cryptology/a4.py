import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, math, collections as C, csv, re
ROOT=_REPO + '/'
recs=[json.loads(l) for l in open(ROOT+'research/results/H_records.jsonl')]
faces={r['page']:r for r in csv.DictReader(open(ROOT+'research/metadata_audit/faces.csv'))}
def toks(L,ill=None):
    out=[]
    for r in recs:
        if r['kind'][0]!='P': continue
        f=faces.get(r['page'])
        if not f or f['currier_language_strict']!=L: continue
        if ill and f['illustration']!=ill: continue
        out+=[t for s in r['segments'] for t in s if t]
    return out
def jsd(a,b):
    na,nb=sum(a.values()),sum(b.values()); ks=set(a)|set(b); s=0
    for k in ks:
        p,q=a.get(k,0)/na,b.get(k,0)/nb; m=(p+q)/2
        if p: s+=.5*p*math.log2(p/m)
        if q: s+=.5*q*math.log2(q/m)
    return s
A,B=toks('A','H'),toks('B','H')
print('herbal A tokens',len(A),'herbal B tokens',len(B))
ca,cb=C.Counter(A),C.Counter(B)
ta=[w for w,_ in ca.most_common(30)]; tb=[w for w,_ in cb.most_common(30)]
print('top-30 overlap',len(set(ta)&set(tb)))
print('share of herbal-B tokens whose type occurs in herbal A:',round(sum(c for w,c in cb.items() if w in ca)/len(B),3),'; reverse:',round(sum(c for w,c in ca.items() if w in cb)/len(A),3))
ga,gb=C.Counter(''.join(A)),C.Counter(''.join(B))
print('glyph unigram JSD herbal A vs B',round(jsd(ga,gb),4))
def bg(ts):
    c=C.Counter()
    for t in ts:
        for x,y in zip(t,t[1:]): c[x+y]+=1
    return c
ba,bb=bg(A),bg(B)
print('within-token glyph-bigram JSD herbal A vs B',round(jsd(ba,bb),4))
na,nb=sum(ba.values()),sum(bb.values())
d=sorted(((bb.get(k,0)/nb-ba.get(k,0)/na),k) for k in set(ba)|set(bb))
print('bigrams most B-heavy (per 1000):',[(k,round(1000*ba.get(k,0)/na,1),round(1000*bb.get(k,0)/nb,1)) for _,k in d[-8:]])
print('bigrams most A-heavy (per 1000):',[(k,round(1000*ba.get(k,0)/na,1),round(1000*bb.get(k,0)/nb,1)) for _,k in d[:8]])
# split-half JSD within A as yardstick
import random; random.seed(1); random.shuffle(A); h=len(B)
print('yardstick: bigram JSD between two random herbal-A samples of B size:',round(jsd(bg(A[:h]),bg(A[h:2*h])),4))
