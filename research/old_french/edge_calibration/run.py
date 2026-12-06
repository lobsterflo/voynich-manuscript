#!/usr/bin/env python3
"""Frozen aggregate edge calibration. Flo's Lobster."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import collections as C, gzip, hashlib, importlib.util, json, pickle, re
import numpy as np
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]; OLD=HERE.parent/'analysis'
SEED=21061408; REPS=19; BOOTS=2000
spec=importlib.util.spec_from_file_location('edge',ROOT/'research/edge_language_controls/run.py'); E=importlib.util.module_from_spec(spec);spec.loader.exec_module(E)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''): h.update(b)
 return h.hexdigest()
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
def snapshot():
 return {str(p.relative_to(ROOT)):sha(p) for base in ['research','resources'] for p in sorted((ROOT/base).rglob('*')) if p.is_file() and HERE not in p.parents and '__pycache__' not in p.parts}
def loadsets():
 audit=json.loads((OLD/'corpus_audit.json').read_text()); words=json.loads(gzip.decompress((OLD/'corpus_words.json.gz').read_bytes())); french=[]; omitted=[]
 assert set(words)=={r['id'] for r in audit['files']}
 for r in sorted(audit['files'],key=lambda r:r['id']):
  assert len(words[r['id']])==r['tokens']
  if r['excluded_unsupported_words']:omitted.append({k:r[k] for k in ['id','tokens','excluded_unsupported_words']});continue
  french.append(dict(id=r['id'],group=r['group'],unit=r['id'],fold=r['fold'],metadata={k:r['metadata'].get(k,'unknown') for k in ['siècle','genre','forme']},words=words[r['id']]))
 del words
 rows,audit=pickle.loads(gzip.decompress((OLD/'resume_state/voynich_segments.pkl.gz').read_bytes())); sets={'BFM':french}
 for mode in ['eva','coalesced']:
  sets[mode]=[dict(id=r['group'],group=r['group'],unit=r['group'],fold=r['fold'],metadata={},words=[None if w is None else tuple(w) if mode=='eva' else tuple(re.findall('ch|sh|.',''.join(w))) for w in r['words']]) for r in rows if r['family']=='P']
 return sets,omitted
def prepare(rows):
 alphabet=sorted({c for r in rows for w in r['words'] if w for c in [w[0],w[-1]]}); enc={c:i for i,c in enumerate(alphabet)};K=len(alphabet)+1; out=[]
 for r in rows:
  ws=r['words']; a=np.array([[enc[w[0]],enc[w[-1]]] for w in ws if w is not None],dtype=np.int16).reshape(-1,2)
  reset=[]; prev=False
  for w in ws:
   if w is None:prev=False
   else:reset.append(not prev);prev=True
  out.append({k:v for k,v in r.items() if k!='words'}|dict(a=a,reset=np.array(reset,dtype=bool)))
 return out,K
def tables(rows,K,shuffle_seed=None):
 arrays=[r['a'] for r in rows]
 if shuffle_seed is not None:
  rng=np.random.Generator(np.random.PCG64(shuffle_seed));units=C.defaultdict(list)
  for i,r in enumerate(rows):units[r['unit']].append(i)
  arrays=list(arrays)
  for ids in units.values():
   pool=np.concatenate([arrays[i] for i in ids]);ix=rng.permutation(len(pool)); shuffled=pool[ix]; assert len(np.unique(ix))==len(pool)
   start=0
   for i in ids:n=len(arrays[i]);arrays[i]=shuffled[start:start+n];start+=n
 out={}
 for r,a in zip(rows,arrays):
  key=r['id']; z=out.setdefault(key,dict(group=r['group'],fold=r['fold'],metadata=r['metadata'],table=np.zeros((K+1,K),dtype=np.int64)))
  x=np.empty(len(a),dtype=np.int16);x[0:1]=K;x[1:]=a[:-1,1];x[r['reset']]=K
  z['table']+=np.bincount(x*K+a[:,0],minlength=(K+1)*K).reshape(K+1,K)
 return out
def model(t,K):
 u=t.sum(axis=0).astype(float);active=u>0;active[K-1]=True
 p=(u+.1)/(u.sum()+.1*active.sum());p[~active]=p[K-1]
 n=t[:K].sum(axis=1);q=(t[:K]+20*p)/(n[:,None]+20);q[:,~active]=q[:,K-1,None]
 assert abs(p[active].sum()-1)<1e-12 and np.allclose(q[:,active].sum(axis=1),1)
 return np.log2(np.vstack([q,p]))-np.log2(p)[None,:]
def score(ts,models,K):
 return {k:dict(group=z['group'],fold=z['fold'],metadata=z['metadata'],tokens=int(z['table'].sum()),adjacencies=int(z['table'][:K].sum()),gain_sum=float((z['table']*models[z['fold']]).sum())) for k,z in ts.items()}
def fit(ts,K):
 folds=[sum((z['table'] for z in ts.values() if z['fold']==f),np.zeros((K+1,K),dtype=np.int64)) for f in range(5)];total=sum(folds)
 return [model(total-t,K) for t in folds], [dict(fold=f,train_tokens=int((total-t).sum()),test_tokens=int(t.sum())) for f,t in enumerate(folds)]
def summary(zs):
 n=sum(z['tokens'] for z in zs);a=sum(z['adjacencies'] for z in zs);g=sum(z['gain_sum'] for z in zs)
 return dict(tokens=n,adjacencies=a,resets=n-a,gain=g/n,gain_per_adjacency=g/a if a else None)
def ci(x):return np.quantile(x,[.025,.975],method='inverted_cdf').tolist()
def boot(groups):
 vals=list(groups.values());rng=np.random.Generator(np.random.PCG64(SEED));out=[];delta=[]
 for _ in range(BOOTS):
  zs=[vals[j] for j in rng.integers(len(vals),size=len(vals))];n=sum(z['tokens'] for z in zs);out.append(sum(z['gain_sum'] for z in zs)/n);delta.append(sum(z['gain_sum']-z['refit_sum'] for z in zs)/n)
 return out,dict(draws=BOOTS,clusters=len(vals),gain_ci95=ci(out),real_minus_refit_ci95=ci(delta))
def analyse(rows):
 rows,K=prepare(rows);ts=tables(rows,K);models,folds=fit(ts,K);real=score(ts,models,K)
 for group in {r['group'] for r in rows}:assert len({r['fold'] for r in rows if r['group']==group})==1
 for f in range(5):
  tr=sum((z['table'] for z in ts.values() if z['fold']!=f),np.zeros((K+1,K),dtype=np.int64));u=tr.sum(axis=0);active=u>0;active[K-1]=True;p=(u+.1)/(u.sum()+.1*active.sum());p[~active]=p[K-1]
  folds[f]['train_adjacencies']=int(tr[:K].sum())
  for k,z in ts.items():
   if z['fold']!=f:continue
   base=float(-(z['table'].sum(axis=0)*np.log2(p)).sum());real[k].update(baseline_loss_sum=base,context_loss_sum=base-real[k]['gain_sum'],oov_initials=int(z['table'][:,~active].sum()))
 controls={'frozen':[],'refit':[]};means={k:0. for k in real}
 # Bijective relabelling verification includes reset row and fixed UNK.
 perm=np.arange(K)[::-1];perm[[0,K-1]]=perm[[K-1,0]];tx=np.arange(K+1);tx[:K]=perm
 for f,m in enumerate(models):
  tr=sum((z['table'] for z in ts.values() if z['fold']!=f),np.zeros((K+1,K),dtype=np.int64));assert np.allclose(model(tr[np.ix_(tx,perm)],K),m[np.ix_(tx,perm)],atol=1e-12)
 for rep in range(REPS):
  sh=tables(rows,K,SEED+rep);sm,_=fit(sh,K)
  for kind,ms in [('frozen',models),('refit',sm)]:
   sc=score(sh,ms,K);controls[kind].append(summary(list(sc.values())))
   for k,z in sc.items():
    assert z['tokens']==real[k]['tokens'] and z['adjacencies']==real[k]['adjacencies']
    if kind=='refit':means[k]+=z['gain_sum']/REPS
 groups={}
 for k,z in real.items():
  z['refit_sum']=means[k];g=groups.setdefault(z['group'],dict(tokens=0,adjacencies=0,gain_sum=0.,refit_sum=0.))
  for f in g:g[f]+=z[f]
 boots,uncertainty=boot(groups)
 strata={}
 for key in ['siècle','genre','forme']:
  labels=sorted({z['metadata'].get(key) for z in real.values()}-{None})
  strata[key]={label:summary([z for z in real.values() if z['metadata'].get(key)==label])|dict(texts=sum(z['metadata'].get(key)==label for z in real.values()),families=len({z['group'] for z in real.values() if z['metadata'].get(key)==label})) for label in labels}
 strata['century_genre_form']={}
 for z in real.values():
  label=' / '.join(z['metadata'].get(k,'unknown') for k in ['siècle','genre','forme']);strata['century_genre_form'].setdefault(label,[]).append(z)
 strata['century_genre_form']={k:summary(v)|dict(texts=len(v),families=len({z['group'] for z in v})) for k,v in strata['century_genre_form'].items()} if real[next(iter(real))]['metadata'] else {}
 observed=summary(list(real.values()));observed.update(baseline_bits_per_token=sum(z['baseline_loss_sum'] for z in real.values())/observed['tokens'],context_bits_per_token=sum(z['context_loss_sum'] for z in real.values())/observed['tokens'],oov_initials=sum(z['oov_initials'] for z in real.values()))
 mean_refit=sum(x['gain'] for x in controls['refit'])/REPS
 return dict(observed=observed,real_minus_refit=observed['gain']-mean_refit,folds=folds,per_text_or_folio=real,per_family_or_folio={k:v|summary([v])|dict(refit_gain=v['refit_sum']/v['tokens']) for k,v in groups.items()},bootstrap=uncertainty,strata=strata,controls=controls),boots
def fixture():
 rows=[dict(id='x',group='x',unit='x',fold=0,metadata={},words=['ab','bc',None,'cc','da'])];m=E.Model(rows);rs,K=prepare(rows);t=tables(rs,K)['x']['table'];g=float((t*model(t,K)).sum());z=m.score(rows)['x'];assert abs(g-(z['baseline']-z['context']))<1e-12
if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=HERE/'results.json');args=ap.parse_args()
 fixture()
 before=snapshot(); sets,omitted=loadsets();out=dict(authorship="Flo's Lobster",date='2026-12-06',protocol_sha256=sha(HERE/'PROTOCOL.md'),script_sha256=sha(Path(__file__)),seed=SEED,permutations=REPS,excluded_texts=omitted,results={});boots={}
 for name,rows in sets.items():out['results'][name],boots[name]=analyse(rows);print(name,'complete',flush=True)
 out['voynich_minus_BFM_ci95']={k:ci(np.array(boots[k])-np.array(boots['BFM'])[np.random.Generator(np.random.PCG64(SEED+1)).permutation(BOOTS)]) for k in ['eva','coalesced']}
 assert snapshot()==before
 out['protected_sha256']=before;dump(args.output,out)
