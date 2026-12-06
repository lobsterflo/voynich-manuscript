#!/usr/bin/env python3
"""Frozen conditional post-hoc evaluation only. Flo's Lobster, 2026-12-06."""
import os,sys
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.dont_write_bytecode=True
from pathlib import Path
import collections as C,gzip,hashlib,json,pickle,re
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OLD=HERE.parent/'analysis'
sys.path.insert(0,str(OLD))
import run as R
import numpy as np
TRANS=str.maketrans({'i':'i','j':'i','u':'u','v':'u'})
POLICY=dict(date='2026-12-06',authorship="Flo's Lobster",label='conditional, post-hoc sensitivity; not independent evidence',transformation='i,j -> i; u,v -> u',keys='existing selected_start indices only; no selection, fitting or retuning',scorer='original 27 outcomes including boundary; original .1/10/10/10 smoothing; rebuild counts from identically capped, merged derived training tokens',suffixes=R.ENDINGS,delta='merged minus original',controls='none generated or evaluated',source_body_reread=False)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
def load(p):
 with gzip.open(p,'rb') as f:return pickle.load(f)
def snapshot():
 out={}
 for base,ds,fs in os.walk(ROOT):
  ds[:]=sorted(d for d in ds if d not in {'.git','.venv','.agents','.aws','.codex'} and Path(base)/d!=HERE)
  for n in sorted(fs):
   p=Path(base)/n
   if p.is_file():out[str(p.relative_to(ROOT))]=dict(bytes=p.stat().st_size,sha256=sha(p))
 return out
def intact(manifest):
 for n,v in manifest.items():
  p=ROOT/n
  if n=='research/VOYNICH_CODEX_LOG.md':
   with p.open('rb') as f:b=f.read(v['bytes'])
   assert hashlib.sha256(b).hexdigest()==v['sha256'],n
  else:assert p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],n
 assert set(snapshot())==set(manifest),'unexpected pre-existing-tree additions'
def close(a,b):
 if isinstance(a,dict):
  assert a.keys()==b.keys()
  for k in a:close(a[k],b[k])
 elif isinstance(a,(int,float)):assert abs(a-b)<1e-10,(a,b)
 else:assert a==b

def checkpoint19_integrity():
 integrity=json.loads((OLD/'integrity.json').read_text())
 for n,v in integrity['artifacts'].items():
  p=OLD/n;assert p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],n
 for n,v in integrity['source_files'].items():
  p=HERE.parent/'bfm2026'/n;assert p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],n
 for n,v in json.loads((OLD/'protected.json').read_text()).items():
  p=ROOT/n;assert p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],n
 for n,v in json.loads((OLD/'validation.json').read_text())['sources_original'].items():
  p=ROOT/n;assert p.stat().st_size==v['expected_bytes'] and sha(p)==v['expected'],n
 with (ROOT/'research/VOYNICH_CODEX_LOG.md').open('rb') as f:raw=f.read(integrity['final_log_bytes'])
 assert hashlib.sha256(raw).hexdigest()==integrity['final_log_sha256']

