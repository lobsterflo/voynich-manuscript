#!/usr/bin/env python3
"""Exact computational optimisation and incremental recovery. Flo's Lobster."""
import argparse,collections as C,gzip,hashlib,itertools,json,math,os,pickle,platform,random,re,sys,time
from pathlib import Path
# Avoid threaded BLAS overhead on tiny score reductions; preserve np.dot itself.
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np
import numba
from numba import njit
import run as R
from prepare import sha,dump,packed
HERE=Path(__file__).resolve().parent
ORIGINAL_FIT=R.fit
ORIGINAL_ANNEAL=R.anneal
@njit(cache=False)
def coefficients(f,flat,offset):
 out=np.zeros(len(flat),dtype=np.int64);radix=np.array([19683,729,27,1],dtype=np.int64)
 for a in range(26):
  for b in range(a+1,26):
   start,end=offset[a,b]
   for j in range(start,end):
    k=flat[j];v=0
    for p in range(4):
     if f[k,p]==a:v+=radix[p]
     elif f[k,p]==b:v-=radix[p]
    out[j]=v
 return out
@njit(cache=False)
def cached_anneal(f,w,key,table,flat,offset,coef,seed):
 np.random.seed(seed);key=key.copy();n=w.sum();cur=R.value(f,w,key,table);initial=cur;best=cur;bestkey=key.copy();accepted=0
 t=table.reshape(-1);indices=np.empty(len(f),dtype=np.int64);costs=np.empty(len(f));new_indices=np.empty(len(f),dtype=np.int64);new_costs=np.empty(len(f))
 for k in range(len(f)):
  x=f[k];idx=((key[x[0]]*27+key[x[1]])*27+key[x[2]])*27+key[x[3]];indices[k]=idx;costs[k]=w[k]*t[idx]
 for step in range(30000):
  a=np.random.randint(26);b=np.random.randint(25)
  if b>=a:b+=1
  start,end=offset[a,b];old=0.;new=0.;diff=key[b]-key[a]
  # coefficients were stored for sorted source-symbol pairs.
  if a>b:diff=-diff
  for j in range(start,end):
   k=flat[j];idx=indices[k]+diff*coef[j];new_indices[j-start]=idx;v=w[k]*t[idx];new_costs[j-start]=v;old+=costs[k];new+=v
  key[a],key[b]=key[b],key[a];delta=(new-old)/n
  temp=.03*math.exp(math.log(.00005/.03)*min(step,19999)/19999) if step<20000 else 0.
  if delta<=0 or (temp>0 and np.random.random()<math.exp(-delta/temp)):
   for j in range(start,end):k=flat[j];indices[k]=new_indices[j-start];costs[k]=new_costs[j-start]
   cur+=delta;accepted+=1
   if cur<best-1e-12:best=cur;bestkey=key.copy()
  else:key[a],key[b]=key[b],key[a]
 return bestkey,initial,best,accepted

def atomic_json(p,x):
 tmp=p.with_suffix(p.suffix+'.tmp');dump(tmp,x);tmp.replace(p)
def atomic_pickle(p,x):
 tmp=p.with_suffix(p.suffix+'.tmp')
 with gzip.open(tmp,'wb') as f:pickle.dump(x,f,protocol=5)
 tmp.replace(p)
def load_pickle(p):
 with gzip.open(p,'rb') as f:return pickle.load(f)
def digest_arrays(*xs):
 h=hashlib.sha256()
 for x in xs:
  if isinstance(x,np.ndarray):h.update(str(x.shape).encode());h.update(str(x.dtype).encode());h.update(x.tobytes())
  else:h.update(json.dumps(x,sort_keys=True,separators=(',',':')).encode())
 return h.hexdigest()

def equivalence():
 # No corpus input: exact full-budget trajectories on deterministic synthetic words.
 rng=random.Random(1930);words=[''.join(rng.choices('abcdefghijklmnopqrstuvwxzy',k=rng.randrange(1,13))) for _ in range(1500)]
 m=R.lm(words);tests=[]
 for alphabet in [list('abcdefghijklmnopqrstuvwxyz'),list('abcdefgh')]:
  ws=[tuple(w) for w in words] if len(alphabet)==26 else [tuple(c for c in w if c in alphabet) for w in words];ws=[w for w in ws if w];f,w=R.features(ws,alphabet);flat,off=R.affected(f);co=coefficients(f,flat,off)
  for seed in R.SEEDS:
   key=np.arange(27,dtype=np.int64);rng.shuffle(key[:26]);a=ORIGINAL_ANNEAL(f,w,key,m['table'],flat,off,seed);b=cached_anneal(f,w,key,m['table'],flat,off,co,seed)
   assert np.array_equal(a[0],b[0]) and a[1:]==b[1:],(len(alphabet),seed)
   tests.append(dict(alphabet_size=len(alphabet),seed=seed,identical_key_initial_best_and_accept_count=True))
 return tests

