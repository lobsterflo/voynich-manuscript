#!/usr/bin/env python3
"""Flo's Lobster — frozen local context ablations; aggregate-only output."""
import collections as C
import copy
import json
from pathlib import Path
import random
import sys
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import word_order_test as W
MASKS = {'FLN':(0,1,2), 'LN':(1,2), 'FN':(0,2), 'FL':(0,1), 'F':(0,), 'L':(1,), 'N':(2,)}

class Ablated(W.Models):
    def word_loss(self, pos, prev, w):
        prev = None if prev is None else tuple(prev[i] for i in self.mask)
        return super().word_loss(pos, prev, w)

def project(base, mask):
    m = copy.copy(base)
    m.__class__ = Ablated
    m.mask = mask
    m.c = C.defaultdict(C.Counter)
    for (pos,prev,h), counts in base.c.items():
        m.c[pos,tuple(prev[i] for i in mask),h].update(counts)
    m.ct = {k:sum(v.values()) for k,v in m.c.items()}
    m.loss_cache = {}
    return m

def score_models(train, test):
    base = W.Models(train)
    out = {'FLN':base.score(test)}
    for name, mask in MASKS.items():
        if name != 'FLN':
            model = project(base,mask)
            out[name] = model.score(test)
    # Position-only: no empty tuple or predecessor-presence extra layer.
    out['position'] = {g:dict(v,loss=v['loss'][:3]+[v['loss'][2]]) for g,v in out['FLN'].items()}
    return out

def losses(groups, i=3):
    return sum(v['loss'][i] for v in groups.values())/sum(v['tokens'] for v in groups.values())

def contrasts(groups, full, sampled=None):
    ids = list(groups) if sampled is None else sampled
    n = sum(groups[g]['tokens'] for g in ids)
    return (sum(groups[g]['loss'][2]-groups[g]['loss'][3] for g in ids)/n,
            sum(groups[g]['loss'][3]-full[g]['loss'][3] for g in ids)/n)

def summarise(models):
    full = models['FLN']
    rng = random.Random(W.SEED)
    ids = list(full)
    draws = [rng.choices(ids,k=len(ids)) for _ in range(2000)]
    result = {}
    for name,groups in models.items():
        boots = [contrasts(groups,full,d) for d in draws]
        a,b = contrasts(groups,full)
        n=sum(v['tokens'] for v in groups.values())
        sy=sum(v['symbols'] for v in groups.values())
        result[name] = dict(tokens=n,symbols=sy,loss_bits_per_token=losses(groups),
                            loss_bits_per_symbol=sum(v['loss'][3] for v in groups.values())/sy,
                            position_gain=a,full_advantage=b,
                            position_gain_bootstrap=W.interval([x[0] for x in boots]),
                            full_advantage_bootstrap=W.interval([x[1] for x in boots]))
    return result

def invariants(a,b):
    inv=lambda rows:C.Counter((j,p,w) for j,r in enumerate(rows) for p,w in zip(W.positions(r),r['words']) if w is not None)
    assert inv(a)==inv(b)
    for x,y in zip(a,b):
        assert len(x['words'])==len(y['words'])
        assert x['words'][0]==y['words'][0] and x['words'][-1]==y['words'][-1]
        assert [w is None for w in x['words']]==[w is None for w in y['words']]
        assert C.Counter(x['words'])==C.Counter(y['words'])

def run_family(rows,family):
    rows=[r for r in rows if r['family']==family]
    actual={name:{} for name in [*MASKS,'position']}
    controls=[{name:{} for name in actual} for _ in range(19)] if family=='P' else []
    folds=[]; changes=[]
    for fold in range(5):
        train=[r for r in rows if r['fold']!=fold]
        test=[r for r in rows if r['fold']==fold]
        assert not {r['group'] for r in train}&{r['group'] for r in test}
        models=score_models(train,test)
        folds.append(dict(fold=fold,models={name:dict(loss_bits_per_token=losses(g),position_gain=contrasts(g,models['FLN'])[0],full_advantage=contrasts(g,models['FLN'])[1],tokens=sum(v['tokens'] for v in g.values())) for name,g in models.items()}))
        for name,g in models.items():actual[name].update(g)
        for rep,d in enumerate(controls):
            tr,tr_change=W.shuffled(train,'line',W.SEED+500000+fold*10000+rep)
            te,te_change=W.shuffled(test,'line',W.SEED+fold*10000+rep)
            invariants(train,tr);invariants(test,te)
            null=score_models(tr,te)
            for name,g in null.items():
                assert abs(losses(g,2)-losses(models[name],2))<1e-9
                d[name].update(g)
            changes.append(dict(fold=fold,replicate=rep,training=tr_change,test=te_change))
        print(f'{family} fold {fold} complete',flush=True)
    summary=summarise(actual)
    # All refit replicate per-folio scores retained; fold contrasts reconstructable.
    ctrl=[]
    for rep,d in enumerate(controls):
        s={name:dict(loss_bits_per_token=losses(g),position_gain=contrasts(g,d['FLN'])[0],full_advantage=contrasts(g,d['FLN'])[1]) for name,g in d.items()}
        ctrl.append(dict(replicate=rep,summary=s,groups=d))
    control_summary={}
    for name in actual:
        if controls:
            vals=[r['summary'][name] for r in ctrl]
            control_summary[name]={key:W.interval([v[key] for v in vals]) for key in vals[0]}
            control_summary[name]['actual_minus_control_position_gain']=summary[name]['position_gain']-control_summary[name]['position_gain']['mean']
            control_summary[name]['actual_minus_control_full_advantage']=summary[name]['full_advantage']-control_summary[name]['full_advantage']['mean']
    return dict(summary=summary,folds=folds,groups=actual,line_refit_controls=ctrl,control_summary=control_summary,changes=changes)

def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=HERE/'results.json');args=p.parse_args()
    before=W.integrity()
    old=json.loads((W.OUT/'results.json').read_text())
    out=dict(authorship="Flo's Lobster",date='2026-12-06',protocol_sha256=W.sha(HERE/'PROTOCOL.md'),seed=W.SEED,masks=MASKS,source_integrity_before=before,representations={})
    for mode in ['eva','coalesced']:
        rows,audit=W.load(mode)
        assert audit==old['representations'][mode]['audit']
        v=dict(audit=audit)
        for family,key in [('P','prose'),('L','labels')]:
            v[key]=run_family(rows,family)
            original=old['representations'][mode][key]
            for g,z in v[key]['groups']['FLN'].items():
                for a,b in zip(z['loss'],original['groups'][g]['loss']):
                    assert abs(a-b)/z['tokens']<1e-9
                assert z['tokens']==original['groups'][g]['tokens']
        out['representations'][mode]=v
        print(mode,'complete (no bodies)',flush=True)
    out['source_integrity_after']=W.integrity()
    assert before==out['source_integrity_after']
    args.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print('Saved',args.output,flush=True)

if __name__=='__main__':main()
