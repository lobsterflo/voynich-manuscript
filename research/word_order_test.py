#!/usr/bin/env python3
"""Flo's Lobster — frozen compositional held-out word-order test; local stdlib only."""
import collections as C
import csv
import hashlib
import json
import math
from pathlib import Path
import random
import re
from analyze_structure import clean, CLUSTERS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'research/word_order'
SEED = 61408
END, UNK, START = '<END>', '<UNK>', '<START>'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def integrity():
    manifest = json.loads((ROOT/'research/results/source_manifest.json').read_text())
    result = {p: dict(expected=v['sha256'], actual=sha(ROOT/p),
                      bytes=(ROOT/p).stat().st_size, expected_bytes=v['bytes']) for p,v in manifest.items()}
    assert all(v['expected']==v['actual'] and v['bytes']==v['expected_bytes'] for v in result.values())
    return result

def category(i,n):
    if i == 0: return 'first'
    if i == n-1: return 'last'
    return 'interior'+str(min(2, 3*i//n))

def shape(w):
    return (w[0],w[-1],min(4,len(w))) if w else None

def load(mode):
    meta = {r['page']:r for r in csv.DictReader((ROOT/'research/metadata_audit/faces.csv').open())}
    # Union verified physical-folio overlap, rather than assuming a suffix is a unit.
    parent = {}
    def find(x):
        parent.setdefault(x,x)
        if parent[x]!=x: parent[x]=find(parent[x])
        return parent[x]
    for r in meta.values():
        fs = re.findall(r'f(\d+)',r['physical_folios'])
        assert fs
        for f in fs: parent[find(f)] = find(fs[0])
    groups=C.defaultdict(list)
    for f in list(parent): groups[find(f)].append(f)
    names={f:','.join(sorted(fs,key=int)) for fs in groups.values() for f in fs}
    rows=[]; excluded=C.Counter(); slots=C.Counter(); folds={}
    for raw in (ROOT/'research/results/H_records.jsonl').open():
        r=json.loads(raw); family=r['kind'][0]
        if family not in 'PL': excluded[family]+=1;continue
        fs=re.findall(r'f(\d+)',meta[r['page']]['physical_folios'])
        group=names[fs[0]]
        assert all(names[f]==group for f in fs)
        fold=int(hashlib.sha256(group.encode()).hexdigest(),16)%5
        folds[r['page']]=dict(group=group,fold=fold,quire=meta[r['page']]['quire'])
        segments=clean(r['body'],'split')
        assert segments==r['segments'], 'saved parse differs from local parser'
        for seg in segments:
            if not seg:continue
            words=[None if w is None else tuple(w) if mode=='eva' else tuple(CLUSTERS.findall(w)) for w in seg]
            rows.append(dict(page=r['page'], group=group, fold=fold, kind=r['kind'],marker=r['marker'],family=family,words=words))
            slots[family+'_certain']+=sum(w is not None for w in words)
            slots[family+'_uncertain']+=sum(w is None for w in words)
    return rows,dict(excluded_records=excluded,slots=slots,folds=folds)

def positions(r):
    return [(r['kind'],r['marker'],category(i,len(r['words']))) for i in range(len(r['words']))]

def shuffled(rows,control,seed):
    rng=random.Random(seed)
    out=[dict(r,words=list(r['words'])) for r in rows]
    strata=C.defaultdict(list)
    for j,r in enumerate(out):
        for i,w in enumerate(r['words']):
            if w is None or i in (0,len(r['words'])-1): continue
            pos=(r['kind'],r['marker'],category(i,len(r['words'])))
            key=(j,pos) if control=='line' else (r['page'],pos)
            strata[key].append((j,i))
    movable=changed=0
    for ids in strata.values():
        vals=[out[j]['words'][i] for j,i in ids]
        original=vals.copy();rng.shuffle(vals)
        if len(set(vals))>1:movable+=len(vals)
        changed+=sum(a!=b for a,b in zip(original,vals))
        for (j,i),w in zip(ids,vals):out[j]['words'][i]=w
    return out,dict(movable_slots=movable,changed_slots=changed)

class Models:
    def __init__(self,rows):
        self.vocab={c for r in rows for w in r['words'] if w for c in w}|{END,UNK}
        self.V=len(self.vocab)
        self.u=C.Counter();self.t=C.defaultdict(C.Counter);self.p=C.defaultdict(C.Counter);self.c=C.defaultdict(C.Counter)
        self.events_cache={}
        observations=C.Counter()
        for r in rows:
            prev=None
            for pos,w in zip(positions(r),r['words']):
                if w is None:prev=None;continue
                observations[pos,prev,w]+=1
                prev=shape(w)
        for (pos,prev,w),n in observations.items():
            for h,y in self.events(w):
                self.u[y]+=n;self.t[h][y]+=n;self.p[pos,h][y]+=n
                if prev is not None:self.c[pos,prev,h][y]+=n
        self.ut=sum(self.u.values())
        self.tt={k:sum(v.values()) for k,v in self.t.items()}
        self.pt={k:sum(v.values()) for k,v in self.p.items()}
        self.ct={k:sum(v.values()) for k,v in self.c.items()}
        self.loss_cache={}
        self.base_event_cache={}
    def mapped(self,w):return tuple(c if c in self.vocab else UNK for c in w)
    def events(self,w):
        if w not in self.events_cache:
            s=(START,START)+self.mapped(w)+(END,)
            self.events_cache[w]=[(s[i-2:i],s[i]) for i in range(2,len(s))]
        return self.events_cache[w]
    def probabilities(self,pos,prev,h,y):
        u=(self.u[y]+.1)/(self.ut+.1*self.V)
        t=(self.t.get(h,{}).get(y,0)+.1)/(self.tt.get(h,0)+.1*self.V)
        pk=(pos,h);pn=self.pt.get(pk,0)
        p=(self.p.get(pk,{}).get(y,0)+20*t)/(pn+20)
        ck=(pos,prev,h);cn=self.ct.get(ck,0) if prev is not None else 0
        c=(self.c.get(ck,{}).get(y,0)+20*p)/(cn+20) if cn else p
        return u,t,p,c
    def word_loss(self,pos,prev,w):
        key=(pos,prev,w)
        if key not in self.loss_cache:
            losses=[0.]*4
            for h,y in self.events(w):
                keybase=(pos,h,y)
                if keybase not in self.base_event_cache:
                    probabilities=self.probabilities(pos,None,h,y)
                    self.base_event_cache[keybase]=(probabilities[2],tuple(-math.log2(p) for p in probabilities[:3]))
                p,base_losses=self.base_event_cache[keybase]
                for j,loss in enumerate(base_losses):losses[j]+=loss
                ck=(pos,prev,h);cn=self.ct.get(ck,0) if prev is not None else 0
                c=(self.c.get(ck,{}).get(y,0)+20*p)/(cn+20) if cn else p
                losses[3]-=math.log2(c)
            self.loss_cache[key]=losses
        return self.loss_cache[key]
    def score(self,rows):
        bygroup={}
        for r in rows:
            z=bygroup.setdefault(r['group'],dict(tokens=0,symbols=0,oov_symbols=0,loss=[0.]*4))
            prev=None
            for pos,w in zip(positions(r),r['words']):
                if w is None:prev=None;continue
                prevmapped=None if prev is None else prev
                loss=self.word_loss(pos,prevmapped,w)
                z['loss']=[a+b for a,b in zip(z['loss'],loss)]
                z['tokens']+=1;z['symbols']+=len(w)+1
                z['oov_symbols']+=sum(c not in self.vocab for c in w)
                prev=shape(self.mapped(w))
        return bygroup

def combine(groups):
    n=sum(v['tokens'] for v in groups.values());s=sum(v['symbols'] for v in groups.values())
    losses=[sum(v['loss'][i] for v in groups.values()) for i in range(4)]
    return dict(tokens=n,symbols=s,oov_symbols=sum(v['oov_symbols'] for v in groups.values()),
                bits_per_token=dict(zip(['unigram','token_trigram','position','context'],[v/n for v in losses])),
                bits_per_symbol=dict(zip(['unigram','token_trigram','position','context'],[v/s for v in losses])),
                gain_bits_per_token=(losses[2]-losses[3])/n)

def interval(xs):
    s=sorted(xs)
    return dict(mean=sum(s)/len(s),minimum=s[0],maximum=s[-1],p025=s[int(.025*len(s))],p975=s[min(len(s)-1,int(.975*len(s)))])

def run_family(rows,family):
    rows=[r for r in rows if r['family']==family]
    allgroups={};foldresults=[]; controls={k:dict(frozen=[{} for _ in range(49)],refit=[{} for _ in range(19)],changes=[]) for k in ['line','page']}
    for fold in range(5):
        train=[r for r in rows if r['fold']!=fold];test=[r for r in rows if r['fold']==fold]
        assert train and test
        assert not {r['group'] for r in train}&{r['group'] for r in test}
        model=Models(train);actual=model.score(test);allgroups.update(actual)
        foldresults.append(dict(fold=fold,train_tokens=sum(w is not None for r in train for w in r['words']),**combine(actual)))
        for control,d in controls.items():
            for rep in range(49):
                fake,change=shuffled(test,control,SEED+fold*10000+rep)
                sc=model.score(fake);d['frozen'][rep].update(sc)
                # Exact within-stratum unigram and positional invariance, to numerical tolerance.
                a,b=combine(actual),combine(sc)
                for name in ['unigram','token_trigram','position']:
                    assert abs(a['bits_per_token'][name]-b['bits_per_token'][name])<1e-9
                if rep==0:d['changes'].append(dict(fold=fold,**change))
                if family=='P' and rep<19:
                    shuffled_train,_=shuffled(train,control,SEED+500000+fold*10000+rep)
                    nullmodel=Models(shuffled_train)
                    d['refit'][rep].update(nullmodel.score(fake))
            # Cached word/context pairs can grow across permutations; released per fold.
    obs=combine(allgroups)
    for control,d in controls.items():
        frozen=[combine(g) for g in d.pop('frozen')]
        losses=[v['bits_per_token']['context'] for v in frozen]
        d['frozen_context_loss']=interval(losses)
        d['frozen_gain']=interval([v['gain_bits_per_token'] for v in frozen])
        d['frozen_loss_replicates']=losses
        d['frozen_p_lower']=(1+sum(x<=obs['bits_per_token']['context'] for x in losses))/50
        if family=='P':
            gains=[combine(g)['gain_bits_per_token'] for g in d.pop('refit')]
            d['refit_gain']=interval(gains);d['refit_gain_replicates']=gains
            d['refit_p_upper']=(1+sum(x>=obs['gain_bits_per_token'] for x in gains))/20
        else:d.pop('refit')
    rng=random.Random(SEED);gg=list(allgroups.values());boot=[]
    for _ in range(2000):
        chosen=rng.choices(gg,k=len(gg))
        boot.append(sum(v['loss'][2]-v['loss'][3] for v in chosen)/sum(v['tokens'] for v in chosen))
    return dict(observed=obs,folds=foldresults,groups=allgroups,bootstrap=interval(boot),controls=controls)

def main():
    OUT.mkdir(exist_ok=True)
    before=integrity()
    log=(ROOT/'research/VOYNICH_CODEX_LOG.md').read_text()
    protocol=log.split('## 2026-12-06 checkpoint 14 — frozen bounded word-order protocol (before outcomes)\n',1)[1].split("Flo's Lobster",1)[0]+"Flo's Lobster\n"
    # Freeze copy before scoring; later checkpoints do not change this bounded section.
    (OUT/'PROTOCOL.md').write_text('# Frozen 2026-12-06 protocol\n'+protocol)
    out=dict(authorship="Flo's Lobster",seed=SEED,protocol_sha256=sha(OUT/'PROTOCOL.md'),source_integrity_before=before,representations={})
    for mode in ['eva','coalesced']:
        rows,audit=load(mode)
        print('Scoring',mode,'(aggregate output only)',flush=True)
        out['representations'][mode]=dict(audit=audit,prose=run_family(rows,'P'),labels=run_family(rows,'L'))
    out['source_integrity_after']=integrity()
    out['primary_success']=all(v['prose']['observed']['gain_bits_per_token']>0 and v['prose']['bootstrap']['p025']>0 and all(v['prose']['observed']['gain_bits_per_token']>c['refit_gain']['mean'] and v['prose']['observed']['gain_bits_per_token']>c['frozen_gain']['mean'] for c in v['prose']['controls'].values()) for v in out['representations'].values())
    (OUT/'results.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    for mode,v in out['representations'].items():print(mode,json.dumps(v['prose']['observed']),flush=True)
    print('Primary criterion:',out['primary_success'],flush=True)

if __name__=='__main__':main()
