#!/usr/bin/env python3
"""Flo's Lobster — direct arithmetic fixtures and reproducibility audit."""
import hashlib
import collections as C
import itertools
import json
import math
import random
from pathlib import Path
import subprocess
import sys
sys.dont_write_bytecode=True
from run import W,HERE,EdgeModel,summary,invariants,BUCKETS,NAMES

def fixture(words):
    return dict(page='fixture',group='0',fold=0,kind='P0',marker='@',family='P',words=[tuple(w) if w else None for w in words])

def toy_checks():
    # Exhaustive fair-bit population, no fitted model or manuscript data.
    def entropy(observations):
        totals=C.Counter(k for k,y in observations)
        joint=C.Counter(observations)
        n=len(observations)
        return -sum(c/n*math.log2(c/totals[k]) for (k,y),c in joint.items())
    encoders=[(lambda a,b:(a,b,b),[1.,0.,0.]),
              (lambda a,b:(b,a,b),[0.,1.,0.]),
              (lambda a,b:(a^b,b,b),[0.,1.,0.])]
    for encode,expected in encoders:
        population=[(encode(a,b),encode(b,c)) for a,b,c in itertools.product([0,1],repeat=3)]
        gains=[]
        for j in range(3):
            base=[(w[max(0,j-2):j],w[j]) for prev,w in population]
            ctx=[((w[max(0,j-2):j],W.shape(prev)),w[j]) for prev,w in population]
            gains.append(entropy(base)-entropy(ctx))
        assert all(abs(a-b)<1e-12 for a,b in zip(gains,expected))
    return 'three algebraic toy gain vectors verified by exhaustive fair-bit enumeration'

def fixtures():
    toy=toy_checks()
    rows=[fixture(['abc','bca','cab','a','bc',None,'abc','cab','abc','bca']),fixture(['bca','abc','cab','abc','bc','a','cab','bca'])]
    m=EdgeModel(rows);old=W.Models(rows)
    observed=m.score_edges(rows)['0'];expected=[0.,0.];primary=[0.,0.,0.];eligible=0
    buckets={k:[0,0.,0.] for k in BUCKETS}
    # Direct probabilities, independent of the decomposition/cache/partition method.
    for r in rows:
        prev=None
        for pos,w in zip(W.positions(r),r['words']):
            if w is None:prev=None;continue
            event_losses=[]
            s=(W.START,W.START)+m.mapped(w)+(W.END,)
            for i in range(len(w)+1):
                h=s[i:i+2];y=s[i+2]
                ps=old.probabilities(pos,prev,h,y)
                losses=[-math.log2(ps[2]),-math.log2(ps[3])];event_losses.append(losses)
                for j,v in enumerate(losses):expected[j]+=v
                for idx in [2,3]:assert abs(sum(old.probabilities(pos,prev,h,v)[idx] for v in m.vocab)-1)<1e-12
            # Distinct independent slices for first/interior/final/end.
            partitions={'first':event_losses[:1], 'interior':event_losses[1:len(w)-1] if len(w)>2 else [],
                'final':event_losses[len(w)-1:len(w)] if len(w)>1 else [],'END':event_losses[-1:]}
            for k,events in partitions.items():
                buckets[k][0]+=len(events)
                for j in [0,1]:buckets[k][j+1]+=sum(v[j] for v in events)
            if len(w)>=3:
                eligible+=1
                ds=[v[0]-v[1] for v in event_losses[:-1]]
                for j,x in enumerate([ds[0],sum(ds[1:-1])/len(ds[1:-1]),ds[-1]]):primary[j]+=x
            assert all(abs(a-b)<1e-12 for pair1,pair2 in zip(event_losses,m.decomposition(pos,prev,w)) for a,b in zip(pair1,pair2))
            prev=W.shape(m.mapped(w))
    assert observed['eligible']==eligible
    assert all(abs(a-b)<1e-10 for a,b in zip(observed['loss'],expected))
    assert all(abs(a-b)<1e-10 for a,b in zip(observed['primary'],primary))
    assert all(abs(a-b)<1e-10 for k in BUCKETS for a,b in zip(observed['buckets'][k],buckets[k]))
    assert m.score_edges([fixture(['a'])])['0']['buckets']['final'][0]==0
    assert m.score_edges([fixture(['a','bc'])])['0']['eligible']==0
    reset=m.score_edges([fixture(['abc',None,'cab'])])['0']
    assert reset['primary']==[0.,0.,0.] and reset['loss'][0]==reset['loss'][1]
    assert m.score_edges([fixture(['abc']),fixture(['cab'])])['0']['primary']==[0.,0.,0.]
    assert all(math.isfinite(x) for pair in m.decomposition(('new','','first'),('x','z',4),tuple('unseen')) for x in pair)
    assert W.shape(tuple('abcdef'))==('a','f',4)
    assert tuple(W.CLUSTERS.findall('ckhchsh'))==('ckh','ch','sh')
    for control in ['line','page']:
        for rep in range(19):
            fake,_=W.shuffled(rows,control,W.SEED+rep);invariants(rows,fake,control)
    return 'direct event probabilities, partition totals, normalization, finite OOV, singleton/two-component words, coalescence and uncertainty/record resets passed; '+toy

