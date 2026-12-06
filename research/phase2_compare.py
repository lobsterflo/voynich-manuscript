#!/usr/bin/env python3
"""Flo's Lobster — bounded phase2 comparisons; no external model or language-ID API.
python3 research/phase2_compare.py
"""
import collections as C
import difflib
import hashlib
import json
import math
from pathlib import Path
import random
import re
from analyze_structure import clean,good,load,CLUSTERS
from phase2_references import words,romanise
BASE=Path(__file__).resolve().parents[1]/'research/phase2'
ROOT=BASE.parents[1]
SEED=2408;REPS=99
LANGS=['en','de','fi','tr','he','ar','es','ru']
def avg(a):return sum(a)/len(a)
def shuffled_tokens(ws,rng,ends=False):
 out=[]
 for w in ws:
  x=list(w)
  if ends and len(x)>2:
   middle=x[1:-1];rng.shuffle(middle);x=x[:1]+middle+x[-1:]
  elif not ends:rng.shuffle(x)
  out.append(''.join(x))
 return out
class LM:
 def __init__(self,seqs,order=2,alpha=.1,alphabet=None):
  self.order=order;self.alpha=alpha;self.counts=C.defaultdict(C.Counter)
  vocab=set(alphabet or [])|{'$'}
  for s in seqs:
   vocab.update(s)
   full=['^']*order+list(s)+['$']
   for i in range(order,len(full)):self.counts[tuple(full[i-order:i])][full[i]]+=1
  self.V=len(vocab)+1 # one reserved unknown symbol
 def loss(self,seqs):
  loss=total=0
  for s in seqs:
   full=['^']*self.order+list(s)+['$']
   for i in range(self.order,len(full)):
    c=self.counts.get(tuple(full[i-self.order:i]),{})
    loss-=math.log2((c.get(full[i],0)+self.alpha)/(sum(c.values())+self.alpha*self.V));total+=1
  return loss/total

def profile(seqs):
 chars=C.Counter(c for s in seqs for c in s)
 pairs=C.Counter((a,b) for s in seqs for a,b in zip(s,s[1:]))
 first=C.Counter()
 for (a,b),n in pairs.items():first[a]+=n
 n=sum(pairs.values())
 cond=-sum(v/n*math.log2(v/first[a]) for (a,b),v in pairs.items()) if n else 0
 ends=C.Counter(s[-1] for s in seqs if s)
 return dict(type_token_ratio=len({tuple(s) for s in seqs})/len(seqs),mean_length=avg([len(s) for s in seqs]),
             conditional_entropy=cond,adjacent_same_component=sum(v for (a,b),v in pairs.items() if a==b)/n,
             largest_ending_share=max(ends.values())/len(seqs),largest_token_share=max(C.Counter(tuple(s) for s in seqs).values())/len(seqs))
def qdrop(w):return w[1:] if w.startswith('q') and len(w)>1 else w

