"""U1. Training-only reversible unit sensitivity. Flo's Lobster."""
from collections import Counter,defaultdict
from pathlib import Path
from random import Random
from math import log2
from itertools import pairwise
import json,sys,re
D=Path(__file__).resolve().parent
R=D.parent
sys.path.insert(0,str(R/'neighbour_control'))
import run_m3 as u
p=u.prev
m=p.m
s=m.pos.s
FIX={'bench':'ch|sh|.', 'extended':'cth|ckh|cph|cfh|iin|ch|sh|in|ee|.'}


def replace(seq,pair):
    out=[]; i=0
    while i<len(seq):
        if seq[i:i+2]==pair:
            out.append(''.join(pair)); i+=2
        else: out.append(seq[i]); i+=1
    return tuple(out)


def learn(train,test,fold,random_targets=None):
    # Index test words only to replay each selected rule; no test counts in selection.
    seq={w:tuple(w) for w in sorted(train.keys()|test.keys())}
    index=defaultdict(set); counts=Counter(); slots=[]
    for w,t in seq.items():
        for a in pairwise(t):
            index[a].add(w)
            if w in train: counts[a]+=train[w]
        if random_targets:
            slots.extend([(w,i) for i in range(len(t)-1)]*train[w])
    rng=Random(142500+fold); saved=steps=0
    for budget in (16,50):
        while (saved<random_targets[budget] if random_targets else steps<budget):
            if random_targets:
                # Reject vanished slots: each current pair occurrence has equal weight.
                while True:
                    w,i=rng.choice(slots)
                    if i+1<len(seq[w]): break
                pair=seq[w][i:i+2]
            else:
                top=max(counts.values()); assert top>0
                pair=min(a for a,n in counts.items() if n==top)
            assert counts[pair]>0
            for w in list(index[pair]):
                old=seq[w]; new=replace(old,pair); seq[w]=new
                saved+=(len(old)-len(new))*train[w]
                for a in pairwise(old):
                    index[a].discard(w); counts[a]-=train[w]
                for a in pairwise(new):
                    index[a].add(w); counts[a]+=train[w]
            steps+=1
        assert saved==sum((len(w)-len(seq[w]))*n for w,n in train.items())
        yield budget,seq.copy(),saved,steps


def shared(x,y):
    if x==y: return (0,0)
    k=span=0
    for a,b in zip(x,y):
        if a!=b: break
        k+=1; span+=len(a)
        if k>=3: break
    return int(k>=3),int(span>=3)


def edges(rows,enc):
    pools=defaultdict(list); out=Counter(); out['n']=0
    for g,w in u.windows(p.interior(rows)):
        pools[g,w[2]].append(w)
    for pool in pools.values():
        words=Counter(w[-1] for w in pool)
        for w in pool:
            d=enc[w[-1]]; out['n']+=1
            if len(d)>=3:
                out['eligible']+=1; out['span']+=sum(map(len,d[:3]))
            for i in (1,2,3):
                x=enc[w[-1-i]]; hits=shared(x,d)
                raw=p.flags(w[-1-i],w[-1])&1
                assert hits[0]<=hits[1]<=raw
                for j,label in enumerate(('units','covered')):
                    out[f'{label}{i}']+=hits[j]
                for word,count in words.items():
                    a,b=shared(x,enc[word]); weight=count/len(pool)
                    out[f'unitsE{i}']+=a*weight; out[f'coveredE{i}']+=b*weight
    return out


def prediction(text,enc,fold):
    batches=[[[],[]],[[],[]]]
    for _,f,r in text:
        for q in s.quartets(r):
            native=m.pos.obs(*(enc[w] for w in q)); raw=m.pos.obs(*q)
            fixed=raw[:4]+(native[4],)+raw[5:]
            for i,event in enumerate((native,fixed)):
                batches[i][int(f==fold)].append(s.features(event,0))
    out=Counter(targets=len(batches[0][1]))
    for label,(train,test) in zip(('native','fixed'),batches):
        lookup=s.fit(train); gain=0
        for x,keys in test:
            b,_,e,_=s.probability(lookup,keys,x,6); gain+=log2(e/b)
        out[label]=gain; out[label+'_wins']=int(gain>0)
    return out


