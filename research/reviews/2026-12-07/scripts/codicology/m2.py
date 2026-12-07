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
def mi(pairs):
    n=len(pairs); a=C(x for x,_ in pairs); b=C(y for _,y in pairs); ab=C(pairs)
    return sum(c/n*math.log2(c*n/(a[x]*b[y])) for (x,y),c in ab.items())
def mi_corr(pairs,k=30):
    obs=mi(pairs); xs=[x for x,_ in pairs]; ys=[y for _,y in pairs]; nul=[]
    for _ in range(k):
        random.shuffle(ys); nul.append(mi(list(zip(xs,ys))))
    return obs-sum(nul)/k
P=[r for r in R if r['kind'].startswith('P')]
for lang in ['A','B']:
    S=[r for r in P if r['meta'].get('L')==lang]
    li=[];lfm=[];lfd=[];inter=[];pre=[];post=[]
    jw=[];jg=[]
    for r in S:
        segs=r['segments']; cut = len(segs)>1 and not segs[-1]
        segs=[s for s in segs if s]
        if not segs: continue
        for si,s in enumerate(segs):
            for ti,t in enumerate(s):
                if ti>0 and t and s[ti-1]: jw.append((s[ti-1][-1],t[0]))
                if t is None: continue
                first = si==0 and ti==0; last = si==len(segs)-1 and ti==len(s)-1
                isPost = ti==0 and si>0; isPre = ti==len(s)-1 and si<len(segs)-1
                if first: li.append(t)
                if last: (lfd if cut else lfm).append(t)
                if isPost and not last: post.append(t)
                if isPre and not first: pre.append(t)
                if not(first or last or isPost or isPre): inter.append(t)
            if si>0 and segs[si-1][-1] and s[0]: jg.append((segs[si-1][-1][-1],s[0][0]))
    print('==',lang,'line-init',len(li),'final@margin',len(lfm),'final@drawing',len(lfd),'post-gap',len(post),'pre-gap',len(pre),'interior',len(inter))
    f=lambda L:C(t[0] for t in L); g=lambda L:C(t[-1] for t in L)
    def base(n,fn,ref):
        v=[jsd(fn(random.sample(inter,n)),ref) for _ in range(200)]
        return sum(v)/len(v)
    print(' first glyph JSD vs interior: line-init %.3f | post-gap %.3f (sampling baseline %.3f) ; post-gap vs line-init %.3f'%(jsd(f(li),f(inter)),jsd(f(post),f(inter)),base(len(post),f,f(inter)),jsd(f(post),f(li))))
    print(' last glyph JSD vs interior: final@margin %.3f | final@drawing %.3f (base %.3f) | pre-gap %.3f (base %.3f) ; final@drawing vs final@margin %.3f ; pre-gap vs final@margin %.3f'%(jsd(g(lfm),g(inter)),jsd(g(lfd),g(inter)),base(len(lfd),g,g(inter)),jsd(g(pre),g(inter)),base(len(pre),g,g(inter)),jsd(g(lfd),g(lfm)),jsd(g(pre),g(lfm))))
    for nm,L in [('final@margin',lfm),('final@drawing',lfd),('pre-gap',pre),('interior',inter)]:
        print('   %-14s m-final %.4f g-final %.4f  mean len %.2f'%(nm,sum(t[-1]=='m' for t in L)/len(L),sum(t[-1]=='g' for t in L)/len(L),sum(map(len,L))/len(L)))
    for nm,L in [('line-init',li),('post-gap',post),('interior',inter)]:
        c=f(L); n=len(L)
        print('   first glyph %-10s'%nm,' '.join('%s %.3f'%(k,c[k]/n) for k in 'oqcsdykptlra'),' mean len %.2f'%(sum(map(len,L))/n))
    print(' coupling last->first (plug-in MI minus shuffle): within-segment %.3f (n=%d) ; across drawing gap %.3f (n=%d)'%(mi_corr(jw),len(jw),mi_corr(jg),len(jg)))
    sub=[mi_corr(random.sample(jw,len(jg)),10) for _ in range(20)]
    print('   within-segment subsampled to gap n: mean %.3f range %.3f..%.3f'%(sum(sub)/20,min(sub),max(sub)))
