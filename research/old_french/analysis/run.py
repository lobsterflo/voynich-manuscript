#!/usr/bin/env python3
"""Frozen classical n-gram/key experiment; no passages emitted. Flo's Lobster."""
import argparse, collections as C, gzip, hashlib, itertools, json, math, platform, random, re, sys
from pathlib import Path
import numpy as np
import numba
from numba import njit
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'research'))
import word_order_test as W
from prepare import sha,dump,packed
B=26; V=27
SEEDS=[1901,1902,1903]
ENDINGS=['s','e','es','ent','ez','ons','ant','ment','tion','ier','er','ir','re','ait','oit']
@njit(cache=False)
def count_stream(stream,v):
 c1=np.zeros(v);c2=np.zeros((v,v));c3=np.zeros((v,v,v));c4=np.zeros((v,v,v,v));b=v-1;a=b;d=b;e=b
 for x in stream:
  c1[x]+=1;c2[e,x]+=1;c3[d,e,x]+=1;c4[a,d,e,x]+=1
  if x==b:a=b;d=b;e=b
  else:a=d;d=e;e=x
 return c1,c2,c3,c4

def lm(words,v=27,alphabet=None):
 if alphabet is None:stream=np.frombuffer(('{'.join(words)+'{').encode('ascii'),dtype=np.uint8).astype(np.int64)-97
 else:
  ix={c:i for i,c in enumerate(alphabet)};stream=np.array([i for w in words for i in [*[ix[c] for c in w],v-1]],dtype=np.int64)
 c1,c2,c3,c4=count_stream(stream,v)
 p1=(c1+.1)/(c1.sum()+.1*v)
 p2=(c2+10*p1)/(c2.sum(axis=1)[:,None]+10)
 p3=(c3+10*p2[None,:,:])/(c3.sum(axis=2)[:,:,None]+10)
 p4=(c4+10*p3[None,:,:,:])/(c4.sum(axis=3)[:,:,:,None]+10)
 return dict(table=-np.log2(p4),trigram=-np.log2(p3),unigram=-np.log2(p1),counts=c1,normalisation_error=max(float(np.abs(p4.sum(axis=3)-1).max()),float(np.abs(p3.sum(axis=2)-1).max())))

def features(words,alphabet):
 ix={c:i for i,c in enumerate(alphabet)};c=C.Counter()
 for w in words:
  seq=(B,B,B)+tuple(ix[x] for x in w)+(B,)
  c.update(zip(seq,seq[1:],seq[2:],seq[3:]))
 pairs=sorted(c);f=np.array(pairs,dtype=np.int64).reshape(-1,4);weights=np.array([c[k] for k in pairs],dtype=np.float64)
 return f,weights

def score(f,weights,key,model):
 q=key[f];n=weights.sum()
 return dict(events=int(n),bits_per_event=float(np.dot(weights,model['table'][q[:,0],q[:,1],q[:,2],q[:,3]])/n),unigram_bits_per_event=float(np.dot(weights,model['unigram'][q[:,3]])/n))

def affected(f):
 flats=[];offset=np.zeros((26,26,2),dtype=np.int64);pos=0
 for a in range(26):
  for b in range(a+1,26):
   ids=np.flatnonzero(((f==a)|(f==b)).any(axis=1));flats.extend(ids);offset[a,b,0]=pos;pos+=len(ids);offset[a,b,1]=pos;offset[b,a]=offset[a,b]
 return np.array(flats,dtype=np.int64),offset
@njit(cache=False)
def value(f,w,key,table):
 out=0.
 for j in range(len(f)):
  x=f[j];out+=w[j]*table[key[x[0]],key[x[1]],key[x[2]],key[x[3]]]
 return out/w.sum()
@njit(cache=False)
def anneal(f,w,key,table,flat,offset,seed):
 np.random.seed(seed);key=key.copy();n=w.sum();cur=value(f,w,key,table);initial=cur;best=cur;bestkey=key.copy();accepted=0
 for step in range(30000):
  a=np.random.randint(26);b=np.random.randint(25)
  if b>=a:b+=1
  start,end=offset[a,b];old=0.
  for j in range(start,end):
   k=flat[j];x=f[k];old+=w[k]*table[key[x[0]],key[x[1]],key[x[2]],key[x[3]]]
  key[a],key[b]=key[b],key[a];new=0.
  for j in range(start,end):
   k=flat[j];x=f[k];new+=w[k]*table[key[x[0]],key[x[1]],key[x[2]],key[x[3]]]
  delta=(new-old)/n
  temp=.03*math.exp(math.log(.00005/.03)*min(step,19999)/19999) if step<20000 else 0.
  if delta<=0 or (temp>0 and np.random.random()<math.exp(-delta/temp)):
   cur+=delta;accepted+=1
   if cur<best-1e-12:best=cur;bestkey=key.copy()
  else:key[a],key[b]=key[b],key[a]
 return bestkey,initial,best,accepted

