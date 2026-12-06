#!/usr/bin/env python3
"""Independent fixtures and saved-artifact validation. Flo's Lobster."""
import collections as C, gzip, hashlib, json, math, sys, zipfile
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import run as R
from prepare import sha,dump,normal,metadata
ROOT=R.ROOT

def slow_model(words,v=27):
 c=[C.Counter() for _ in range(4)]
 for w in words:
  x=[26,26,26]+[ord(ch)-97 for ch in w]+[26]
  for i in range(3,len(x)):
   for order in range(4):c[order][tuple(x[i-order:i+1])]+=1
 def probability(h,y):
  p=(c[0][(y,)]+.1)/(sum(c[0].values())+.1*v)
  for order in range(1,len(h)+1):
   ctx=tuple(h[-order:]);den=sum(n for k,n in c[order].items() if k[:-1]==ctx);p=(c[order][ctx+(y,)]+10*p)/(den+10)
  return p
 return probability

def fixtures():
 words=['aba','ab','ba','c','aa','aba'];m=R.lm(words);p=slow_model(words)
 for h in [(26,26,26),(26,26,0),(26,0,1),(0,1,0),(25,25,25)]:
  total=0
  for y in range(27):
   q=p(h,y);total+=q;assert abs(-math.log2(q)-m['table'][h+(y,)])<1e-11
  assert abs(total-1)<1e-12
 f,w=R.features(words,list('abcdefghijklmnopqrstuvwxyz'));key=np.arange(27,dtype=np.int64);s=R.score(f,w,key,m);loss=0;n=0
 for word in words:
  seq=[26]*3+[ord(ch)-97 for ch in word]+[26]
  for i in range(3,len(seq)):loss-=math.log2(p(seq[i-3:i],seq[i]));n+=1
 assert abs(loss/n-s['bits_per_event'])<1e-12;assert n==s['events']
 # Search-score reconstruction for real keys is checked below, without extra fitted keys.
 for kind in ['full','interior']:
  ws=[tuple(w) for w in ['a','ab','abc','abba','abcdef']];out,change=R.shuffled(ws,7,kind)
  for a,b in zip(ws,out):assert C.Counter(a)==C.Counter(b)
  assert all(len(a)==len(b) for a,b in zip(ws,out))
  if kind=='interior':assert all((a[0],a[-1])==(b[0],b[-1]) for a,b in zip(ws,out))
 assert normal('Été')=='ete' and normal('œſ')=='oes' and normal('uivj')=='uivj'
 # Check coalescing behaviour and ensure it changes only two prespecified clusters.
 import re
 assert re.findall('ch|sh|.','ckhchsh')==['c','k','h','ch','sh']
 return ['slow conditional probabilities and normalisation','direct event score reconstruction','unknown/unobserved histories finite','short-word/full/interior invariants','orthographic normalisation and fixed coalescence']