class FitCache:
 def __init__(self,path):self.path=path;path.mkdir(parents=True,exist_ok=True);self.new=0;self.reused=0
 def __call__(self,words,alphabet,model,testsets):
  f,w=R.features(words,alphabet);tf={k:R.features(v,alphabet) for k,v in testsets.items()};sig=digest_arrays(f,w,alphabet,model['table'],model['counts'],*[z for k,(ff,ww) in sorted(tf.items()) for z in [k,ff,ww]])
  final=self.path/(sig+'.json')
  if final.exists():
   saved=json.loads(final.read_text());self.reused+=1;return saved,np.array(saved['starts'][saved['selected_start']]['key'],dtype=np.int64)
  flat,offset=R.affected(f);co=coefficients(f,flat,offset);counts=C.Counter(x for word in words for x in word);sr=sorted(range(len(alphabet)),key=lambda i:(-counts[alphabet[i]],i));tr=sorted(range(26),key=lambda i:(-model['counts'][i],i));base=np.empty(27,dtype=np.int64)
  for i,j in zip(sr,tr):base[i]=j
  for i,j in zip(range(len(alphabet),26),tr[len(alphabet):]):base[i]=j
  base[26]=26;starts=[]
  for j,seed in enumerate(R.SEEDS):
   cp=self.path/(sig+'.seed'+str(seed)+'.json')
   if cp.exists():starts.append(json.loads(cp.read_text()));continue
   initial=base.copy();rng=random.Random(seed)
   if j==1:
    for _ in range(8):a,b=rng.sample(range(26),2);initial[a],initial[b]=initial[b],initial[a]
   elif j==2:
    perm=list(range(26));rng.shuffle(perm);initial[:26]=perm
   key,initialscore,best,acc=cached_anneal(f,w,initial,model['table'],flat,offset,co,seed);direct=R.score(f,w,key,model);assert abs(direct['bits_per_event']-best)<1e-7
   result=dict(seed=seed,key=key.tolist(),mapping={c:chr(97+int(key[i])) for i,c in enumerate(alphabet)},discovery=direct,initial_bits_per_event=initialscore,accepted_proposals=acc,test={k:R.score(ff,ww,key,model) for k,(ff,ww) in tf.items()});atomic_json(cp,result);starts.append(result)
  winner=min(range(3),key=lambda j:starts[j]['discovery']['bits_per_event']);agreement=[]
  for i,j in itertools.combinations(range(3),2):agreement.append(sum(n for c,n in counts.items() if starts[i]['mapping'][c]==starts[j]['mapping'][c])/sum(counts.values()))
  out=dict(selected_start=winner,starts=starts,within_start_weighted_agreement=agreement);atomic_json(final,out);self.new+=1
  # Progress does not expose likelihoods, mappings or text.
  print('Incremental fit saved;',self.new,'new,',self.reused,'reused in this process.',flush=True)
  return out,np.array(starts[winner]['key'],dtype=np.int64)

def saved_voynich_rows():
 # Use only already parsed segments, never the saved raw body or original transcription.
 import csv
 meta={r['page']:r for r in __import__('csv').DictReader((R.ROOT/'research/metadata_audit/faces.csv').open())};parent={}
 def find(x):
  parent.setdefault(x,x)
  if parent[x]!=x:parent[x]=find(parent[x])
  return parent[x]
 for r in meta.values():
  fs=re.findall(r'f(\d+)',r['physical_folios'])
  for f in fs:parent[find(f)]=find(fs[0])
 groups=C.defaultdict(list)
 for f in list(parent):groups[find(f)].append(f)
 names={f:','.join(sorted(fs,key=int)) for fs in groups.values() for f in fs};rows=[];excluded=C.Counter();slots=C.Counter();folds={}
 for line in (R.ROOT/'research/results/H_records.jsonl').open():
  r=json.loads(line);family=r['kind'][0]
  if family not in 'PL':excluded[family]+=1;continue
  fs=re.findall(r'f(\d+)',meta[r['page']]['physical_folios']);g=names[fs[0]];assert all(names[f]==g for f in fs);fold=int(hashlib.sha256(g.encode()).hexdigest(),16)%5;folds[r['page']]=dict(group=g,fold=fold,quire=meta[r['page']]['quire'])
  for seg in r['segments']:
   if not seg:continue
   ws=[None if w is None else tuple(w) for w in seg];rows.append(dict(page=r['page'],group=g,fold=fold,kind=r['kind'],marker=r['marker'],family=family,words=ws));slots[family+'_certain']+=sum(w is not None for w in ws);slots[family+'_uncertain']+=sum(w is None for w in ws)
 audit=dict(excluded_records=excluded,slots=slots,folds=folds);assert slots['P_certain']==34355 and slots['P_uncertain']==137
 return rows,audit

