import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, collections, random, math, statistics as st
random.seed(8)
R=[json.loads(l) for l in open(_REPO + '/research/results/H_records.jsonl')]
C=collections.Counter
P=[r for r in R if r['kind'].startswith('P')]
def mi(pairs):
    n=len(pairs); a=C(x for x,_ in pairs); b=C(y for _,y in pairs); ab=C(pairs)
    return sum(c/n*math.log2(c*n/(a[x]*b[y])) for (x,y),c in ab.items())
for lang in 'AB':
    segs=[s for r in P if r['meta'].get('L')==lang for s in r['segments'] if s and all(s)]
    tc=C(t for s in segs for t in s[1:])
    ev=collections.defaultdict(list)   # base R -> list of (prev final, prefix or '')
    for s in segs:
        for a,b in zip(s,s[1:]):
            if tc[b[1:]]>=5 and len(b)>=3 and b[0] in 'qydsolkt' and not (b[0]=='s' and b[1]=='h') and not (b[0]=='c'):
                ev[b[1:]].append((a[-1],b[0]))
            if any(tc[g+b]>=5 for g in 'qydsolkt'):
                ev[b].append((a[-1],''))
    tot=0;n=0;nul=[0]*40; marg=0
    for base,L in ev.items():
        ys=[y for _,y in L]
        if len(L)<20 or min(C(ys).values())<5 or len(set(ys))<2: continue
        xs=[x for x,_ in L]; tot+=mi(L)*len(L); n+=len(L)
        c=C(ys); marg+=-sum(v/len(L)*math.log2(v/len(L)) for v in c.values())*len(L)
        for k in range(40):
            random.shuffle(ys); nul[k]+=mi(list(zip(xs,ys)))*len(L)
    print(lang,'prefix-family events %d: entropy of prefix choice within family %.2f bits ; predicted by previous final: real-null %.3f bits'%(n,marg/n,(tot-st.mean(nul))/n))
    # same but previous final vs line-initial "void": prefix rate at line start vs interior for same bases
    li=C();ii=C()
    for r in P:
        if r['meta'].get('L')!=lang: continue
        T=[t for s in r['segments'] for t in s]
        for i,t in enumerate(T):
            if not t: continue
            if len(t)>=3 and t[0] in 'ydsot' and t[1]!='h' and tc[t[1:]]>=5: (li if i==0 else ii)['pref']+=1
            elif any(tc[g+t]>=1 for g in 'ydsot') : (li if i==0 else ii)['bare']+=1
    print('   prefixable bases: share written with a y/d/s/o/t prefix at line start %.2f (n=%d) vs inside lines %.2f (n=%d)'%(li['pref']/(li['pref']+li['bare']),li['pref']+li['bare'],ii['pref']/(ii['pref']+ii['bare']),ii['pref']+ii['bare']))
