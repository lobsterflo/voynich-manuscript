import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, collections, random, math, re, statistics as st
random.seed(21)
R=[json.loads(l) for l in open(_REPO + '/research/results/H_records.jsonl')]
C=collections.Counter
P=[r for r in R if r['kind'].startswith('P')]
def toks(r): return [t for s in r['segments'] for t in s]
def lno(r): return int(re.sub(r'\D','',r['line']) or 0)
prev=None
for r in P:
    r['pf']= r['marker']!='+' or prev is None or prev['page']!=r['page'] or '<$>' in prev['body']
    prev=r
def mi(pairs):
    n=len(pairs); a=C(x for x,_ in pairs); b=C(y for _,y in pairs); ab=C(pairs)
    return sum(c/n*math.log2(c*n/(a[x]*b[y])) for (x,y),c in ab.items())
def rn(pairs,k=200):
    if len(pairs)<50: return float('nan'),0
    obs=mi(pairs); xs=[x for x,_ in pairs]; ys=[y for _,y in pairs]; nul=[]
    for _ in range(k): random.shuffle(ys); nul.append(mi(list(zip(xs,ys))))
    return obs-st.mean(nul),(obs-st.mean(nul))/st.pstdev(nul)
for lang in 'AB':
    S=[r for r in P if r['meta'].get('L')==lang]
    ic=C(t for r in S for t in toks(r)[1:-1] if t)
    d=collections.defaultdict(dict)
    for r in S:
        T=toks(r)
        if len(T)>=4 and T[0] and T[1] and T[-1]:
            t=T[0]; cls='plain' if ic[t]>=2 else ('prefixed' if ic[t[1:]]>=2 else 'other')
            d[r['page']][lno(r)]=dict(pf=r['pf'],f=t[0],cls=cls,second=T[1][0],last=T[-1][-1],f2=t[1] if len(t)>1 else '_',n=len(T),T=T)
    J=[(dd[a-1],dd[a]) for dd in d.values() for a in dd if a-1 in dd and not dd[a]['pf']]
    print('==',lang,'junctions',len(J),'class shares of lower line:',dict(C(y['cls'] for _,y in J)))
    def show(nm,pairs):
        v,z=rn(pairs); print('   %-58s n=%4d real-null %.3f bits z %.1f'%(nm,len(pairs),v,z))
    show('first(n-1) -> first(n), all',[(x['f'],y['f']) for x,y in J])
    for c in ('plain','prefixed','other'):
        show('first(n-1) -> first(n), lower line %s'%c,[(x['f'],y['f']) for x,y in J if y['cls']==c])
    show('first(n-1) -> second glyph of first token(n)',[(x['f'],y['f2']) for x,y in J])
    show('first(n-1) -> 2nd token initial(n)',[(x['f'],y['second']) for x,y in J])
    show('last glyph of line(n-1) -> first(n)  [the L20 direction]',[(x['last'],y['f']) for x,y in J])
    show('first(n-1) -> last glyph of line(n)',[(x['f'],y['last']) for x,y in J])
    show('last(n-1) -> last(n)',[(x['last'],y['last']) for x,y in J])
    show('first(n) -> last glyph of same line',[(y['f'],y['last']) for x,y in J])
    show('first(n) -> 2nd token initial, same line',[(y['f'],y['second']) for x,y in J])
    # paragraph-first line above continuation
    Jp=[(dd[a-1],dd[a]) for dd in d.values() for a in dd if a-1 in dd and not dd[a]['pf'] and dd[a-1]['pf']]
    show('first(n-1) -> first(n), upper line is paragraph-first',[(x['f'],y['f']) for x,y in Jp])
    # does a line's initial glyph predict its interior vocabulary? same-initial vs different-initial non-adjacent line pairs on a page: shared interior types
    same=[];diff=[]
    for dd in d.values():
        ks=sorted(dd)
        for i in range(len(ks)):
            for j in range(i+2,min(i+6,len(ks))):
                a,b=dd[ks[i]],dd[ks[j]]
                sa=set(t for t in a['T'][1:-1] if t); sb=set(t for t in b['T'][1:-1] if t)
                if not sa or not sb: continue
                jac=len(sa&sb)/len(sa|sb)
                (same if a['f']==b['f'] else diff).append(jac)
    print('   interior-type Jaccard of line pairs 2-5 apart: same initial %.4f (n=%d) vs different initial %.4f (n=%d)'%(st.mean(same),len(same),st.mean(diff),len(diff)))
