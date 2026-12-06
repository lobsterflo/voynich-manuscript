#!/usr/bin/env python3
"""Flo's Lobster — independent fixtures, provenance and deterministic rerun check."""
import collections as C
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
sys.dont_write_bytecode=True
from run import W, HERE, MASKS, project, invariants, contrasts, losses

def fixture(words):
    return dict(page='fixture',group='0',fold=0,kind='P0',marker='@',family='P',words=[tuple(w) if w else None for w in words])

def main():
    initial=W.integrity()
    r=fixture(['ab','bc','ca',None,'ab','ca','bc','ab','ca','bc','ab','ca'])
    r2=fixture(['ca','ab','bc','ab','bc','ca','ab','ca','ab','bc','ca','ab'])
    base=W.Models([r,r2])
    for name,mask in MASKS.items():
        model=project(base,mask)
        independent=C.defaultdict(C.Counter)
        for row in [r,r2]:
            prev=None
            for pos,w in zip(W.positions(row),row['words']):
                if w is None:prev=None;continue
                if prev is not None:
                    for h,y in base.events(w):
                        independent[pos,tuple(prev[i] for i in mask),h][y]+=1
                prev=W.shape(w)
        assert independent==model.c
        # Independent event-by-event calculation bypasses projected word-loss method.
        for row in [r,r2]:
            prev=None
            for pos,w in zip(W.positions(row),row['words']):
                if w is None:prev=None;continue
                projected=None if prev is None else tuple(prev[i] for i in mask)
                expected=[0.]*4
                for h,y in base.events(w):
                    for i,p in enumerate(model.probabilities(pos,projected,h,y)):
                        expected[i]-=math.log2(p)
                    for i in range(4):
                        assert abs(sum(model.probabilities(pos,projected,h,s)[i] for s in model.vocab)-1)<1e-12
                assert all(abs(a-b)<1e-12 for a,b in zip(expected,model.word_loss(pos,prev,w)))
                prev=W.shape(model.mapped(w))
        after=model.score([fixture([None,'ab'])])['0']['loss']
        assert after==model.word_loss(('P0','@','last'),None,tuple('ab'))
        assert after[2]==after[3]
        assert all(math.isfinite(x) for x in model.word_loss(('new','','first'),('x','y',4),tuple('unseen')))
        if name=='FLN':assert model.score([r,r2])==base.score([r,r2])
    assert W.shape(tuple('abcdef'))==('a','f',4)
    for rep in range(19):
        fake,_=W.shuffled([r,r2],'line',W.SEED+rep)
        invariants([r,r2],fake)
    if '--fixtures-only' in sys.argv:
        print('Independent feature-pooling, probability, OOV, reset and shuffle fixtures passed.')
        return
    from analyze_structure import load as source_load
    saved=[json.loads(s) for s in (W.ROOT/'research/results/H_records.jsonl').open()]
    parsed,_=source_load()
    assert parsed==saved and len(saved)==5216
    previous=json.loads((W.OUT/'results.json').read_text())
    actual=json.loads((HERE/'results.json').read_text())
    assert actual['source_integrity_before']==actual['source_integrity_after']==initial
    for mode,v in actual['representations'].items():
        _,audit=W.load(mode)
        assert audit==v['audit']==previous['representations'][mode]['audit']
        for fam,key in [('P','prose'),('L','labels')]:
            z=v[key];full=z['groups']['FLN']
            assert sum(g['tokens'] for g in full.values())==audit['slots'][fam+'_certain']
            for name,g in z['groups'].items():
                s=z['summary'][name];a,b=contrasts(g,full)
                assert abs(a-s['position_gain'])<1e-12 and abs(b-s['full_advantage'])<1e-12
                assert abs(losses(g)-s['loss_bits_per_token'])<1e-12
                assert sum(f['models'][name]['tokens'] for f in z['folds'])==s['tokens']
                for folio,q in g.items():
                    assert q['tokens']==full[folio]['tokens']
                    assert q['loss'][:3]==full[folio]['loss'][:3]
                    if name=='position':assert q['loss'][2]==q['loss'][3]
            for folio,g in full.items():
                assert g==previous['representations'][mode][key]['groups'][folio]
            if fam=='P':
                assert len(z['line_refit_controls'])==19
                assert len(z['changes'])==95
                original_control=previous['representations'][mode][key]['controls']['line']['refit_gain_replicates']
                for rep in z['line_refit_controls']:
                    assert abs(rep['summary']['FLN']['position_gain']-original_control[rep['replicate']])<1e-10
                    for name,g in rep['groups'].items():
                        assert abs(losses(g,2)-losses(z['groups'][name],2))<1e-9
            else:assert not z['line_refit_controls']
    protected=json.loads((HERE/'original_artifacts.json').read_text())
    assert all(W.sha(W.ROOT/p)==h for p,h in protected.items())
    prefix=json.loads((HERE/'log_prefix.json').read_text())
    log=(W.ROOT/'research/VOYNICH_CODEX_LOG.md').read_bytes()
    assert hashlib.sha256(log[:prefix['bytes']]).hexdigest()==prefix['sha256']
    assert actual['protocol_sha256']==W.sha(HERE/'PROTOCOL.md')
    rerun=HERE/'rerun/results.json'
    if '--rerun' in sys.argv:
        rerun.parent.mkdir(exist_ok=True)
        subprocess.run([sys.executable,'-B',str(HERE/'run.py'),'--output',str(rerun)],check=True)
    assert rerun.exists() and W.sha(rerun)==W.sha(HERE/'results.json')
    assert initial==W.integrity()
    result=dict(authorship="Flo's Lobster",date='2026-12-06',fixtures='independent counts and event probabilities passed for all seven subsets',
                probability_normalisation='passed',OOV_and_uncertainty_reset='passed',
                original_per_folio_scores='exact equality for full context, all four losses, both encodings and populations',
                original_refit_controls='all 19 original line-shuffle full-context gains reproduced in both encodings',
                fold_assignment='exact equality to checkpoint15',control_invariants='all 19 train/test line refits, five folds, both encodings',
                parse_provenance='all 5216 H records equal original source parse; no bodies printed',
                old_artifacts=f'{len(protected)} hashes unchanged',log_prefix='unchanged',
                source_integrity=W.integrity(),deterministic_rerun='byte-identical complete independent rerun',
                git_status=subprocess.check_output(['git','status','--short'],cwd=W.ROOT,text=True).strip(),
                artifact_sha256={str(p.relative_to(HERE)):W.sha(p) for p in [HERE/'PROTOCOL.md',HERE/'results.json',rerun,HERE/'run.py',HERE/'validate.py',HERE/'report.py',HERE/'REPORT.md',HERE/'original_artifacts.json',HERE/'log_prefix.json']})
    (HERE/'validation.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print('Validation passed; original sources/artifacts unchanged; deterministic rerun byte-identical.')

if __name__=='__main__':main()