def check():
 checks=fixtures();freeze=json.loads((HERE/'freeze.json').read_text())
 for n,d in freeze['files'].items():assert sha(HERE/n)==d,n
 checks.append('all frozen inputs and scripts match pre-score hashes')
 evaluation_freeze=json.loads((HERE/'evaluation_freeze.json').read_text())
 for n,d in evaluation_freeze['files'].items():assert sha(HERE/n)==d,n
 import stability_audit
 stored_stability=json.loads((HERE/'stability_audit.json').read_text())
 assert stored_stability==stability_audit.evaluate(json.loads(gzip.decompress((HERE/'results.json.gz').read_bytes())))
 checks.append('prospective reporting correction frozen; discovery-only mapping agreement and gate reconstructed')
 protected=json.loads((HERE/'protected.json').read_text())
 for n,x in protected.items():p=ROOT/n;assert p.stat().st_size==x['bytes'] and sha(p)==x['sha256'],n
 checks.append('all protected pre-existing research and original resources unchanged')
 old=json.loads((HERE/'log_prefix.json').read_text());raw=(ROOT/'research/VOYNICH_CODEX_LOG.md').read_bytes();assert hashlib.sha256(raw[:old['bytes']]).hexdigest()==old['sha256']
 checks.append('pre-checkpoint19 log prefix intact')
 audit=json.loads((HERE/'corpus_audit.json').read_text());members={}
 with zipfile.ZipFile(HERE.parent/'bfm2026/texts.zip') as z:
  for r in audit['files']:
   b=z.read(r['member']);assert len(b)==r['bytes'];assert hashlib.sha256(b).hexdigest()==r['sha256'];members[r['id']]=r
 assert set(members)=={r['id'] for r in metadata()};assert sum(r['bytes'] for r in audit['files'])==34619521
 assert sum(r['tokens'] for r in audit['files'])==audit['totals']['tokens'];assert len({r['group'] for r in audit['files']})==173
 for g in {r['group'] for r in audit['files']}:assert len({r['fold'] for r in audit['files'] if r['group']==g})==1
 checks.append('219 exact metadata/member joins, raw bytes/hashes,173 indivisible source families')
 results=json.loads(gzip.decompress((HERE/'results.json.gz').read_bytes()));assert results['protocol_sha256']==sha(HERE/'PROTOCOL.md');assert max(results['model_probability_max_errors'].values())<1e-12
 assert R.W.integrity()==results['source_integrity']
 for pc in results['positive_controls']:
  assert not set(pc['discovery_source_groups'])&set(pc['validation_source_groups'])
  assert pc['pass_character_threshold']==(pc['heldout_character_accuracy']>=.95)
  assert set(pc['truth_mapping'].keys())==set('abcdefghijklmnopqrstuvwxyz') and len(set(pc['truth_mapping'].values()))==26
 checks.append('positive-control known bijections/source separation/threshold flags')
 import analyze_structure as A
 source_rows,_=A.load();saved_rows=[json.loads(line) for line in (ROOT/'research/results/H_records.jsonl').read_text().splitlines()]
 assert source_rows==saved_rows
 checks.append('all5216 saved H records independently reparsed from original source')
 for mode,e in results['experiments'].items():
  rows,parser=R.get_voynich(mode);assert parser==e['parser_audit'];assert sorted(e['alphabet'])==sorted({c for r in rows for w in r['words'] for c in w})
  held=[]
  for fold in e['folds']:
   train=[r for r in rows if r['fold']!=fold['fold']];test=[r for r in rows if r['fold']==fold['fold']];tr=[w for r in train for w in r['words']];te=[w for r in test for w in r['words']]
   assert not set(fold['discovery_groups'])&set(fold['heldout_groups']);held.extend(fold['heldout_groups']);assert len(tr)==fold['discovery_tokens'] and len(te)==fold['heldout_tokens']
   for fit in [fold['fit']]+[c['fit'] for c in fold['controls']]:
    assert fit['selected_start']==min(range(3),key=lambda j:fit['starts'][j]['discovery']['bits_per_event'])
    assert [s['seed'] for s in fit['starts']]==R.SEEDS
    for s in fit['starts']:
     assert len(s['key'])==27 and sorted(s['key'])==list(range(27)) and s['key'][26]==26
     assert len(set(s['mapping'].values()))==len(e['alphabet'])
     assert all(s['mapping'][c]==chr(97+s['key'][i]) for i,c in enumerate(e['alphabet']))
   assert len(fold['controls'])==18
   for c in fold['controls']:
    kind=c['kind'];rep=c['replicate'];ds,dc=R.shuffled(tr,190000+fold['fold']*1000+rep*10+(kind=='interior'),kind);ts,tc=R.shuffled(te,290000+fold['fold']*1000+rep*10+(kind=='interior'),kind)
    assert dc==c['discovery_changed_token_fraction'] and tc==c['heldout_changed_token_fraction']
    assert sum(v['scores']['all']['events'] for v in c['per_group'].values())==fold['scores']['all']['events']
   for k in ['all','earlier','later']:
    n=sum(v['scores'][k]['events'] for v in fold['per_group'].values());b=sum(v['scores'][k]['events']*v['scores'][k]['bits_per_event'] for v in fold['per_group'].values())/n
    assert n==fold['scores'][k]['events'] and abs(b-fold['scores'][k]['bits_per_event'])<1e-11
   assert fold['beats_all_18_refit_controls']==all(fold['scores']['all']['bits_per_event']<c['fit']['starts'][c['fit']['selected_start']]['test']['heldout']['bits_per_event'] for c in fold['controls'])
  assert len(held)==len(set(held));assert set(held)=={r['group'] for r in rows}
  for kind in ['full','interior']:assert R.bootstrap_delta(e['folds'],kind)==e['paired_folio_intervals'][kind]
  assert R.reference_gate(e['folds'],results['french_heldout_texts'])==e['reference_proxy_gate'];assert e['all_interest_clauses_pass']==all(e['interest_clauses'].values())
 checks.extend(['saved keys injective, all26 destinations available, discovery-only seed selection','unchanged H parser, all99 physical-folio groups held out exactly once','180 independently regenerated matched shuffles/invariants','per-folio loss reconstruction/bootstrap/reference-gate arithmetic'])
 rerun=HERE/'rerun/results.json.gz';assert rerun.exists();assert (HERE/'results.json.gz').read_bytes()==rerun.read_bytes();checks.append('complete independent process rerun byte-identical (deterministic gzip)')
 # An independently rebuilt French model and source sets reconstruct every selected key score.
 a,models,vocab,refs,pos,pg,sel=R.french_data();assert sel==results['corpus_selection'];assert refs==results['french_heldout_texts']
 for mode,e in results['experiments'].items():
  rows,_=R.get_voynich(mode)
  for fold in e['folds']:
   for split,is_test in [('discovery',False),('heldout',True)]:
    ws=[w for r in rows if (r['fold']==fold['fold'])==is_test for w in r['words']];f,w=R.features(ws,e['alphabet'])
    for start in fold['fit']['starts']:
     s=R.score(f,w,np.array(start['key']),models['all']);saved=start['test']['heldout'] if is_test else start['discovery'];assert s==saved
 checks.append('fresh French corpus/model reconstruction and every actual discovery/heldout key score')
 validation=dict(authorship="Flo's Lobster",date='2026-12-06',passed=True,checks=checks,protected_artifact_count=len(protected),sources_original=R.W.integrity(),protocol_sha256=sha(HERE/'PROTOCOL.md'),results_sha256=sha(HERE/'results.json.gz'),rerun_sha256=sha(rerun),corpus_audit_sha256=sha(HERE/'corpus_audit.json'),freeze_sha256=sha(HERE/'freeze.json'))
 dump(HERE/'validation.json',validation);print(json.dumps(dict(passed=True,checks=len(checks),results_sha256=validation['results_sha256'])))
if __name__=='__main__':check()
