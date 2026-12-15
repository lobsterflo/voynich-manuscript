import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, collections, random, math, re, statistics as st
random.seed(13)
R=[json.loads(l) for l in open(_REPO + '/research/results/H_records.jsonl')]
C=collections.Counter
P=[r for r in R if r['kind'].startswith('P')]
def toks(r): return [t for s in r['segments'] for t in s]
def lno(r): return int(re.sub(r'\D','',r['line']) or 0)
def cmi(tr):
    # I(z;x|y) for triples (x,y,z)
    n=len(tr); xyz=C(tr); xy=C((x,y) for x,y,z in tr); yz=C((y,z) for x,y,z in tr); yy=C(y for x,y,z in tr)
    return sum(c/n*math.log2(c*yy[y]/(xy[(x,y)]*yz[(y,z)])) for (x,y,z),c in xyz.items())
for lang in 'AB':
    d=collections.defaultdict(dict)
    for r in P:
        if r['meta'].get('L')!=lang: continue
        T=toks(r)
        if T and T[0]: d[r['page']][lno(r)]=T[0][0]
    seqs=[[dd[k] for k in sorted(dd)] for dd in d.values() if len(dd)>=6]
    tr=[(s[i-2],s[i-1],s[i]) for s in seqs for i in range(2,len(s))]
    obs=cmi(tr)
    # null: permute x within strata of y (keeps both bigram tables' marginals with y)
    by=collections.defaultdict(list)
    for i,(x,y,z) in enumerate(tr): by[y].append(i)
    nul=[]
    for _ in range(200):
        t2=list(tr)
        for y,idx in by.items():
            xs=[tr[i][0] for i in idx]; random.shuffle(xs)
            for i,x in zip(idx,xs): t2[i]=(x,tr[i][1],tr[i][2])
        nul.append(cmi(t2))
    print(lang,'line-initial glyph sequences: %d pages, %d triples ; second-order information I(x_n; x_n-2 | x_n-1) = %.3f, null %.3f sd %.3f -> real-null %.3f bits (z %.1f)'%(len(seqs),len(tr),obs,st.mean(nul),st.pstdev(nul),obs-st.mean(nul),(obs-st.mean(nul))/st.pstdev(nul)))
    # repeated 4-grams of line initials across different pages vs shuffled-within-page null preserving nothing but composition
    def rep(seqs,k=4):
        c=C(); 
        for si,s in enumerate(seqs):
            for g in set(tuple(s[i:i+k]) for i in range(len(s)-k+1)): c[g]+=1
        return sum(v*(v-1)//2 for v in c.values())
    o=rep(seqs); 
    # Markov-1 null: resample each page from the fitted first-order chain
    tr1=collections.defaultdict(C)
    for s in seqs:
        for a,b in zip(s,s[1:]): tr1[a][b]+=1
    nul=[]
    for _ in range(100):
        new=[]
        for s in seqs:
            t=[s[0]]
            for _ in s[1:]:
                c=tr1[t[-1]]
                if not c: t.append(random.choice(s)); continue
                t.append(random.choices(list(c),weights=list(c.values()))[0])
            new.append(t)
        nul.append(rep(new))
    print('   cross-page shared 4-grams of line initials: obs %d vs first-order Markov null %.1f (sd %.1f)'%(o,st.mean(nul),st.pstdev(nul)))
