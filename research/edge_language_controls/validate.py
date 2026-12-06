#!/usr/bin/env python3
"""Independent fixtures, protected inputs and deterministic rerun. Flo's Lobster."""
import collections as C
import json
import math
import subprocess
import sys
from run import HERE,ROOT,Model,events,shuffle,sha,dump,W,UNK,total,reference_splits,voynich_splits

def main():
    frozen=json.loads((HERE/'freeze.json').read_text())
    assert frozen==dict(protocol_sha256=sha(HERE/'PROTOCOL.md'),run_sha256=sha(HERE/'run.py'))
    # Synthetic symbols only, never source samples.
    rows=[dict(id='fixture',group='fixture',words=[('a','b'),('c','a'),None,('c',),('a','b')])]
    m=Model(rows)
    assert list(events(rows[0]))==[(None,'a'),('b','c'),(None,'c'),('c','a')]
    for x in [None,'a','b','c','unseen']:
        assert abs(sum(m.probs(x,y)[0] for y in m.v)-1)<1e-12
        assert abs(sum(m.probs(x,y)[1] for y in m.v)-1)<1e-12
    p=(2+.1)/(4+.1*3)
    assert abs(m.probs('c','a')[0]-p)<1e-12
    assert abs(m.probs('c','a')[1]-(1+20*p)/21)<1e-12
    assert abs(m.probs('unseen','a')[0]-m.probs('unseen','a')[1])<1e-12
    assert all(math.isfinite(x) and x>0 for x in m.probs('b','new'))
    singles=[dict(id='one',group='one',words=[('a',)]),dict(id='two',group='two',words=[('c',)])]
    for z in m.score(singles).values():assert z['baseline']==z['context'] and z['adjacencies']==0
    for rep in range(99):
        s=shuffle(rows,rep);assert C.Counter(s[0]['words'])==C.Counter(rows[0]['words'])
        assert s[0]['words'][2] is None
    refs=reference_splits();assert set(refs)=={'en','de','fi','tr','es'}
    import hashlib
    corpus=json.loads((ROOT/'research/phase2/references/local_corpus.json').read_text())
    for msg in corpus['messages']:
        rank=hashlib.sha256(('flo-phase2-ref|'+msg['key']).encode()).hexdigest()
        assert rank==msg['rank']
        assert msg['split']==('test' if int(rank,16)%5==0 else 'train')
    a=voynich_splits('eva');b=voynich_splits('coalesced')
    for f,((tr,te),(tr2,te2)) in enumerate(zip(a,b)):
        assert [r['id'] for r in tr]==[r['id'] for r in tr2]
        assert [r['id'] for r in te]==[r['id'] for r in te2]
        assert not {r['group'] for r in tr}&{r['group'] for r in te}
    result=json.loads((HERE/'results.json').read_text())
    for name,v in result['results'].items():
        assert total(v['groups'])==v['observed']
        for control in v['controls'].values():
            assert len(control)==99
            for rep in control:assert total(rep['groups'])==rep['summary']
        assert sum(f['test']['tokens'] for f in v['folds'])==v['observed']['tokens']
    if '--rerun' in sys.argv:
        (HERE/'rerun').mkdir(exist_ok=True)
        subprocess.run([sys.executable,'-B',str(HERE/'run.py'),'--output',str(HERE/'rerun/results.json')],check=True)
    assert (HERE/'results.json').read_bytes()==(HERE/'rerun/results.json').read_bytes()
    protected=json.loads((HERE/'protected.json').read_text())
    for path,z in protected.items():
        p=ROOT/path;assert sha(p)==z['sha256'] and p.stat().st_size==z['bytes'],path
    prefix=json.loads((HERE/'log_prefix.json').read_text());data=(ROOT/'research/VOYNICH_CODEX_LOG.md').read_bytes()
    import hashlib
    assert hashlib.sha256(data[:prefix['bytes']]).hexdigest()==prefix['sha256']
    W.integrity()
    dump(HERE/'validation.json',dict(authorship="Flo's Lobster",passed=True,protected_files=len(protected),original_sources=len(W.integrity()),log_prefix_unchanged=True,independent_rerun_byte_identical=True,results_sha256=sha(HERE/'results.json'),protocol_sha256=sha(HERE/'PROTOCOL.md'),checks=['synthetic independent probabilities and normalization','finite OOV and unseen-context backoff','message/uncertainty resets','99 shuffle inventory and uncertainty-mask fixtures','source-key disjointness and inherited grouped folds','identical row selection across encodings','control and fold arithmetic','all protected input hashes/bytes','append-only log prefix','byte-identical independent rerun']))
    print('Validation passed; no source text displayed.')
if __name__=='__main__':main()