def fit(words,alphabet,model,testsets):
 f,w=features(words,alphabet);flat,offset=affected(f)
 counts=C.Counter(x for word in words for x in word);sr=sorted(range(len(alphabet)),key=lambda i:(-counts[alphabet[i]],i));tr=sorted(range(26),key=lambda i:(-model['counts'][i],i));base=np.empty(27,dtype=np.int64)
 for i,j in zip(sr,tr):base[i]=j
 for i,j in zip(range(len(alphabet),26),tr[len(alphabet):]):base[i]=j
 base[26]=26;starts=[]
 tf={k:features(v,alphabet) for k,v in testsets.items()}
 for j,seed in enumerate(SEEDS):
  initial=base.copy();rng=random.Random(seed)
  if j==1:
   for _ in range(8):a,b=rng.sample(range(26),2);initial[a],initial[b]=initial[b],initial[a]
  elif j==2:
   perm=list(range(26));rng.shuffle(perm);initial[:26]=perm
  key,initialscore,best,acc=anneal(f,w,initial,model['table'],flat,offset,seed)
  direct=score(f,w,key,model);assert abs(direct['bits_per_event']-best)<1e-7
  starts.append(dict(seed=seed,key=key.tolist(),mapping={c:chr(97+int(key[i])) for i,c in enumerate(alphabet)},discovery=direct,initial_bits_per_event=initialscore,accepted_proposals=acc,test={k:score(ff,ww,key,model) for k,(ff,ww) in tf.items()}))
 winner=min(range(3),key=lambda j:starts[j]['discovery']['bits_per_event']);bestkey=np.array(starts[winner]['key'],dtype=np.int64)
 agreement=[]
 for i,j in itertools.combinations(range(3),2):
  den=sum(counts.values());same=sum(n for c,n in counts.items() if starts[i]['mapping'][c]==starts[j]['mapping'][c]);agreement.append(same/den)
 return dict(selected_start=winner,starts=starts,within_start_weighted_agreement=agreement),bestkey

def stat(words,vocab):
 c=C.Counter(words);n=len(words);counts=C.Counter(map(len,words));return dict(tokens=n,types=len(c),hapax_types=sum(v==1 for v in c.values()),type_token_ratio=len(c)/n,hapax_token_rate=sum(v==1 for v in c.values())/n,mean_length=sum(k*v for k,v in counts.items())/n,length_distribution={str(k):v/n for k,v in sorted(counts.items())},lexical_token_coverage=sum(v for w,v in c.items() if w in vocab)/n,lexical_type_coverage=sum(w in vocab for w in c)/len(c),suffix_rates={e:sum(v for w,v in c.items() if w.endswith(e))/n for e in ENDINGS})

def mapped(words,alphabet,key):
 mp={s:chr(97+int(key[i])) for i,s in enumerate(alphabet)};return [''.join(mp[c] for c in w) for w in words]

def shuffled(words,seed,kind):
 rng=random.Random(seed);out=[];changed=0
 for w in words:
  x=list(w)
  if kind=='full':rng.shuffle(x)
  else:
   mid=x[1:-1];rng.shuffle(mid);x=x[:1]+mid+x[-1:] if len(x)>1 else x
  out.append(tuple(x));changed+=tuple(x)!=tuple(w)
 assert C.Counter(c for w in words for c in w)==C.Counter(c for w in out for c in w)
 assert list(map(len,words))==list(map(len,out))
 if kind=='interior':assert all((a[0],a[-1])==(b[0],b[-1]) for a,b in zip(words,out))
 return out,changed/max(1,len(words))