def main():
    initial=W.integrity();checks=fixtures()
    if '--fixtures-only' in sys.argv:
        print(checks);return
    from analyze_structure import load as source_load
    saved=[json.loads(s) for s in (W.ROOT/'research/results/H_records.jsonl').open()]
    parsed,_=source_load();assert parsed==saved and len(saved)==5216
    previous=json.loads((W.OUT/'results.json').read_text());result=json.loads((HERE/'results.json').read_text())
    assert result['source_integrity_before']==result['source_integrity_after']==initial
    assert result['protocol_sha256']==W.sha(HERE/'PROTOCOL.md')==json.loads((HERE/'freeze.json').read_text())['protocol_sha256']
    for mode,v in result['representations'].items():
        _,audit=W.load(mode);assert v['audit']==audit==previous['representations'][mode]['audit']
        for family,key in [('P','prose'),('L','labels')]:
            z=v[key];old=previous['representations'][mode][key]
            # JSON key sorting changes summation order; require numerical tolerance.
            recomputed=summary(z['groups'])
            assert all(abs(recomputed['measures'][k]-z['observed']['measures'][k])<1e-12 for k in NAMES)
            assert sum(g['tokens'] for g in z['groups'].values())==audit['slots'][family+'_certain']
            assert sum(f['summary']['eligible'] for f in z['folds'])==z['observed']['eligible']
            assert set(g for f in z['folds'] for g in f['groups'])==set(z['groups'])
            ids=[g for fold in z['folds'] for g in fold['groups']]
            rng=random.Random(W.SEED)
            boot=[summary(z['groups'],rng.choices(ids,k=len(ids)))['measures'] for _ in range(2000)]
            for k in NAMES:
                check=W.interval([b[k] for b in boot])
                assert all(abs(check[q]-z['bootstrap'][k][q])<1e-12 for q in check)
            for g,t in z['groups'].items():
                assert all(abs(t['loss'][j]-old['groups'][g]['loss'][j+2])/t['tokens']<1e-9 for j in range(2))
                assert sum(t['buckets'][k][0] for k in BUCKETS)==t['symbols']
                for j in range(2):assert abs(sum(t['buckets'][k][j+1] for k in BUCKETS)-t['loss'][j])/t['tokens']<1e-9
            for control,d in z['controls'].items():
                assert len(d['frozen'])==49 and len(d['refit'])==19 and len(d['changes'])==245
                for typ in ['frozen','refit']:
                    for rep in d[typ]:
                        s=summary(rep['groups']);j=rep['replicate']
                        assert all(abs(s['measures'][k]-rep['summary']['measures'][k])<1e-12 for k in NAMES)
                        if typ=='refit':assert abs(s['whole_word_gain']-old['controls'][control]['refit_gain_replicates'][j])<1e-9
                        else:
                            loss=sum(g['loss'][1] for g in rep['groups'].values())/s['tokens']
                            assert abs(loss-old['controls'][control]['frozen_loss_replicates'][j])<1e-9
                for typ in ['frozen','refit']:
                    for k in NAMES:
                        dist=W.interval([rep['summary']['measures'][k] for rep in d[typ]])
                        assert all(abs(dist[q]-d['summary'][typ][k]['distribution'][q])<1e-12 for q in dist)
                        assert abs(z['observed']['measures'][k]-dist['mean']-d['summary'][typ][k]['actual_minus_mean'])<1e-12
            if family=='L':assert not z['controls']
            else:
                gate=all(z['bootstrap'][k]['p025']>0 for k in ['B','B-I','B-F']) and all(
                    d['summary'][typ][k]['actual_minus_mean']>0 for d in z['controls'].values()
                    for typ in ['frozen','refit'] for k in ['B','B-I','B-F'])
                assert gate==z['narrow_signature_consistent']
    assert result['narrow_signature_consistent_both_encodings']==all(v['prose']['narrow_signature_consistent'] for v in result['representations'].values())
    protected=json.loads((HERE/'original_artifacts.json').read_text())
    assert all(W.sha(W.ROOT/p)==h for p,h in protected.items())
    prefix=json.loads((HERE/'log_prefix.json').read_text());log=(W.ROOT/'research/VOYNICH_CODEX_LOG.md').read_bytes()
    assert hashlib.sha256(log[:prefix['bytes']]).hexdigest()==prefix['sha256']
    rerun=HERE/'rerun/results.json'
    if '--rerun' in sys.argv:
        rerun.parent.mkdir(exist_ok=True)
        subprocess.run([sys.executable,'-B',str(HERE/'run.py'),'--output',str(rerun)],check=True)
    assert rerun.exists() and W.sha(rerun)==W.sha(HERE/'results.json')
    assert W.integrity()==initial
    out=dict(authorship="Flo's Lobster",date='2026-12-06',fixtures=checks,
        parse_provenance='all 5216 H records equal original source parse; no bodies printed',
        original_scores='per-folio whole-word position/context scores and folds match checkpoint15; all 49 frozen and 19 refit whole-word controls match for line/page in both encodings',
        control_invariants='checked every train/test perturbation during complete scoring and rerun: position inventories, masks, endpoints, eligible counts and baseline component losses',
        protected_artifacts=len(protected),log_prefix='unchanged',source_integrity=initial,rerun='byte-identical complete independent scoring run',
        git_status=subprocess.check_output(['git','status','--short'],cwd=W.ROOT,text=True).strip(),
        artifact_sha256={str(p.relative_to(HERE)):W.sha(p) for p in sorted(HERE.rglob('*')) if p.is_file() and p.name!='validation.json'})
    (HERE/'validation.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print('Validation passed; protected artifacts and sources unchanged; complete rerun byte-identical.')
if __name__=='__main__':main()
