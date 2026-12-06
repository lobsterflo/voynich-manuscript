#!/usr/bin/env python3
"""Flo's Lobster: frozen event decomposition, no transcription output."""
import collections as C
import json
import math
from pathlib import Path
import random
import sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import word_order_test as W
NAMES=['B','I','F','B-I','B-F']
BUCKETS=['first','interior','final','END']

class EdgeModel(W.Models):
    def decomposition(self,pos,prev,w):
        key=(pos,prev,w)
        if key not in self.loss_cache:
            vals=[]
            for h,y in self.events(w):
                k=(pos,h,y)
                if k not in self.base_event_cache:
                    p=self.probabilities(pos,None,h,y)[2]
                    self.base_event_cache[k]=p
                p=self.base_event_cache[k]
                ck=(pos,prev,h);n=self.ct.get(ck,0) if prev is not None else 0
                q=(self.c.get(ck,{}).get(y,0)+20*p)/(n+20) if n else p
                vals.append((-math.log2(p),-math.log2(q)))
            self.loss_cache[key]=vals
        return self.loss_cache[key]

    def score_edges(self,rows):
        out={}
        for r in rows:
            z=out.setdefault(r['group'],dict(tokens=0,symbols=0,oov=0,eligible=0,eligible_with_predecessor=0,
                loss=[0.,0.],primary=[0.,0.,0.],buckets={k:[0,0.,0.] for k in BUCKETS}))
            prev=None
            for pos,w in zip(W.positions(r),r['words']):
                if w is None:prev=None;continue
                vals=self.decomposition(pos,prev,w)
                z['tokens']+=1;z['symbols']+=len(vals);z['oov']+=sum(c not in self.vocab for c in w)
                for j,(p,c) in enumerate(vals):
                    bucket='END' if j==len(w) else 'first' if j==0 else 'final' if j==len(w)-1 else 'interior'
                    b=z['buckets'][bucket];b[0]+=1;b[1]+=p;b[2]+=c
                    z['loss'][0]+=p;z['loss'][1]+=c
                if len(w)>=3:
                    ds=[p-c for p,c in vals[:-1]]
                    z['eligible']+=1;z['eligible_with_predecessor']+=prev is not None
                    for j,v in enumerate([ds[0],sum(ds[1:-1])/(len(w)-2),ds[-1]]):z['primary'][j]+=v
                prev=W.shape(self.mapped(w))
        return out

def summary(groups,ids=None):
    zs=list(groups.values()) if ids is None else [groups[g] for g in ids]
    n=sum(z['eligible'] for z in zs);nt=sum(z['tokens'] for z in zs)
    b,i,f=[sum(z['primary'][j] for z in zs)/n if n else 0. for j in range(3)]
    return dict(eligible=n,eligible_with_predecessor=sum(z['eligible_with_predecessor'] for z in zs),tokens=nt,
        measures=dict(zip(NAMES,[b,i,f,b-i,b-f])),
        whole_word_gain=sum(z['loss'][0]-z['loss'][1] for z in zs)/nt,
        buckets={k:dict(events=sum(z['buckets'][k][0] for z in zs),
            position_loss=sum(z['buckets'][k][1] for z in zs),context_loss=sum(z['buckets'][k][2] for z in zs),
            gain_bits_per_event=sum(z['buckets'][k][1]-z['buckets'][k][2] for z in zs)/max(1,sum(z['buckets'][k][0] for z in zs))) for k in BUCKETS})

def invariants(a,b,control):
    def inventory(rows):
        return C.Counter(((j if control=='line' else r['page']),p,w)
            for j,r in enumerate(rows) for p,w in zip(W.positions(r),r['words']) if w is not None)
    assert inventory(a)==inventory(b)
    for x,y in zip(a,b):
        assert len(x['words'])==len(y['words'])
        assert x['words'][0]==y['words'][0] and x['words'][-1]==y['words'][-1]
        assert [w is None for w in x['words']]==[w is None for w in y['words']]
        if control=='line':assert C.Counter(x['words'])==C.Counter(y['words'])

def check_baseline(actual,fake):
    for g,z in actual.items():
        f=fake[g]
        assert (z['tokens'],z['eligible'],z['symbols'])==(f['tokens'],f['eligible'],f['symbols'])
        for k in BUCKETS:
            a,b=z['buckets'][k],f['buckets'][k]
            assert a[0]==b[0] and abs(a[1]-b[1])/max(1,a[0])<1e-9

