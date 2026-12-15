import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, math, collections as C, csv, re, random
import numpy as np
ROOT=_REPO + '/'
recs=[json.loads(l) for l in open(ROOT+'research/results/H_records.jsonl')]
faces={r['page']:r for r in csv.DictReader(open(ROOT+'research/metadata_audit/faces.csv'))}
rng=random.Random(7)
U=re.compile('ckh|cth|cph|cfh|ch|sh|.')
def units(w): return U.findall(w)
CORE={'k','t','p','f','ckh','cth','cph','cfh','ch','sh'}
def core(w): return '.'.join(u for u in units(w) if u in CORE)
def gall(w): return '.'.join(u for u in units(w) if u in {'k','t','p','f','ckh','cth','cph','cfh'})
def bench(w): return '.'.join(u for u in units(w) if u in {'ch','sh'})
def suffix(w):
    m=re.search(r'(aiin|aiiin|ain|oiin|iin|in|am|om|edy|eedy|ody|dy|ey|eey|eeey|y|ol|al|or|ar|l|r|s|d|o|m|n)$',w); return m.group(1) if m else '?'
def prefix(w):
    m=re.match(r'(qo|q|o|ch|sh|d|y|s|k|t|p|f|a|l|r|c|e)',w); return m.group(1) if m else '?'
def stem(w):
    w2=re.sub(r'^(qo|q|o|y|d(?=ch|sh)|s(?=ch|sh))','',w); w2=re.sub(r'(aiin|aiiin|ain|iin|in|am|dy|y|ol|al|or|ar|l|r|m|n|s)$','',w2); return w2
def H(c):
    n=sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values() if v)
def MI(p): return H(C.Counter(x for x,_ in p))+H(C.Counter(y for _,y in p))-H(C.Counter(p))
def lines(L,ill=None):
    out=[]
    for r in recs:
        if r['kind'][0]!='P': continue
        f=faces.get(r['page'])
        if not f or f['currier_language_strict']!=L: continue
        if ill and f['illustration']!=ill: continue
        for s in r['segments']:
            if all(t for t in s) and len(s)>=2: out.append(s)
    return out
feats={'whole':lambda w:w,'core(gallows+bench)':core,'gallows only':gall,'bench only':bench,'stem (dress stripped)':stem,'suffix':suffix,'prefix':prefix}
for L in ('A','B'):
    ls=lines(L)
    print(f'--- {L}: {sum(len(l) for l in ls)} tokens in fully certain segments')
    for name,f in feats.items():
        fl=[[f(w) for w in l] for l in ls]
        real=MI([(a,b) for l in fl for a,b in zip(l,l[1:])])
        nulls=[]
        for _ in range(20):
            sh=[rng.sample(l,len(l)) for l in fl]
            nulls.append(MI([(a,b) for l in sh for a,b in zip(l,l[1:])]))
        ent=H(C.Counter(x for l in fl for x in l)); nt=len(set(x for l in fl for x in l))
        print(f'   {name:24s} types {nt:5d} H {ent:5.2f}  adjacent MI real {real:.3f} null {np.mean(nulls):.3f}  excess {real-np.mean(nulls):+.3f} (sd {np.std(nulls):.3f})')
    # cross: suffix(prev)->prefix(cur) and stem->stem at lag 2
    for name,(f,g) in {'suffix(prev)->prefix(cur)':(suffix,prefix),'prefix(prev)->suffix(cur)':(prefix,suffix),'suffix(prev)->core(cur)':(suffix,core),'core(prev)->prefix(cur)':(core,prefix)}.items():
        real=MI([(f(a),g(b)) for l in ls for a,b in zip(l,l[1:])])
        nulls=[MI([(f(a),g(b)) for l in ls for l2 in [rng.sample(l,len(l))] for a,b in zip(l2,l2[1:])]) for _ in range(20)]
        print(f'   {name:24s} excess {real-np.mean(nulls):+.3f} (sd {np.std(nulls):.3f})')
# within-token dependence between prefix, core, suffix
for L in ('A','B'):
    ws=[w for l in lines(L) for w in l]
    for name,(f,g) in {'prefix~suffix':(prefix,suffix),'prefix~core':(prefix,core),'core~suffix':(core,suffix)}.items():
        real=MI([(f(w),g(w)) for w in ws]); ys=[g(w) for w in ws]
        nulls=[]
        for _ in range(10):
            rng.shuffle(ys); nulls.append(MI(list(zip([f(w) for w in ws],ys))))
        print(f'   {L} within-token {name}: MI excess {real-np.mean(nulls):.3f}')
# A vs B herbal: which reductions coincide?
def jsd(a,b):
    na,nb=sum(a.values()),sum(b.values()); s=0
    for k in set(a)|set(b):
        p,q=a.get(k,0)/na,b.get(k,0)/nb; m=(p+q)/2
        if p: s+=.5*p*math.log2(p/m)
        if q: s+=.5*q*math.log2(q/m)
    return s
A=[w for l in lines('A','H') for w in l]; B=[w for l in lines('B','H') for w in l]
rng.shuffle(A); h=len(B)
print(f'--- herbal A ({len(A)}) vs herbal B ({len(B)}): JSD of reduced-token distributions; yardstick = two random herbal-A samples of B size')
for name,f in feats.items():
    print(f'   {name:24s} A-vs-B {jsd(C.Counter(map(f,A[:h])),C.Counter(map(f,B))):.3f}   A-vs-A {jsd(C.Counter(map(f,A[:h])),C.Counter(map(f,A[h:2*h]))):.3f}')
