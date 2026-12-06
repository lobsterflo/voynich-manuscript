#!/usr/bin/env python3
"""Flo's Lobster — validate frozen word-order experiment without printing records."""
import collections as C
import json
import math
from pathlib import Path
import subprocess
import sys
from word_order_test import (Models, category, combine, integrity, load, positions,
                            sha, shuffled, ROOT, OUT)

def fixture(words,fold=0,page='fixture'):
    return dict(page=page,group=str(fold),fold=fold,kind='P0',marker='@',family='P',words=[tuple(w) if w else None for w in words])

def inventories(rows):
    groups=C.defaultdict(C.Counter)
    for r in rows:
        for p,w in zip(positions(r),r['words']):
            if w is not None:groups[r['page'],p].update([w])
    return groups

def main():
    before=integrity()
    from analyze_structure import load as source_load
    source_rows,_=source_load()
    saved_rows=[json.loads(s) for s in (ROOT/'research/results/H_records.jsonl').open()]
    assert source_rows==saved_rows and len(saved_rows)==5216
    r=fixture(['ab','bc','ca',None,'ab','ca','bc','ab','ca','bc','ab','ca'])
    r2=fixture(['ca','ab','bc','ab','bc','ca','ab','ca','ab','bc','ca','ab'])
    model=Models([r,r2])
    # Independent unaggregated event counts check the counting optimisation.
    from word_order_test import shape
    u=C.Counter();t=C.defaultdict(C.Counter);p=C.defaultdict(C.Counter);c=C.defaultdict(C.Counter)
    for row in [r,r2]:
        prev=None
        for pos,w in zip(positions(row),row['words']):
            if w is None:prev=None;continue
            for h,y in model.events(w):
                u[y]+=1;t[h][y]+=1;p[pos,h][y]+=1
                if prev is not None:c[pos,prev,h][y]+=1
            expected=[0.]*4
            for h,y in model.events(w):
                for j,prob in enumerate(model.probabilities(pos,prev,h,y)):expected[j]-=math.log2(prob)
            assert expected==model.word_loss(pos,prev,w)
            prev=shape(w)
    assert (u,t,p,c)==(model.u,model.t,model.p,model.c)
    for pos,prev,h in [(positions(r)[1],('a','b',2),('a','b')), (('new','','first'),None,('x','y'))]:
        sums=[sum(model.probabilities(pos,prev,h,y)[i] for y in model.vocab) for i in range(4)]
        assert all(abs(s-1)<1e-12 for s in sums)
    assert all(x>0 for x in model.word_loss(positions(r)[1],None,tuple('unseen')))
    a=combine(model.score([r,r2]))
    for control in ['line','page']:
        fake,_=shuffled([r,r2],control,61408)
        assert inventories(fake)==inventories([r,r2])
        for x,y in zip([r,r2],fake):
            assert x['words'][0]==y['words'][0] and x['words'][-1]==y['words'][-1]
            assert [w is None for w in x['words']]==[w is None for w in y['words']]
            if control=='line':assert C.Counter(x['words'])==C.Counter(y['words'])
        b=combine(model.score(fake))
        assert all(abs(a['bits_per_token'][k]-b['bits_per_token'][k])<1e-10 for k in ['unigram','token_trigram','position'])
    # Unknown slot must reset context: predicting after it equals boundary prediction.
    after=model.score([fixture([None,'ab'])])
    # Position differs, so compare direct word loss with no predecessor explicitly.
    assert after['0']['loss']==model.word_loss(('P0','@','last'),None,tuple('ab'))
    assert model.word_loss(('P0','@','last'),None,tuple('ab'))[2:]==[model.word_loss(('P0','@','last'),None,tuple('ab'))[2]]*2
    actual=json.loads((OUT/'results.json').read_text())
    for mode,v in actual['representations'].items():
        rows,audit=load(mode)
        assert audit==v['audit']
        assignment=C.defaultdict(set)
        for r in rows:assignment[r['group']].add(r['fold'])
        assert all(len(s)==1 for s in assignment.values())
        for fam,key in [('P','prose'),('L','labels')]:
            z=v[key]
            assert z['observed']['tokens']==audit['slots'][fam+'_certain']
            recomputed=combine(z['groups'])
            for name in ['tokens','symbols','oov_symbols']:
                assert z['observed'][name]==recomputed[name]
            for name in ['bits_per_token','bits_per_symbol']:
                for model_name,value in recomputed[name].items():
                    assert math.isclose(value,z['observed'][name][model_name],abs_tol=1e-10)
            assert math.isclose(recomputed['gain_bits_per_token'],z['observed']['gain_bits_per_token'],abs_tol=1e-10)
            assert sum(f['tokens'] for f in z['folds'])==z['observed']['tokens']
            assert all(len(c['frozen_loss_replicates'])==49 for c in z['controls'].values())
        assert all(len(c['refit_gain_replicates'])==19 for c in v['prose']['controls'].values())
    artifact_hashes={p.name:sha(p) for p in [OUT/'PROTOCOL.md',OUT/'results.json']}
    if '--rerun' in sys.argv:
        subprocess.run([sys.executable,str(ROOT/'research/word_order_test.py')],check=True,stdout=subprocess.DEVNULL)
        assert artifact_hashes=={p:sha(OUT/p) for p in artifact_hashes}
    compared='--compare-rerun' in sys.argv
    if compared:
        other=Path(sys.argv[sys.argv.index('--compare-rerun')+1])
        assert artifact_hashes=={p:sha(other/p) for p in artifact_hashes}
    assert before==integrity()
    checks=dict(authorship="Flo's Lobster",date='2026-12-06',fixtures='passed',probability_normalisation='passed',
                OOV_finite='passed',uncertain_context_reset='passed',permutation_invariants='passed',
                grouped_split='passed',aggregate_reconciliation='passed',source_hashes='all five unchanged',
                parse_provenance='all 5216 saved H records match source parser',
                deterministic_rerun='passed' if '--rerun' in sys.argv or compared else 'not requested',
                artifact_sha256=artifact_hashes,script_sha256=sha(ROOT/'research/word_order_test.py'))
    checks['input_sha256']={p:sha(ROOT/p) for p in [
        'research/results/H_records.jsonl','research/metadata_audit/faces.csv',
        'research/analyze_structure.py','research/results/source_manifest.json']}
    (OUT/'validation.json').write_text(json.dumps(checks,indent=2,sort_keys=True)+'\n')
    print(json.dumps(checks,indent=2))

if __name__=='__main__':main()