def french_data():
 audit=json.loads((HERE/'corpus_audit.json').read_text());bodies=json.loads(gzip.decompress((HERE/'corpus_words.json.gz').read_bytes()));remaining=C.Counter();selected={}
 for row in sorted(audit['files'],key=lambda x:x['id']):
  g=row['group'];n=max(0,30000-remaining[g]);ws=bodies[row['id']][:n];remaining[g]+=len(ws)
  selected[row['id']]=ws
 train=[w for r in audit['files'] if r['fold']!=0 for w in selected[r['id']]];vocab=set(train)
 early=[w for r in audit['files'] if r['fold']!=0 and r['metadata']['siècle'] not in ['14','15'] for w in selected[r['id']]]
 late=[w for r in audit['files'] if r['fold']!=0 and r['metadata']['siècle'] in ['14','15'] for w in selected[r['id']]]
 models={k:lm(ws) for k,ws in [('all',train),('earlier',early),('later',late)]};refs=[]
 for r in audit['files']:
  if r['fold']!=0:continue
  ws=selected[r['id']]
  if not ws:refs.append(dict(id=r['id'],group=r['group'],metadata=r['metadata'],status='zero tokens after family cap'));continue
  f,w=features(ws,list('abcdefghijklmnopqrstuvwxyz'));key=np.arange(27,dtype=np.int64)
  refs.append(dict(id=r['id'],group=r['group'],metadata=r['metadata'],status='scored',score={k:score(f,w,key,m) for k,m in models.items()},statistics=stat(ws,vocab)))
 positive_rows={0:C.defaultdict(list),1:C.defaultdict(list)};positivegroups={0:set(),1:set()}
 for r in sorted(audit['files'],key=lambda x:x['id']):
  if r['fold']!=0:continue
  split=int(hashlib.sha256(('positive19|'+r['group']).encode()).hexdigest(),16)%2
  positive_rows[split][r['group']].extend(selected[r['id']]);positivegroups[split].add(r['group'])
 assert not positivegroups[0]&positivegroups[1]
 positive={}
 for split,budget in [(0,25000),(1,10000)]:
  its=[iter(ws) for g,ws in sorted(positive_rows[split].items()) if ws];pool=[]
  while its and len(pool)<budget:
   active=[]
   for it in its:
    try:pool.append(next(it));active.append(it)
    except StopIteration:pass
    if len(pool)>=budget:break
   its=active
  positive[split]=pool
 return audit,models,vocab,refs,positive,positivegroups,dict(training_tokens=len(train),earlier_training_tokens=len(early),later_training_tokens=len(late),training_groups=len({r['group'] for r in audit['files'] if r['fold']!=0}),heldout_groups=len({r['group'] for r in audit['files'] if r['fold']==0}),capped_tokens_by_file={k:len(v) for k,v in selected.items()},training_vocabulary_types=len(vocab))

def positive_controls(model,positive,groups,vocab):
 out=[];alphabet=list('abcdefghijklmnopqrstuvwxyz');disc=positive[0][:25000];test=positive[1][:10000]
 for trial in range(5):
  rng=random.Random(1910+trial);enc=list(alphabet);rng.shuffle(enc);cipher=dict(zip(alphabet,enc));truth={v:k for k,v in cipher.items()}
  d=[tuple(cipher[c] for c in w) for w in disc];t=[tuple(cipher[c] for c in w) for w in test]
  assert all(''.join(truth[c] for c in w)==x for w,x in zip(t,test))
  fitresult,key=fit(d,alphabet,model,{'heldout':t});decoded=mapped(t,alphabet,key);chars=sum(map(len,test));recovered=sum(a==b for x,y in zip(decoded,test) for a,b in zip(x,y))
  out.append(dict(trial=trial,encryption_seed=1910+trial,discovery_tokens=len(d),test_tokens=len(t),discovery_source_groups=sorted(groups[0]),validation_source_groups=sorted(groups[1]),fit=fitresult,truth_mapping=truth,letter_accuracy=sum(chr(97+int(key[i]))==truth[c] for i,c in enumerate(alphabet))/26,heldout_character_accuracy=recovered/chars,heldout_exact_word_accuracy=sum(x==y for x,y in zip(decoded,test))/len(test),pass_character_threshold=recovered/chars>=.95,statistics=stat(decoded,vocab)))
  print('positive control',trial,'complete',flush=True)
 return out

def get_voynich(mode):
 rows,audit=W.load('eva');out=[]
 for r in rows:
  if r['family']!='P':continue
  ws=[]
  for w in r['words']:
   if w is None:continue
   ws.append(tuple(w) if mode=='eva' else tuple(re.findall(r'ch|sh|.',''.join(w))))
  out.append(dict(group=r['group'],page=r['page'],fold=r['fold'],words=ws))
 return out,audit