def main():
 sample=json.loads((BASE/'sample.json').read_text())['samples']
 refs=json.loads((BASE/'references/local_corpus.json').read_text())
 native={};roman={}
 for split,limit in [('train',1000),('test',200)]:
  native[split]={};roman[split]={}
  for lang in LANGS:
   text=[m['text'][lang] for m in refs['messages'] if m['split']==split]
   nw=[w for t in text for w in words(t)]
   rw=[w for t in text for w in re.findall('[a-z]+',romanise(t,lang))]
   assert len(nw)>=limit and len(rw)>=limit,(split,lang,len(nw),len(rw))
   native[split][lang]=nw[:limit];roman[split][lang]=rw[:limit]
 (BASE/'references/equal_samples.json').write_text(json.dumps(dict(authorship="Flo's Lobster",native=native,romanised=roman),ensure_ascii=False)+'\n')
 samples={s['id']:[w for line in s['lines'] for w in line['tokens']] for s in sample}
 alphabet=set('abcdefghijklmnopqrstuvwxyz')
 models={l:LM(roman['train'][l],alphabet=alphabet) for l in LANGS}
 selftest={l:dict(own_loss=models[l].loss(roman['test'][l]),
                  own_lexical_coverage=avg([w in set(roman['train'][l]) for w in roman['test'][l]]),
                  predicted=min(LANGS,key=lambda c:models[c].loss(roman['test'][l]))) for l in LANGS}
 direct=[]
 for s in sample:
  ws=samples[s['id']];entry=dict(id=s['id'],split=s['split'],section=s['section'],layout=s['layout'],tokens=len(ws))
  for name,seq in [('identity',ws),('drop_initial_q',[qdrop(w) for w in ws])]:
   entry[name]={l:dict(loss=models[l].loss(seq),lexical_coverage=avg([w in set(roman['train'][l]) for w in seq])) for l in LANGS}
   entry[name+'_best']=min(LANGS,key=lambda l:entry[name][l]['loss'])
  direct.append(entry)
 v=[w for s in sample if s['split']=='validation' for w in samples[s['id']]]
 observed_best=min(models[l].loss(v) for l in LANGS)
 # One shared shuffled realisation across candidates per replicate.
 rng=random.Random(SEED);null=[];boundarynull=[]
 for _ in range(REPS):
  x=shuffled_tokens(v,rng);null.append(min(models[l].loss(x) for l in LANGS))
 rng=random.Random(SEED+1)
 for _ in range(REPS):
  x=shuffled_tokens(v,rng,True);boundarynull.append(min(models[l].loss(x) for l in LANGS))
 direct_summary=dict(selftest=selftest,heldout_best_loss=observed_best,
       full_shuffle_best_loss_mean=avg(null),endpoint_preserving_shuffle_best_loss_mean=avg(boundarynull),
       p_lower=(1+sum(x<=observed_best for x in null))/(REPS+1),
       languages=LANGS,reference_train_tokens=1000,reference_test_tokens=200,permutations=REPS,
       caveat='Toy identity-spelling test; graphic romanisation not a manuscript mapping; software genre and small reference samples')
 # Native-script 100-token blocks; no tokenisation-based Chinese comparison.
 structural={}
 for l in LANGS:
  ws=native['train'][l]+native['test'][l]
  profiles=[profile([list(w) for w in ws[i:i+100]]) for i in range(0,len(ws)-99,100)]
  structural[l]={k:dict(mean=avg([p[k] for p in profiles]),min=min(p[k] for p in profiles),max=max(p[k] for p in profiles)) for k in profiles[0]}
 pooled=[w for s in sample if s['layout']=='prose' for w in samples[s['id']]]
 for mode in ['eva_components','coalesced_clusters']:
  seqs=[list(w) if mode=='eva_components' else CLUSTERS.findall(w) for w in pooled]
  ps=[profile(seqs[i:i+100]) for i in range(0,len(seqs)-99,100)]
  structural['Voynich_'+mode]={k:dict(mean=avg([p[k] for p in ps]),min=min(p[k] for p in ps),max=max(p[k] for p in ps)) for k in ps[0]}
 chinese={split:''.join(w for m in refs['messages'] if m['split']==split for w in words(m['text']['zh_CN'])) for split in ['train','test']}
 structural['Chinese_character_only']={split:dict(alphabetic_characters=len(t),distinct_characters=len(set(t))) for split,t in chinese.items()}
 # Internal construction prediction; labels evaluated separately, and per passage.
 discover=[w for s in sample if s['split']=='discovery' for w in samples[s['id']]]
 internal={}
 for mode in ['eva_components','coalesced_clusters']:
  seq=lambda w:list(w) if mode=='eva_components' else CLUSTERS.findall(w)
  model=LM([seq(w) for w in discover]);details=[]
  for s in sample:
   if s['split']!='validation':continue
   ss=[seq(w) for w in samples[s['id']]]
   obs=model.loss(ss);rng=random.Random(SEED);ns=[];es=[]
   for _ in range(REPS):
    a=[];b=[]
    for t in ss:
     x=t.copy();rng.shuffle(x);a.append(x)
     mid=t[1:-1];rng.shuffle(mid);b.append(t[:1]+mid+t[-1:] if len(t)>2 else t.copy())
    ns.append(model.loss(a));es.append(model.loss(b))
   wordorder=ss.copy();rng.shuffle(wordorder)
   details.append(dict(id=s['id'],layout=s['layout'],tokens=len(ss),loss=obs,fullshuffle_mean=avg(ns),endpoint_shuffle_mean=avg(es),
                       p_lower=(1+sum(x<=obs for x in ns))/(REPS+1),p_lower_endpoints=(1+sum(x<=obs for x in es))/(REPS+1),
                       wordshuffle_loss=model.loss(wordorder)))
   assert abs(obs-model.loss(wordorder))<1e-10
  internal[mode]=details
 # Optional q prefix twins, prediction limited to observed discovery vocabulary.
 dv=set(discover)
 twins={}
 for split in ['discovery','validation']:
  ws=[w for s in sample if s['split']==split for w in samples[s['id']]]
  qw=[w for w in ws if w.startswith('q') and len(w)>1]
  twins[split]=dict(q_tokens=len(qw),q_types=len(set(qw)),bases_in_discovery=sum(qdrop(w) in dv for w in qw),
                    predicted=[w for w in qw if qdrop(w) in dv],not_predicted=[w for w in qw if qdrop(w) not in dv])
 prefix_controls={}
 for c in ['q','y','o','d','s','p']:
  ws=[w for s in sample if s['split']=='validation' for w in samples[s['id']] if w.startswith(c) and len(w)>1]
  prefix_controls[c]=dict(tokens=len(ws),deleted_bases_in_discovery=sum(w[1:] in dv for w in ws))
 # Correlated alternate checks at the same loci, with fixed coverage-first transcriber choice.
 targets={(s['page'],re.search(r'\.(\d+[a-z]?),',l['locator'])[1],s['kind']):(s,l) for s in sample for l in s['lines']}
 matches=C.defaultdict(dict)
 for raw in (ROOT/'resources/LSI_ivtff_0d.txt').read_text().splitlines():
  m=re.match(r'^<(f[^.,]+)\.(\d+[a-z]?),[^;]*;([A-Z])>\s*(.*)',raw)
  if not m or m[3] not in ['C','F','V','U']:continue
  # locate kind from locator separately
  kind=re.search(r',[@+*=&~]?([^;]+);',raw)[1]
  key=(m[1],m[2],kind)
  if key in targets:matches[targets[key][0]['id']].setdefault(m[3],{})[targets[key][1]['locator']]=m[4]
 checks=[]
 for s in sample:
  opts=matches[s['id']]
  if not opts:checks.append(dict(id=s['id'],alternate=None,matched=0));continue
  chosen=max(['C','F','V','U'],key=lambda c:len(opts.get(c,{})))
  alt=opts[chosen];exact=first=matched=0;examples=[]
  for line in s['lines']:
   if line['locator'] not in alt:continue
   h=[w for seg in clean(line['body'],'split') for w in seg];a=[w for seg in clean(alt[line['locator']],'split') for w in seg]
   matched+=1;exact+=h==a;first+=bool(h and a and h[0] is not None and h[0]==a[0])
   if h!=a and len(examples)<2:examples.append(dict(locator=line['locator'],H=line['body'][:110],alternate=alt[line['locator']][:110]))
  checks.append(dict(id=s['id'],alternate=chosen,matched=matched,exact_token_sequences=exact,first_token_agrees=first,examples=examples))
 out=dict(authorship="Flo's Lobster",seed=SEED,direct=direct,direct_summary=direct_summary,structural=structural,
          heldout_construction=internal,q_prefix_twins=twins,other_prefix_deletion_controls=prefix_controls,matched_transcriber_checks=checks)
 no_composites={s['id'] for s in sample if s['layout']!='prose' or s.get('consecutive_H_archive_records',False)}
 out['exclude_discontinuous_prose_sensitivity']={mode:[d for d in internal[mode] if d['id'] in no_composites] for mode in internal}
 (BASE/'comparisons.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 print('Reference self-tests:',json.dumps(selftest))
 print('Identity best candidates:',[(d['id'],d['identity_best'],d['drop_initial_q_best']) for d in direct])
 print('Heldout identity/shuffle:',json.dumps(direct_summary))
 print('Construction heldout:',json.dumps(internal))
 print('q twins:',json.dumps(twins))
 print('Alternate checks matched/exact/first:',sum(c['matched'] for c in checks),sum(c.get('exact_token_sequences',0) for c in checks),sum(c.get('first_token_agrees',0) for c in checks))
if __name__=='__main__':main()
