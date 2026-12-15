import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
# Reviewer's own rough calculation (NOT project code). Reads corpora read-only.
import gzip, json, math, random, collections, sys
R=_REPO + '/research/'
SRC={'french':R+'old_french/analysis/corpus_words.json.gz','latin':R+'corpora/latin_alc/words.json.gz',
     'italian':R+'corpora/italian_wikisource/words.json.gz','german':R+'corpora/german_ref/words.json.gz',
     'occitan':R+'corpora/occitan_cometa/words.json.gz'}
V=set('aeiouy')
ONS={'bl','br','cl','cr','dr','fl','fr','gl','gr','pl','pr','tr','vr','ch','ph','th','gn','qu','sc','sp','st','str','scr','spr','sch','schr','schl','schw','sw','zw','kn','kl','kr','pf','gh','lh','nh','tz'}
def syllabify(w):
    # mark vowels; u after q is consonantal
    isv=[c in V for c in w]
    for i,c in enumerate(w):
        if c=='u' and i>0 and w[i-1]=='q' and i+1<len(w) and w[i+1] in V: isv[i]=False
    nuc=[]; i=0
    while i<len(w):
        if isv[i]:
            j=i
            while j<len(w) and isv[j]: j+=1
            nuc.append((i,j)); i=j
        else: i+=1
    if len(nuc)<=1: return [w]
    cuts=[]
    for (a,b),(c,d) in zip(nuc,nuc[1:]):
        cl=w[b:c]
        if not cl: cuts.append(c); continue   # hiatus handled as one nucleus anyway
        k=1
        for n in range(min(len(cl),4),0,-1):
            if n==1 or cl[-n:] in ONS: k=n; break
        cuts.append(c-k)
    out=[];p=0
    for c in cuts: out.append(w[p:c]); p=c
    out.append(w[p:]); return [s for s in out if s]
def H(c):
    n=sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values())
def MI(pairs):
    j=collections.Counter(pairs); a=collections.Counter(); b=collections.Counter()
    for (x,y),v in j.items(): a[x]+=v; b[y]+=v
    return H(a)+H(b)-H(j)
def JSD(c1,c2):
    n1=sum(c1.values()); n2=sum(c2.values()); m=collections.Counter()
    for k,v in c1.items(): m[k]+=v/n1/2
    for k,v in c2.items(): m[k]+=v/n2/2
    def h(c,n): return -sum(v/n*math.log2(v/n) for v in c.values())
    return h(m,1)-(h(c1,n1)+h(c2,n2))/2
def layout(wordunits,cap):
    lines=[];cur=[]
    for wu in wordunits:
        cur.extend((u,i==0,i==len(wu)-1) for i,u in enumerate(wu))
        if len(cur)>=cap: lines.append(cur);cur=[]
    return lines
def stats(name,wordunits,cap=9):
    lines=layout(wordunits,cap)
    within=[];cross=[];internal=[];boundary=[];lastlast=[]
    fs=collections.Counter();fi=collections.Counter();le=collections.Counter();li=collections.Counter()
    rep=0;npairs=0;uni=collections.Counter();prev=None
    for ln in lines:
        for k,(u,wi,wf) in enumerate(ln):
            uni[u]+=1
            if k==0: fs[u[0]]+=1
            else: fi[u[0]]+=1
            if k==len(ln)-1: le[u[-1]]+=1
            else: li[u[-1]]+=1
            if k>0:
                p=ln[k-1][0]; within.append((p[-1],u[0])); lastlast.append((p[-1],u[-1]))
                (boundary if wi else internal).append((p[-1],u[0]))
                npairs+=1; rep+= (p==u)
            elif prev is not None: cross.append((prev[-1],u[0]))
        prev=ln[-1][0]
    n=sum(uni.values()); exp=sum((v/n)**2 for v in uni.values())
    toks=[u for ln in lines for (u,_,_) in ln]
    def tt(N):
        res=[]
        for s in range(0,min(len(toks)-N,10*N),N):
            c=collections.Counter(toks[s:s+N]); res.append((len(c)/N,sum(1 for v in c.values() if v==1)/len(c), sum(v for _,v in c.most_common(10))/N))
        return tuple(round(sum(x)/len(res),3) for x in zip(*res))
    L=[len(u) for u in toks]
    print(f"{name:28s} units/word={n/len(wordunits):.2f} len={sum(L)/n:.2f} internal_share={len(internal)/len(within):.2f} "
          f"MI_within={MI(within):.3f} MI_int={MI(internal):.3f} MI_bnd={MI(boundary):.3f} MI_cross={MI(cross):.3f} MI_last>last={MI(lastlast):.3f} "
          f"JSDstart={JSD(fs,fi):.3f} JSDend={JSD(le,li):.3f} repeat={rep/npairs/exp:.2f} "
          f"types/tok,hapax,top10 @11044={tt(11044)} @22778={tt(22778)} Hlast={H(collections.Counter(u[-1] for u in toks)):.2f} Hfirst={H(collections.Counter(u[0] for u in toks)):.2f}")
random.seed(1)
for lang,path in SRC.items():
    d=json.load(gzip.open(path))
    ids=sorted(d); random.shuffle(ids)
    words=[]
    for t in ids:
        words.extend(d[t][:20000])
        if len(words)>1200000: break
    print('==',lang,len(words),'words')
    stats(lang+' words',[[w] for w in words])
    stats(lang+' letters',[list(w) for w in words])
    stats(lang+' syllables',[syllabify(w) for w in words])
    if lang=='french':
        CL={'l','d','n','s','m','t','j','c','qu'}
        merged=[];pend=''
        for w in words:
            if w in CL: pend+=w
            else: merged.append(pend+w); pend=''
        print('   single-consonant clitic tokens share:',round(1-len(merged)/len(words),4))
        stats('french words, elision joined',[[w] for w in merged])
        stats('french syllables, elis.joined',[syllabify(w) for w in merged])