def native_scores(train,test,alphabet):
 m=lm(train,len(alphabet)+1,alphabet);ix={c:i for i,c in enumerate(alphabet)};b=len(alphabet);losses=[0.,0.];n=0
 for w in test:
  a=d=e=b
  for x in [*[ix[c] for c in w],b]:
   losses[0]+=m['unigram'][x];losses[1]+=m['trigram'][d,e,x];n+=1;a,d,e=d,e,x
 return dict(events=n,unigram_bits_per_event=losses[0]/n,trigram_bits_per_event=losses[1]/n)

def pergroup(rows,alphabet,key,models,vocab):
 groups=C.defaultdict(list)
 for r in rows:groups[r['group']].extend(r['words'])
 out={}
 for g,ws in sorted(groups.items()):
  f,w=features(ws,alphabet);out[g]=dict(scores={k:score(f,w,key,m) for k,m in models.items()},statistics=stat(mapped(ws,alphabet,key),vocab))
 return out

def bootstrap_delta(folds,kind):
 # Actual minus mean independently-refitted decoy, lower is better.
 pairs=[]
 for fold in folds:
  for g,a in fold['per_group'].items():
   n=a['scores']['all']['events'];v=a['scores']['all']['bits_per_event'];cs=[c['per_group'][g]['scores']['all']['bits_per_event'] for c in fold['controls'] if c['kind']==kind]
   pairs.append((n,v-sum(cs)/len(cs)))
 rng=random.Random(1919);vals=[]
 for _ in range(1000):
  xs=rng.choices(pairs,k=len(pairs));vals.append(sum(n*d for n,d in xs)/sum(n for n,d in xs))
 vals.sort();return dict(estimate=sum(n*d for n,d in pairs)/sum(n for n,d in pairs),ci95=[vals[25],vals[975]],groups=len(pairs),bootstrap_draws=1000)

def agreement(folds,rows,alphabet):
 counts=C.Counter(c for r in rows for w in r['words'] for c in w);out=[]
 for a,b in itertools.combinations(range(5),2):
  x=folds[a]['fit']['starts'][folds[a]['fit']['selected_start']]['mapping'];y=folds[b]['fit']['starts'][folds[b]['fit']['selected_start']]['mapping'];out.append(dict(folds=[a,b],character_weighted_agreement=sum(n for c,n in counts.items() if x[c]==y[c])/sum(counts.values()),unweighted_agreement=sum(x[c]==y[c] for c in alphabet)/len(alphabet)))
 return out

def reference_gate(folds,refs):
 # Pool disjoint heldout folios. Compare fixed, declared proxies only.
 ms=[v['statistics'] for f in folds for v in f['per_group'].values()];n=sum(s['tokens'] for s in ms)
 actual={k:sum(s['tokens']*s[k] for s in ms)/n for k in ['mean_length','lexical_token_coverage']}
 actual.update({'suffix_'+e:sum(s['tokens']*s['suffix_rates'][e] for s in ms)/n for e in ENDINGS})
 out={}
 for name,late in [('earlier',False),('later',True)]:
  rs=[r['statistics'] for r in refs if r['status']=='scored' and (r['metadata']['siècle'] in ['14','15'])==late]
  ranges={}
  for k,v in actual.items():
   xs=[s['suffix_rates'][k[7:]] if k.startswith('suffix_') else s[k] for s in rs];lo,hi=min(xs),max(xs);ranges[k]=dict(actual=v,reference_min=lo,reference_max=hi,within=lo<=v<=hi)
  out[name]=dict(texts=len(rs),metrics=ranges,all_within=all(x['within'] for x in ranges.values()))
 return out