def evaluate():
 result=json.loads(gzip.decompress((OLD/'results.json.gz').read_bytes()))
 audit,models,vocab,refs,_,_,selection=load(OLD/'resume_state/french_state.pkl.gz')
 vs,va=load(OLD/'resume_state/voynich_segments.pkl.gz')
 assert refs==result['french_heldout_texts'] and selection==result['corpus_selection']
 bodies=json.loads(gzip.decompress((OLD/'corpus_words.json.gz').read_bytes()))
 remaining=C.Counter();selected={}
 for r in sorted(audit['files'],key=lambda x:x['id']):
  ws=bodies[r['id']][:max(0,30000-remaining[r['group']])];remaining[r['group']]+=len(ws);selected[r['id']]=ws
 assert {k:len(v) for k,v in selected.items()}==selection['capped_tokens_by_file']
 family_folds=C.defaultdict(set)
 for r in audit['files']:family_folds[r['group']].add(r['fold'])
 assert all(len(x)==1 for x in family_folds.values())
 training={r['group'] for r in audit['files'] if r['fold']!=0};held={r['group'] for r in audit['files'] if r['fold']==0};assert not training&held
 merged_vocab={w.translate(TRANS) for w in vocab}
 merged_models={}
 for name in ['all','earlier','later']:
  train=[w for r in audit['files'] if r['fold']!=0 and (name=='all' or (r['metadata']['siècle'] in ['14','15'])==(name=='later')) for w in selected[r['id']]]
  assert set(train)<=vocab
  # Verify exact original model recoverability before changing scorer inputs.
  original=R.lm(train)
  for k in ['table','trigram','unigram','counts']:assert np.array_equal(original[k],models[name][k]),name
  merged_models[name]=R.lm([w.translate(TRANS) for w in train])
  assert merged_models[name]['normalisation_error']<1e-12
 del bodies,train,original
 alpha=list('abcdefghijklmnopqrstuvwxyz');identity=np.arange(27,dtype=np.int64)
 def measurement(ws,ms,lex):
  f,w=R.features(ws,alpha)
  return dict(scores={k:R.score(f,w,identity,m) for k,m in ms.items()},statistics=R.stat(ws,lex))
 def pair(ws,saved):
  a=measurement(ws,models,vocab);close(a,saved)
  b=measurement([w.translate(TRANS) for w in ws],merged_models,merged_vocab)
  def difference(x,y):
   if isinstance(x,dict):return {k:difference(x[k],y[k]) for k in x}
   return y-x
  # Length histogram domains stay identical under a letter-to-letter merge.
  return dict(original=a,merged=b,delta=difference(a,b))
 reference=[];merged_refs=[]
 ref_by_id={r['id']:r for r in refs}
 for r in audit['files']:
  if r['fold']!=0:continue
  old=ref_by_id[r['id']]
  if old['status']!='scored':
   reference.append(dict(id=r['id'],group=r['group'],status=old['status']));merged_refs.append(old);continue
  p=pair(selected[r['id']],dict(scores=old['score'],statistics=old['statistics']))
  reference.append(dict(id=r['id'],group=r['group'],metadata=r['metadata'],status='scored',**p))
  merged_refs.append(dict(**{k:old[k] for k in ['id','group','metadata','status']},statistics=p['merged']['statistics']))
 experiments={}
 for mode,e in result['experiments'].items():
  rows=[]
  for r in vs:
   if r['family']!='P':continue
   ws=[tuple(w) if mode=='eva' else tuple(re.findall('ch|sh|.',''.join(w))) for w in r['words'] if w is not None]
   rows.append(dict(group=r['group'],fold=r['fold'],words=ws))
  folds=[];seen=[];merged_for_gate=[]
  for fold in e['folds']:
   no=fold['fold'];test=[r for r in rows if r['fold']==no]
   groups=sorted({r['group'] for r in test});assert groups==fold['heldout_groups'];seen.extend(groups)
   assert not set(groups)&set(fold['discovery_groups'])
   locked=fold['fit']['selected_start'];mapping=fold['fit']['starts'][locked]['mapping']
   bygroup=C.defaultdict(list)
   for r in test:bygroup[r['group']].extend(''.join(mapping[c] for c in w) for w in r['words'])
   group_pairs={g:pair(ws,fold['per_group'][g]) for g,ws in sorted(bygroup.items())}
   ws=[w for words in bygroup.values() for w in words]
   baseline=measurement(ws,models,vocab);close(baseline['scores'],fold['scores'])
   p=pair(ws,baseline)
   assert len(ws)==fold['heldout_tokens']
   folds.append(dict(fold=no,locked_selected_start=locked,mapping_sha256=hashlib.sha256(enc(mapping).encode()).hexdigest(),heldout_groups=groups,discovery_groups=fold['discovery_groups'],per_group=group_pairs,**p))
   merged_for_gate.append(dict(per_group={g:p['merged'] for g,p in group_pairs.items()}))
  assert len(seen)==len(set(seen))==99
  assert sum(f['original']['statistics']['tokens'] for f in folds)==34355
  aggregate={}
  for norm in ['original','merged']:
   stats=[f[norm] for f in folds];nt=sum(s['statistics']['tokens'] for s in stats)
   aggregate[norm]=dict(lexical_token_coverage=sum(s['statistics']['tokens']*s['statistics']['lexical_token_coverage'] for s in stats)/nt,loss={k:sum(s['scores'][k]['events']*s['scores'][k]['bits_per_event'] for s in stats)/sum(s['scores'][k]['events'] for s in stats) for k in models})
  aggregate['delta']=dict(lexical_token_coverage=aggregate['merged']['lexical_token_coverage']-aggregate['original']['lexical_token_coverage'],loss={k:aggregate['merged']['loss'][k]-aggregate['original']['loss'][k] for k in models})
  experiments[mode]=dict(folds=folds,aggregate=aggregate,reference_proxy_ranges=dict(original=e['reference_proxy_gate'],merged=R.reference_gate(merged_for_gate,merged_refs)))
 return dict(policy=POLICY,inputs={str(p.relative_to(ROOT)):sha(p) for p in [OLD/'results.json.gz',OLD/'corpus_words.json.gz',OLD/'resume_state/french_state.pkl.gz',OLD/'resume_state/voynich_segments.pkl.gz',OLD/'run.py']},checks=dict(original_models_exact=True,original_scores_statistics_recovered=True,family_and_folio_splits_preserved=True,deterministic_double_evaluation=True),selection=selection,french_reference_pairs=reference,experiments=experiments)

