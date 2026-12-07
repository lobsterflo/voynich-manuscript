import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, collections, random, math
random.seed(7)
R=[json.loads(l) for l in open(_REPO + '/research/results/H_records.jsonl')]
C=collections.Counter
def jsd(a,b):
    ks=set(a)|set(b); na=sum(a.values()); nb=sum(b.values()); s=0
    for k in ks:
        p=a.get(k,0)/na; q=b.get(k,0)/nb; m=(p+q)/2
        if p: s+=0.5*p*math.log2(p/m)
        if q: s+=0.5*q*math.log2(q/m)
    return s
P=[r for r in R if r['kind'].startswith('P')]
# para-first flag
prev=None
for r in P:
    r['pf']= r['marker'] in '@*' or prev is None or prev['page']!=r['page'] or '<$>' in prev['body']
    prev=r
for lang in ['A','B']:
    S=[r for r in P if r['meta'].get('L')==lang]
    li=[];lf=[];inter=[];pre=[];post=[]
    lens=collections.defaultdict(list)
    for r in S:
        segs=r['segments']
        flat=[(si,ti,t) for si,s in enumerate(segs) for ti,t in enumerate(s)]
        n=len(flat)
        for idx,(si,ti,t) in enumerate(flat):
            if t is None: continue
            first = idx==0; last = idx==n-1
            isPost = ti==0 and si>0
            isPre = ti==len(segs[si])-1 and si<len(segs)-1
            if first: li.append(t)
            if last: lf.append(t)
            if isPost: post.append(t)
            if isPre: pre.append(t)
            if not(first or last or isPost or isPre): inter.append(t)
            if n>=6:
                key='first' if first else 'last' if last else 'second' if idx==1 else 'penult' if idx==n-2 else 'interior'
                lens[key].append(len(t))
    print('==',lang,'tokens: line-init',len(li),'line-final',len(lf),'post-gap',len(post),'pre-gap',len(pre),'interior',len(inter))
    f=lambda L:C(t[0] for t in L); g=lambda L:C(t[-1] for t in L)
    def base(n,fn,ref):
        v=[jsd(fn(random.sample(inter,n)),ref) for _ in range(200)]
        return sum(v)/len(v)
    print(' first glyph JSD: line-init vs interior %.3f | post-gap vs interior %.3f (sampling baseline %.3f) | post-gap vs line-init %.3f'%(jsd(f(li),f(inter)),jsd(f(post),f(inter)),base(len(post),f,f(inter)),jsd(f(post),f(li))))
    print(' last glyph JSD: line-final vs interior %.3f | pre-gap vs interior %.3f (baseline %.3f) | pre-gap vs line-final %.3f'%(jsd(g(lf),g(inter)),jsd(g(pre),g(inter)),base(len(pre),g,g(inter)),jsd(g(pre),g(lf))))
    for nm,L in [('line-final',lf),('pre-gap',pre),('interior',inter)]:
        print('   m-final share',nm,'%.4f'%(sum(t[-1]=='m' for t in L)/len(L)), ' g-final %.4f'%(sum(t[-1]=='g' for t in L)/len(L)))
    for nm,L in [('line-init',li),('post-gap',post),('interior',inter)]:
        c=f(L); n=len(L)
        print('   first glyph',nm,' '.join('%s %.3f'%(k,c[k]/n) for k in 'oqcsdykptlra'))
    print(' mean token length by position (lines>=6 slots):',{k:round(sum(v)/len(v),2) for k,v in lens.items()})
    # paragraph first lines: p/f share excluding the first token
    for nm,cond in [('para-first',True),('other',False)]:
        toks=[t for r in S if r['pf']==cond for s in r['segments'] for t in s if t]
        nonfirst=[t for r in S if r['pf']==cond for t in [x for s in r['segments'] for x in s][1:] if t]
        gl=C(ch for t in nonfirst for ch in t); n=sum(gl.values())
        print('   %s lines: non-first tokens %d ; glyph share p %.4f f %.4f t %.4f k %.4f ; tokens containing p/f %.4f'%(nm,len(nonfirst),gl['p']/n,gl['f']/n,gl['t']/n,gl['k']/n,sum(('p' in t or 'f' in t) for t in nonfirst)/len(nonfirst)))