def experiment(mode,models,vocab,refs):
 rows,audit=get_voynich(mode);alphabet=sorted({c for r in rows for w in r['words'] for c in w});assert len(alphabet)<=26;folds=[]
 for fold in range(5):
  tr=[r for r in rows if r['fold']!=fold];te=[r for r in rows if r['fold']==fold];train=[w for r in tr for w in r['words']];test=[w for r in te for w in r['words']]
  assert not {r['group'] for r in tr}&{r['group'] for r in te}
  fr,key=fit(train,alphabet,models['all'],{'heldout':test});f,w=features(test,alphabet);actual=score(f,w,key,models['all']);pg=pergroup(te,alphabet,key,models,vocab)
  identity=score(f,w,np.array([ord(c)-97 for c in alphabet]+list(range(len(alphabet),26))+[26],dtype=np.int64),models['all']) if mode=='eva' else None
  discovery_alphabet=set(x for ww in train for x in ww)
  result=dict(fold=fold,discovery_tokens=len(train),heldout_tokens=len(test),discovery_groups=sorted({r['group'] for r in tr}),heldout_groups=sorted({r['group'] for r in te}),heldout_absent_discovery_symbols=sum(c not in discovery_alphabet for word in test for c in word),fit=fr,scores={k:score(f,w,key,m) for k,m in models.items()},identity=identity,native=native_scores(train,test,alphabet),per_group=pg,controls=[])
  for kind in ['full','interior']:
   for rep in range(9):
    ds,dc=shuffled(train,190000+fold*1000+rep*10+(kind=='interior'),kind);ts,tc=shuffled(test,290000+fold*1000+rep*10+(kind=='interior'),kind)
    cr,ck=fit(ds,alphabet,models['all'],{'heldout':ts});cf,cw=features(ts,alphabet)
    lens=[len(r['words']) for r in te];start=0;trs=[]
    for r,n in zip(te,lens):trs.append(dict(r,words=ts[start:start+n]));start+=n
    result['controls'].append(dict(kind=kind,replicate=rep,discovery_changed_token_fraction=dc,heldout_changed_token_fraction=tc,fit=cr,locked_actual_key_score=score(cf,cw,key,models['all']),per_group=pergroup(trs,alphabet,ck,{'all':models['all']},vocab)))
   print(mode,'fold',fold,kind,'controls complete',flush=True)
  result['beats_all_18_refit_controls']=all(actual['bits_per_event']<c['fit']['starts'][c['fit']['selected_start']]['test']['heldout']['bits_per_event'] for c in result['controls']);folds.append(result)
 stability=agreement(folds,rows,alphabet);gate=reference_gate(folds,refs)
 return dict(alphabet=alphabet,parser_audit=audit,folds=folds,paired_folio_intervals={k:bootstrap_delta(folds,k) for k in ['full','interior']},between_fold_mapping_agreement=stability,reference_proxy_gate=gate,key_stability_pass=all(x['character_weighted_agreement']>=.9 for x in stability) and all(x>=.9 for f in folds for x in f['fit']['within_start_weighted_agreement']))

def main():
 p=argparse.ArgumentParser();p.add_argument('--output-dir',type=Path,default=HERE);args=p.parse_args();args.output_dir.mkdir(parents=True,exist_ok=True)
 frozen=json.loads((HERE/'freeze.json').read_text())
 for name,digest in frozen['files'].items():assert sha(HERE/name)==digest
 before=W.integrity();audit,models,vocab,refs,positive,groups,selection=french_data();print('French scorers and held-out reference summaries complete',flush=True)
 out=dict(authorship="Flo's Lobster",date='2026-12-06',protocol_sha256=sha(HERE/'PROTOCOL.md'),freeze_sha256=sha(HERE/'freeze.json'),versions=dict(python=platform.python_version(),numpy=np.__version__,numba=numba.__version__),corpus_audit_sha256=sha(HERE/'corpus_audit.json'),corpus_selection=selection,model_probability_max_errors={k:m['normalisation_error'] for k,m in models.items()},source_integrity=before,french_heldout_texts=refs)
 out['positive_controls']=positive_controls(models['all'],positive,groups,vocab);out['experiments']={}
 for mode in ['eva','ch_sh']:
  out['experiments'][mode]=experiment(mode,models,vocab,refs)
  packed(args.output_dir/'results.partial.json.gz',out)
 for mode,r in out['experiments'].items():
  clauses=dict(positive_calibration=all(x['pass_character_threshold'] for x in out['positive_controls']),all_folds_beat_all_controls=all(f['beats_all_18_refit_controls'] for f in r['folds']),both_paired_intervals_negative=all(x['ci95'][1]<0 for x in r['paired_folio_intervals'].values()),mapping_stability=r['key_stability_pass'],earlier_and_later_proxy_ranges=all(x['all_within'] for x in r['reference_proxy_gate'].values()))
  r['interest_clauses']=clauses;r['all_interest_clauses_pass']=all(clauses.values())
 assert W.integrity()==before;packed(args.output_dir/'results.json.gz',out);print('Completed; aggregate results saved.',flush=True)
if __name__=='__main__':main()