def report(out):
 lines=['# Conditional post-hoc orthography sensitivity',"\n2026-12-06 — Flo's Lobster. Frozen i,j→i and u,v→u on both French derived scorer/lexicon inputs and decoded held-out outputs. This is conditional, post-hoc sensitivity, not independent evidence.\n",'Exact original forms and references were recovered from saved derived tokens/segments, original models and statistics verified, and the ten existing selected_start keys reused without selection or update. All 173 French families retain their original split/caps; 34,355 held-out P tokens retain 99 whole-folio groups in five folds per representation. No source body reads, fitting, tuning, shuffles, translations, LLM training, commit or push.\n','The 27-outcome alphabet (including boundary), smoothing .1/10/10/10, word resets and fifteen suffix strings remain fixed. Only input letters change; smoothing still reserves probability for j and v. Loss is bits per character/boundary event. Cross-normalization loss deltas concern different collapsed events and do not establish an improved model or decipherment. Coverage means token membership in the discovery-French lexicon, not translation accuracy.\n','| Representation | Fold | Coverage original | Merged | Δ pp | 4-gram original | Merged | Δ bits/event |','|---|---:|---:|---:|---:|---:|---:|---:|']
 for mode,e in out['experiments'].items():
  for f in e['folds']:
   a,b,d=f['original'],f['merged'],f['delta'];lines.append(f"| {mode} | {f['fold']} | {a['statistics']['lexical_token_coverage']:.3%} | {b['statistics']['lexical_token_coverage']:.3%} | {100*d['statistics']['lexical_token_coverage']:+.3f} | {a['scores']['all']['bits_per_event']:.6f} | {b['scores']['all']['bits_per_event']:.6f} | {d['scores']['all']['bits_per_event']:+.6f} |")
  ag=e['aggregate'];lines.append(f"\n{mode} pooled: coverage {ag['original']['lexical_token_coverage']:.3%} → {ag['merged']['lexical_token_coverage']:.3%}; Δ {100*ag['delta']['lexical_token_coverage']:+.3f} pp. Loss Δ {ag['delta']['loss']['all']:+.6f} bits/event.\n")
 lines+=['Fixed suffix/length proxies: every fold and reference text retains identical mean length and length histogram. The fifteen original suffix strings stay fixed, so j→i can create matches for suffixes containing i. Full paired suffix values/deltas per fold/folio/reference text, earlier/later scorer losses, lexical type coverage, and original/merged earlier/later reference ranges are in results.json. Type/hapax counts may change through collapsed word forms. Reference ranges remain descriptive; no new gate or significance test was introduced.\n']
 for mode,e in out['experiments'].items():
  changes={suffix:[f['delta']['statistics']['suffix_rates'][suffix] for f in e['folds']] for suffix in R.ENDINGS}
  for suffix,values in changes.items():
   if any(values):lines.append(f"{mode}, suffix {suffix}: per-fold Δ range {100*min(values):+.4f} to {100*max(values):+.4f} pp.\n")
  for era in ['earlier','later']:
   a=e['reference_proxy_ranges']['original'][era];b=e['reference_proxy_ranges']['merged'][era];lines.append(f"{mode}, {era}: all fixed reference proxy ranges satisfied {a['all_within']} → {b['all_within']}.\n")
 lines+=['The original mapping instability is unaffected by evaluating collapsed letters; this check does not validate a stable one-to-one substitution. Pooling folds remains conditional on their different locked discovery keys. No key is ranked or chosen here.\n','Reproduce: `PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 python3 research/old_french/orthography_sensitivity/check.py --verify`. The script performs two exact evaluations and verifies saved JSON/report bytes; source and artifact hashes are checked as binary streams only. The manifest excludes .git, .venv and environment mount directories. The existing research log is verified as an unchanged prefix, permitting only the separately authorised checkpoint20 append.\n',"Flo's Lobster"]
 return '\n'.join(lines)+'\n'

if __name__=='__main__':
 path=HERE/'results.json'
 manifest=json.loads(path.read_text())['pre_existing_artifacts'] if path.exists() else snapshot()
 # Fail closed if saved inputs cannot reconstruct exact original forms/references.
 checkpoint19_integrity()
 a=evaluate();b=evaluate();assert enc(a)==enc(b),'non-deterministic evaluation'
 for e in a['experiments'].values():
  for f in e['folds']:
   for p in [f,*f['per_group'].values()]:
    for k in ['mean_length','length_distribution']:
     close(p['original']['statistics'][k],p['merged']['statistics'][k])
 for r in a['french_reference_pairs']:
  if r['status']=='scored':
   for k in ['mean_length','length_distribution']:close(r['original']['statistics'][k],r['merged']['statistics'][k])
 intact(manifest)
 a['pre_existing_artifacts']=manifest
 a['source_hashes_verified']=True
 a['checkpoint19_integrity_verified']=True
 a['script_sha256']=sha(Path(__file__))
 raw=enc(a);md=report(a)
 if '--verify' in sys.argv:
  assert path.read_text()==raw and (HERE/'REPORT.md').read_text()==md
  print('PASS: deterministic double evaluation, exact saved JSON/report, source hashes and all pre-existing artifact hashes/log prefix')
 else:
  path.write_text(raw);(HERE/'REPORT.md').write_text(md)
  print('PASS: two deterministic evaluations; original metrics recovered; source/artifact hashes intact')