def voynich_from_cache(state,mode):
 rows,audit=state;out=[]
 for r in rows:
  if r['family']!='P':continue
  ws=[tuple(w) if mode=='eva' else tuple(re.findall('ch|sh|.',''.join(w))) for w in r['words'] if w is not None];out.append(dict(group=r['group'],page=r['page'],fold=r['fold'],words=ws))
 return out,audit

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output-dir',type=Path,default=HERE);ap.add_argument('--equivalence-only',action='store_true');args=ap.parse_args()
 if args.equivalence_only:
  checks=equivalence();atomic_json(HERE/'optimizer_equivalence.json',dict(authorship="Flo's Lobster",checks=checks,passed=True,method='Six complete30000-proposal trajectory comparisons, original versus lookup cache; synthetic input only.'));print('Exact optimiser equivalence passed on six complete searches.');return
 args.output_dir.mkdir(parents=True,exist_ok=True)
 if (args.output_dir/'results.json.gz').exists():print('Complete results already exist; no duplicate run.');return
 for name,digest in json.loads((HERE/'freeze.json').read_text())['files'].items():assert sha(HERE/name)==digest,name
 sf=json.loads((HERE/'resume_freeze.json').read_text())
 for name,digest in sf['files'].items():assert sha(HERE/name)==digest,name
 assert json.loads((HERE/'optimizer_equivalence.json').read_text())['passed']
 before=R.W.integrity();state_dir=HERE/'resume_state';state_dir.mkdir(exist_ok=True)
 fp=state_dir/'french_state.pkl.gz'
 if fp.exists():french=load_pickle(fp)
 else:french=R.french_data();atomic_pickle(fp,french)
 vp=state_dir/'voynich_segments.pkl.gz'
 if vp.exists():vstate=load_pickle(vp)
 else:vstate=saved_voynich_rows();atomic_pickle(vp,vstate)
 R.get_voynich=lambda mode:voynich_from_cache(vstate,mode)
 audit,models,vocab,refs,positive,groups,selection=french;cache=FitCache(args.output_dir/'fit_checkpoints');R.fit=cache
 context=dict(authorship="Flo's Lobster",date='2026-12-06',protocol_sha256=sha(HERE/'PROTOCOL.md'),freeze_sha256=sha(HERE/'freeze.json'),versions=dict(python=platform.python_version(),numpy=np.__version__,numba=numba.__version__),corpus_audit_sha256=sha(HERE/'corpus_audit.json'),corpus_selection=selection,model_probability_max_errors={k:m['normalisation_error'] for k,m in models.items()},source_integrity=before,french_heldout_texts=refs)
 out=dict(context);pc=args.output_dir/'positive_controls.json'
 if pc.exists():out['positive_controls']=json.loads(pc.read_text())
 else:out['positive_controls']=R.positive_controls(models['all'],positive,groups,vocab);atomic_json(pc,out['positive_controls'])
 out['experiments']={}
 for mode in ['eva','ch_sh']:
  path=args.output_dir/('experiment_'+mode+'.json.gz')
  if path.exists():out['experiments'][mode]=json.loads(gzip.decompress(path.read_bytes()))
  else:out['experiments'][mode]=R.experiment(mode,models,vocab,refs);packed(path,out['experiments'][mode])
  packed(args.output_dir/'results.partial.json.gz',out)
 for mode,r in out['experiments'].items():
  clauses=dict(positive_calibration=all(x['pass_character_threshold'] for x in out['positive_controls']),all_folds_beat_all_controls=all(f['beats_all_18_refit_controls'] for f in r['folds']),both_paired_intervals_negative=all(x['ci95'][1]<0 for x in r['paired_folio_intervals'].values()),mapping_stability=r['key_stability_pass'],earlier_and_later_proxy_ranges=all(x['all_within'] for x in r['reference_proxy_gate'].values()));r['interest_clauses']=clauses;r['all_interest_clauses_pass']=all(clauses.values())
 assert R.W.integrity()==before;packed(args.output_dir/'results.json.gz',out);print('Complete frozen-design results saved.',flush=True)
if __name__=='__main__':main()
