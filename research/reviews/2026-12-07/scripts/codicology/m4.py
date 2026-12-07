import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, collections, random, math, statistics as st
random.seed(5)
R=[json.loads(l) for l in open(_REPO + '/research/results/H_records.jsonl')]
C=collections.Counter
P=[r for r in R if r['kind'].startswith('P')]
def toks(r): return [t for s in r['segments'] for t in s]
# 1. size-bias check on unprefixed line-initial tokens
for lang in 'AB':
    S=[r for r in P if r['meta'].get('L')==lang]
    ic=C(); li=[]; inter=[]; la=[]
    for r in S:
        T=toks(r)
        if len(T)<6: continue
        for i,t in enumerate(T):
            if not t: continue
            if i==0: li.append(t)
            elif i==len(T)-1: la.append(t)
            else: inter.append(t); ic[t]+=1
    a=[len(t) for t in li if ic[t]>=2]; b=[len(t) for t in inter if ic[t]>=3]; c=[len(t) for t in la if ic[t]>=2]
    print(lang,'attested-type tokens only: line-initial mean len %.2f (n=%d, %.0f%% of line-initial) | interior %.2f (n=%d, %.0f%%) | line-final %.2f (n=%d, %.0f%%)'%(st.mean(a),len(a),100*len(a)/len(li),st.mean(b),len(b),100*len(b)/len(inter),st.mean(c),len(c),100*len(c)/len(la)))
    mu=st.mean(map(len,inter)); var=st.pvariance(list(map(len,inter)))
    print('   interior mean %.2f var %.2f -> size-biased mean under greedy wrap of a fixed stream %.2f ; observed all line-initial %.2f, all line-final %.2f'%(mu,var,mu+var/mu,st.mean(map(len,li)),st.mean(map(len,la))))
# 2. burstiness of token types over pages
for lang in 'AB':
    S=[r for r in P if r['meta'].get('L')==lang]
    seq=[(r['page'],r['meta'].get('I'),r['meta'].get('Q'),t) for r in S for t in toks(r) if t]
    tc=C(t for *_,t in seq)
    def stat(seq,lo,hi):
        d=collections.defaultdict(C)
        for pg,_,_,t in seq:
            if lo<=tc[t]<=hi: d[t][pg]+=1
        same=sum(n*(n-1)//2 for t in d for n in d[t].values()); tot=sum(tc[t]*(tc[t]-1)//2 for t in d)
        return same,tot
    for lo,hi in [(2,5),(6,20),(21,100),(101,10**6)]:
        obs,tot=stat(seq,lo,hi)
        for nm,key in [('within section',1),('within quire',2)]:
            groups=collections.defaultdict(list)
            for i,x in enumerate(seq): groups[x[key]].append(i)
            nul=[]
            for _ in range(20):
                new=list(seq)
                for g,idx in groups.items():
                    ts=[seq[i][3] for i in idx]; random.shuffle(ts)
                    for i,t in zip(idx,ts): new[i]=(seq[i][0],seq[i][1],seq[i][2],t)
                nul.append(stat(new,lo,hi)[0])
            print(lang,'types with freq %d-%s: same-page pairs %d of %d ; ratio to shuffle %s = %.2f'%(lo,hi if hi<10**6 else 'inf',obs,tot,nm,obs/max(1e-9,st.mean(nul))))
# 3. labels
L=[r for r in R if r['kind'].startswith('L')]
ptc=C(t for r in P for t in toks(r) if t)
lt=[t for r in L for t in toks(r) if t]
ltc=C(lt)
n=len(lt)
print('labels: tokens',n,'types',len(ltc),'| share of label tokens whose type occurs in prose: %.3f'%(sum(ptc[t]>0 for t in lt)/n),'| share with prose count>=10: %.3f'%(sum(ptc[t]>=10 for t in lt)/n),'| label mean len %.2f vs prose %.2f'%(st.mean(map(len,lt)),sum(len(t)*c for t,c in ptc.items())/sum(ptc.values())))
tot=sum(ptc.values())
print('   prose tokens whose type has prose count>=10: %.3f ; prose hapax tokens %.3f ; label tokens with prose count 0: %.3f ; 1-token label records: %d of %d'%(sum(c for c in ptc.values() if c>=10)/tot, sum(1 for c in ptc.values() if c==1)/tot, sum(ptc[t]==0 for t in lt)/n, sum(1 for r in L if len([t for t in toks(r)])==1), len(L)))
print('   label first glyph:',' '.join('%s %.2f'%(k,v/n) for k,v in C(t[0] for t in lt).most_common(8)),'| single-glyph label tokens %.3f'%(sum(len(t)==1 for t in lt)/n))