def run_family(rows,family,original):
    rows=[r for r in rows if r['family']==family]
    actual={};folds=[]
    controls={k:{'frozen':[{} for _ in range(49)],'refit':[{} for _ in range(19)],'changes':[]} for k in ['line','page']} if family=='P' else {}
    for fold in range(5):
        train=[r for r in rows if r['fold']!=fold];test=[r for r in rows if r['fold']==fold]
        assert not {r['group'] for r in train}&{r['group'] for r in test}
        model=EdgeModel(train);a=model.score_edges(test);actual.update(a)
        folds.append(dict(fold=fold,groups=list(a),summary=summary(a)))
        for g,z in a.items():
            old=original['groups'][g]
            assert z['tokens']==old['tokens'] and z['symbols']==old['symbols'] and z['oov']==old['oov_symbols']
            assert all(abs(z['loss'][j]-old['loss'][j+2])/z['tokens']<1e-9 for j in range(2))
        for control,d in controls.items():
            for rep in range(49):
                te,change=W.shuffled(test,control,W.SEED+fold*10000+rep)
                invariants(test,te,control)
                sc=model.score_edges(te);check_baseline(a,sc);d['frozen'][rep].update(sc)
                rec=dict(fold=fold,replicate=rep,test=change)
                if rep<19:
                    tr,trchange=W.shuffled(train,control,W.SEED+500000+fold*10000+rep)
                    invariants(train,tr,control)
                    sc=EdgeModel(tr).score_edges(te);check_baseline(a,sc);d['refit'][rep].update(sc)
                    rec['training']=trchange
                d['changes'].append(rec)
        print(f'{family} fold {fold} complete (aggregate only)',flush=True)
    observed=summary(actual)
    ids=list(actual);rng=random.Random(W.SEED)
    boot=[summary(actual,rng.choices(ids,k=len(ids)))['measures'] for _ in range(2000)]
    intervals={k:W.interval([v[k] for v in boot]) for k in NAMES}
    for control,d in controls.items():
        d['summary']={}
        for typ in ['frozen','refit']:
            reps=[dict(replicate=j,summary=summary(g),groups=g) for j,g in enumerate(d[typ])]
            d[typ]=reps
            for j,r in enumerate(reps):
                old=original['controls'][control]
                expected=old['refit_gain_replicates'][j] if typ=='refit' else old['frozen_loss_replicates'][j]
                if typ=='refit':assert abs(r['summary']['whole_word_gain']-expected)<1e-9
                else:
                    loss=sum(z['loss'][1] for z in r['groups'].values())/r['summary']['tokens']
                    assert abs(loss-expected)<1e-9
            d['summary'][typ]={k:dict(distribution=W.interval([r['summary']['measures'][k] for r in reps]),
                actual_minus_mean=observed['measures'][k]-sum(r['summary']['measures'][k] for r in reps)/len(reps)) for k in NAMES}
    consistent=all(intervals[k]['p025']>0 for k in ['B','B-I','B-F']) and all(
        d['summary'][typ][k]['actual_minus_mean']>0 for d in controls.values() for typ in ['frozen','refit'] for k in ['B','B-I','B-F']) if family=='P' else None
    return dict(observed=observed,bootstrap=intervals,folds=folds,groups=actual,controls=controls,narrow_signature_consistent=consistent)

def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=HERE/'results.json');args=p.parse_args()
    before=W.integrity();freeze=json.loads((HERE/'freeze.json').read_text())
    assert freeze['protocol_sha256']==W.sha(HERE/'PROTOCOL.md')
    previous=json.loads((W.OUT/'results.json').read_text())
    out=dict(authorship="Flo's Lobster",date='2026-12-06',protocol_sha256=freeze['protocol_sha256'],source_integrity_before=before,representations={})
    for mode in ['eva','coalesced']:
        rows,audit=W.load(mode);assert audit==previous['representations'][mode]['audit']
        v=dict(audit=audit)
        for family,key in [('P','prose'),('L','labels')]:v[key]=run_family(rows,family,previous['representations'][mode][key])
        out['representations'][mode]=v
        print(mode,'complete',flush=True)
    out['narrow_signature_consistent_both_encodings']=all(v['prose']['narrow_signature_consistent'] for v in out['representations'].values())
    out['source_integrity_after']=W.integrity();assert before==out['source_integrity_after']
    args.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print('Saved aggregate results',args.output,flush=True)
if __name__=='__main__':main()