def assess(text,is_h):
    result=defaultdict(Counter)
    assert len({g for g,_,r in text if len(r)>=8})>=5
    for fold in range(5):
        rows=[t for t in text if t[1]==fold]
        train=Counter(w for _,f,r in text if f!=fold for w in r)
        test=Counter(w for _,_,r in rows for w in r)
        assert test and train
        vocab=sorted(train.keys()|test.keys()); raw=sum(len(w)*n for w,n in train.items())
        variants={'raw':({w:tuple(w) for w in vocab},0)}
        if is_h:
            for k,pattern in FIX.items(): variants[k]=({w:tuple(re.findall(pattern,w)) for w in vocab},pattern.count('|'))
        targets={}
        for b,enc,saved,steps in learn(train,test,fold):
            variants['bpe'+str(b)]=(enc,steps); targets[b]=saved
        for b,enc,saved,steps in learn(train,test,fold,targets):
            variants['rand'+str(b)]=(enc,steps)
        for name,(enc,steps) in variants.items():
            assert all(''.join(enc[w])==w for w in vocab)
            z=result[name]; z.update(edges(rows,enc)); z['rules']+=steps
            tr=sum(len(enc[w])*n for w,n in train.items())
            z['training']+=tr; z['training_raw']+=raw
            z['units']=z['units']+sum(len(enc[w])*n for w,n in test.items())
            z['original']+=sum(len(w)*n for w,n in test.items())
            if name.startswith('rand'):
                gap=(raw-tr-targets[int(name[4:])])/raw; assert gap>=0
                z['gap_max']=max(z['gap_max'],gap); z['mismatch']+=int(gap>.02)
            if is_h: z.update(prediction(text,enc,fold))
    return dict(result)


def analyse(rows,certain):
    prior=json.loads((R/'neighbour_control/results.json').read_text())
    one=json.loads((R/'multilingual/results.json').read_text())
    assert m.p.digest(R/'neighbour_control/results.json')=='2eb99a7ba084e23cf7aa42dab6af1297589c8f21930a3bec3bd51a2da1d3cbc8'
    assert m.p.digest(Path(u.__file__))==prior['scorer']
    two=json.loads((R/'matched_lags/results.json').read_text()); assert m.p.digest(Path(p.__file__))==two['scorer']
    p.measure=lambda t:t
    panels=p.analyse(rows,certain)['panels']
    for st,group in panels.items():
        for name,text in group.items():
            v=assess(text,name=='H'); group[name]=v
            z=v['raw']; old=prior['panels'][st][name]; assert z['n']==old['n']
            for i in (1,2,3):
                assert z[f'units{i}']==old['observed']['prefix'][i-1]
                assert abs(z[f'units{i}']-z[f'unitsE{i}']-old['middle']['delta'][i-1])<1e-8
            if name=='H':
                base=one['panels'][st][name]
                assert z['targets']==base['targets'] and abs(z['native']/z['targets']-base['differential']['gains']['E_B'])<1e-8
                assert z['native']==z['fixed']
    return dict(panels=panels,m3=m.p.digest(R/'neighbour_control/results.json'),
                scorer=m.p.digest(Path(__file__)),protocol=m.p.digest(D/'PROTOCOL.md'))


def check():
    u.check()
    assert replace(tuple('aaa'),('a','a'))==('aa','a')
    assert shared(('ch','ok','a'),('ch','ot','a'))==(0,0)
    assert shared(('ch','o','a'),('ch','o','b'))==(0,1)
    assert shared(('xy',),('xy',))==(0,0)
    train=Counter({chr(1000+i)+'z':1 for i in range(65)})
    test=Counter({'new':10000}); paths=list(learn(train,test,0))
    assert paths[0][1][chr(1015)+'z']==(chr(1015)+'z',) and paths[0][1]['new']==tuple('new')
    assert [a[2] for a in learn(train,test,0,{16:16,50:50})]==[16,50]


if __name__=='__main__':
    if not __debug__ or sys.version_info[:3]!=(3,12,3): raise SystemExit('Locked environment required')
    check()
    if not sys.argv[1:]: print('M1–M3 and U1 fixtures passed')
    elif sys.argv[1:]==['--development']:
        try:
            m.p.collect,m.p.analyse=m.collect,analyse
            m.entry.run()
        except Exception: raise SystemExit('Blocked without releasing inputs') from None
    else: raise SystemExit('Unknown arguments')
