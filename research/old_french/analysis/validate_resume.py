#!/usr/bin/env python3
"""Validate continuation using saved sufficient data; no source bodies. Flo's Lobster."""
import collections as C,gzip,hashlib,itertools,json,math,sys,zipfile
from pathlib import Path
import numpy as np
import resume as Q
import run as R
import validate as V
import stability_audit as S
from prepare import sha,dump
HERE=Path(__file__).resolve().parent
ROOT=R.ROOT

def check():
 checks=V.fixtures()
 for filename in ['freeze.json','evaluation_freeze.json','resume_freeze.json']:
  for n,d in json.loads((HERE/filename).read_text())['files'].items():assert sha(HERE/n)==d,(filename,n)
 checks.append('original protocol/scripts plus prospective evaluation/continuation freezes intact')
 protected=json.loads((HERE/'protected.json').read_text())
 for n,x in protected.items():p=ROOT/n;assert p.stat().st_size==x['bytes'] and sha(p)==x['sha256'],n
 checks.append('all protected pre-existing research and original source byte counts/hashes intact')
 prefix=json.loads((HERE/'log_prefix.json').read_text());raw=(ROOT/'research/VOYNICH_CODEX_LOG.md').read_bytes();assert hashlib.sha256(raw[:prefix['bytes']]).hexdigest()==prefix['sha256'];checks.append('pre-checkpoint19 log prefix intact')
 a=json.loads((HERE/'corpus_audit.json').read_text())
 # Inspect archive directory only. Never decompress/reread TXT members.
 with zipfile.ZipFile(HERE.parent/'bfm2026/texts.zip') as z:infos={i.filename:i for i in z.infolist() if i.filename.endswith('.txt')}
 assert len(infos)==219
 for r in a['files']:
  assert r['member'] in infos and infos[r['member']].file_size==r['bytes'];assert Path(r['member']).stem==r['id']==r['metadata']['id'];assert r['metadata_status']=='BFM2022 exact ID match';assert len(r['sha256'])==64
 assert sum(r['bytes'] for r in a['files'])==34619521 and sum(r['tokens'] for r in a['files'])==6387393
 assert len({r['group'] for r in a['files']})==173
 for g in {r['group'] for r in a['files']}:assert len({r['fold'] for r in a['files'] if r['group']==g})==1
 for n,x in a['source_files'].items():p=HERE.parent/'bfm2026'/n;assert p.stat().st_size==x['bytes'] and sha(p)==x['sha256']
 checks.append('unchanged archive/metadata hashes bind prior member hashes and219 joins; ZIP directory sizes checked without TXT reread')
 ortho=json.loads((HERE/'orthography_audit.json').read_text());counts=C.Counter()
 for r in ortho['files']:counts.update(r['native_lowercase_letter_counts']);assert sum(r['native_lowercase_letter_counts'].values())==r['letter_count']
 assert dict(counts)==ortho['native_lowercase_letter_counts'] and ortho['corpus_audit_sha256']==sha(HERE/'corpus_audit.json');checks.append('saved native orthography summaries and source-audit binding reconstruct')
 results=json.loads(gzip.decompress((HERE/'results.json.gz').read_bytes()));rerun=HERE/'rerun/results.json.gz';assert rerun.exists();assert (HERE/'results.json.gz').read_bytes()==rerun.read_bytes();checks.append('complete independently searched rerun is byte-identical; no shared fit checkpoints')
 assert results['protocol_sha256']==sha(HERE/'PROTOCOL.md') and R.W.integrity()==results['source_integrity']
 state=Q.load_pickle(HERE/'resume_state/french_state.pkl.gz');vs=Q.load_pickle(HERE/'resume_state/voynich_segments.pkl.gz');audit,models,vocab,refs,positive,groups,selection=state
 R.get_voynich=lambda mode:Q.voynich_from_cache(vs,mode)
 assert selection==results['corpus_selection'] and refs==results['french_heldout_texts']
 for m in models.values():
  assert np.max(np.abs(np.exp2(-m['table']).sum(axis=3)-1))<1e-12 and np.isfinite(m['table']).all()
 assert max(results['model_probability_max_errors'].values())<1e-12
 checks.append('saved French sufficient-state/reference summaries match; all scorer histories normalise and remain finite')
 remaining=C.Counter();cap={}
 for r in sorted(a['files'],key=lambda x:x['id']):n=min(r['tokens'],max(0,30000-remaining[r['group']]));remaining[r['group']]+=n;cap[r['id']]=n
 assert cap==selection['capped_tokens_by_file'];assert sum(n for i,n in cap.items() if next(r for r in a['files'] if r['id']==i)['fold']!=0)==selection['training_tokens']
 checks.append('training/heldout source-family separation and unchanged per-family caps/counts')
 for pc in results['positive_controls']:
  assert not set(pc['discovery_source_groups'])&set(pc['validation_source_groups']);truth=pc['truth_mapping'];enc={v:k for k,v in truth.items()};assert len(enc)==26
  test=positive[1][:10000];disc=positive[0][:25000];t=[tuple(enc[c] for c in w) for w in test];d=[tuple(enc[c] for c in w) for w in disc]
  for words,name in [(d,'discovery'),(t,'heldout')]:
   f,w=R.features(words,list('abcdefghijklmnopqrstuvwxyz'))
   for st in pc['fit']['starts']:
    s=R.score(f,w,np.array(st['key']),models['all']);saved=st['discovery'] if name=='discovery' else st['test']['heldout'];assert all(abs(s[k]-saved[k])<1e-11 for k in s)
  st=pc['fit']['starts'][pc['fit']['selected_start']];mp=st['mapping'];hits=sum(mp[c]==p for word,plain in zip(t,test) for c,p in zip(word,plain));den=sum(map(len,test));assert hits/den==pc['heldout_character_accuracy'];assert pc['pass_character_threshold']==(hits/den>=.95)
  assert sum(all(mp[c]==p for c,p in zip(word,plain)) for word,plain in zip(t,test))/len(test)==pc['heldout_exact_word_accuracy']
 checks.append('all positive seed scores, known-cipher roundtrip, held-out character/word recovery and calibration flags reconstruct')
 totalfits=5
 for mode,e in results['experiments'].items():
  rows,parser=R.get_voynich(mode);assert parser==e['parser_audit'];assert sorted(e['alphabet'])==sorted({c for r in rows for w in r['words'] for c in w});held=[]
  assert sum(len(r['words']) for r in rows)==34355 and len({r['group'] for r in rows})==99
  for fold in e['folds']:
   fno=fold['fold'];train=[r for r in rows if r['fold']!=fno];test=[r for r in rows if r['fold']==fno];tr=[w for r in train for w in r['words']];te=[w for r in test for w in r['words']]
   assert not set(fold['discovery_groups'])&set(fold['heldout_groups']);held.extend(fold['heldout_groups']);assert len(tr)==fold['discovery_tokens'] and len(te)==fold['heldout_tokens']
   for fit in [fold['fit']]+[c['fit'] for c in fold['controls']]:
    totalfits+=1;assert fit['selected_start']==min(range(3),key=lambda j:fit['starts'][j]['discovery']['bits_per_event']);assert [s['seed'] for s in fit['starts']]==R.SEEDS
    for s in fit['starts']:assert sorted(s['key'])==list(range(27)) and s['key'][26]==26 and len(set(s['mapping'].values()))==len(e['alphabet'])
   for ws,is_test in [(tr,False),(te,True)]:
    f,w=R.features(ws,e['alphabet'])
    for st in fold['fit']['starts']:
     s=R.score(f,w,np.array(st['key']),models['all']);saved=st['test']['heldout'] if is_test else st['discovery'];assert all(abs(s[k]-saved[k])<1e-11 for k in s)
   assert len(fold['controls'])==18
   for control in fold['controls']:
    kind=control['kind'];rep=control['replicate'];ds,dc=R.shuffled(tr,190000+fno*1000+rep*10+(kind=='interior'),kind);ts,tc=R.shuffled(te,290000+fno*1000+rep*10+(kind=='interior'),kind);assert dc==control['discovery_changed_token_fraction'] and tc==control['heldout_changed_token_fraction']
    # Independently check per-word component multisets on deterministic samples.
    for original,changed in [(tr,ds),(te,ts)]:
     for ix in range(0,len(original),max(1,len(original)//31)):assert C.Counter(original[ix])==C.Counter(changed[ix])
    for ws,is_test in [(ds,False),(ts,True)]:
     f,w=R.features(ws,e['alphabet'])
     for st in control['fit']['starts']:
      actual=R.score(f,w,np.array(st['key']),models['all']);saved=st['test']['heldout'] if is_test else st['discovery'];assert all(abs(actual[k]-saved[k])<1e-11 for k in actual)
    n=sum(v['scores']['all']['events'] for v in control['per_group'].values());b=sum(v['scores']['all']['events']*v['scores']['all']['bits_per_event'] for v in control['per_group'].values())/n;chosen=control['fit']['starts'][control['fit']['selected_start']]['test']['heldout'];assert n==chosen['events'] and abs(b-chosen['bits_per_event'])<1e-11
   for k in ['all','earlier','later']:
    n=sum(v['scores'][k]['events'] for v in fold['per_group'].values());b=sum(v['scores'][k]['events']*v['scores'][k]['bits_per_event'] for v in fold['per_group'].values())/n;assert n==fold['scores'][k]['events'] and abs(b-fold['scores'][k]['bits_per_event'])<1e-11
   assert fold['beats_all_18_refit_controls']==all(fold['scores']['all']['bits_per_event']<c['fit']['starts'][c['fit']['selected_start']]['test']['heldout']['bits_per_event'] for c in fold['controls'])
  assert len(held)==len(set(held))==99;assert set(held)=={r['group'] for r in rows}
  for kind in ['full','interior']:assert R.bootstrap_delta(e['folds'],kind)==e['paired_folio_intervals'][kind]
  assert R.reference_gate(e['folds'],refs)==e['reference_proxy_gate'];assert e['all_interest_clauses_pass']==all(e['interest_clauses'].values())
 assert totalfits==195;checks.extend(['all195 fits/585 keys injective; unchanged discovery-only seed selection','derived saved-H segments retain34355 P tokens/99 groups and complete grouped fivefold holdouts','all180 matched decoy shuffles regenerated; every seed discovery/test score reconstructed','all actual seed scores, folio aggregates, conditional bootstrap intervals and proxy gates reconstruct'])
 stored=json.loads((HERE/'stability_audit.json').read_text());assert stored==S.evaluate(results);checks.append('prospective discovery-frequency stability correction reconstructed without key/likelihood changes')
 for directory in [HERE,HERE/'rerun']:
  starts=list((directory/'fit_checkpoints').glob('*.seed*.json'));fits=[p for p in (directory/'fit_checkpoints').glob('*.json') if '.seed' not in p.name];assert len(starts)==585 and len(fits)==195
 checks.append('incremental585-start/195-fit manifests complete and independently stored in both runs')
 eq=json.loads((HERE/'optimizer_equivalence.json').read_text());assert eq['passed'] and len(eq['checks'])==6;checks.append('six complete original/cached synthetic optimiser trajectories agree (pre-Voynich inspection)')
 validation=dict(authorship="Flo's Lobster",date='2026-12-06',passed=True,checks=checks,protected_artifact_count=len(protected),sources_original=R.W.integrity(),protocol_sha256=sha(HERE/'PROTOCOL.md'),results_sha256=sha(HERE/'results.json.gz'),rerun_sha256=sha(rerun),corpus_audit_sha256=sha(HERE/'corpus_audit.json'),freeze_sha256=sha(HERE/'freeze.json'),resume_freeze_sha256=sha(HERE/'resume_freeze.json'),source_body_reread=False,derived_state_hashes={p.name:sha(p) for p in sorted((HERE/'resume_state').glob('*.gz'))})
 dump(HERE/'validation.json',validation);print(json.dumps(dict(passed=True,checks=len(checks),results_sha256=validation['results_sha256'])))
if __name__=='__main__':check()
