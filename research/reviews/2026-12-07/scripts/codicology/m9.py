import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import re, collections, random, math, statistics as st
random.seed(4)
C=collections.Counter
rows=collections.defaultdict(dict)
for ln in open(_REPO + '/resources/LSI_ivtff_0d.txt',encoding='latin-1'):
    m=re.match(r'<(f\w+\.\w+),([@+*=&~/-])(\w+);(\w)>\s+(.*)$',ln.rstrip('\n'))
    if m: rows[(m.group(1),m.group(3))][m.group(4)]=m.group(5)
def mi(pairs):
    n=len(pairs); a=C(x for x,_ in pairs); b=C(y for _,y in pairs); ab=C(pairs)
    return sum(c/n*math.log2(c*n/(a[x]*b[y])) for (x,y),c in ab.items())
def rn(pairs,k=100):
    obs=mi(pairs); xs=[x for x,_ in pairs]; ys=[y for _,y in pairs]; nul=[]
    for _ in range(k): random.shuffle(ys); nul.append(mi(list(zip(xs,ys))))
    return obs-st.mean(nul)
tot=C(); agree=[];dis=[]; extra=C()
for (loc,kind),d in rows.items():
    if 'H' not in d or not kind.startswith('P'): continue
    h=d['H']
    if '<' in h: continue
    others=[d[k] for k in 'FCUV' if k in d and '<' not in d[k] and len(d[k])==len(h)]
    if not others: continue
    for j,ch in enumerate(h):
        if ch=='.' and 0<j<len(h)-1:
            # neighbours in H
            a=j-1
            while a>=0 and h[a]=='!': a-=1
            b=j+1
            while b<len(h) and h[b]=='!': b+=1
            if a<0 or b>=len(h) or not h[a].isalpha() or not h[b].isalpha() or not h[a].islower() or not h[b].islower(): continue
            votes=[o[j] for o in others]
            sp=sum(v=='.' for v in votes); un=sum(v==',' for v in votes); no=len(votes)-sp-un
            tot['H spaces with >=1 other reader']+=1
            if no==0 and un==0: tot['all others agree']+=1; agree.append((h[a],h[b]))
            else:
                tot['some other reader has no space or uncertain space']+=1; dis.append((h[a],h[b]))
                if no>0: tot['  of which someone reads no space at all']+=1
    for o in others:
        for j,ch in enumerate(o):
            if ch in '.,' and h[j] not in '., ' and 0<j<len(h)-1: extra['other reader has a space where H has none']+=1
print(dict(tot)); print(dict(extra))
print('coupling last->first across H spaces all readers agree on: %.3f bits (n=%d)'%(rn(agree),len(agree)))
print('coupling across H spaces that some reader does not have / marks uncertain: %.3f bits (n=%d)'%(rn(dis),len(dis)))
sub=[rn(random.sample(agree,len(dis)),30) for _ in range(15)]
print('agreed spaces subsampled to disputed n: mean %.3f range %.3f..%.3f'%(st.mean(sub),min(sub),max(sub)))
print('last glyph before disputed spaces:',C(x for x,_ in dis).most_common(8)); print('before agreed:',C(x for x,_ in agree).most_common(8))
print('first glyph after disputed:',C(y for _,y in dis).most_common(8)); print('after agreed:',C(y for _,y in agree).most_common(8))
