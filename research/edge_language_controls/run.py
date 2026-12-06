#!/usr/bin/env python3
"""Frozen local edge calibration. Never emits text or words. Flo's Lobster."""
import collections as C
import hashlib
import json
import math
from pathlib import Path
import random
import re
import sys
import unicodedata as U
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
sys.path.insert(0,str(HERE.parent))
import word_order_test as W
SEED=18061408
UNK='<UNK>'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x): p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def tokens(s): return [tuple(w) for w in re.findall(r'[^\W\d_]+',U.normalize('NFC',s.lower()))]
def events(row):
    prev=None
    for w in row['words']:
        if w is None: prev=None;continue
        yield prev,w[0]
        prev=w[-1]
class Model:
    def __init__(self,rows):
        self.u=C.Counter();self.c=C.defaultdict(C.Counter)
        for r in rows:
            for x,y in events(r):
                self.u[y]+=1
                if x is not None:self.c[x][y]+=1
        self.v=set(self.u)|{UNK};self.n=sum(self.u.values());self.ct={k:sum(v.values()) for k,v in self.c.items()}
    def probs(self,x,y):
        y=y if y in self.v else UNK
        p=(self.u[y]+.1)/(self.n+.1*len(self.v))
        q=(self.c.get(x,{}).get(y,0)+20*p)/(self.ct.get(x,0)+20) if x is not None else p
        return p,q
    def score(self,rows):
        out={}
        for r in rows:
            z=out.setdefault(r['id'],dict(group=r['group'],tokens=0,adjacencies=0,oov_initials=0,baseline=0.,context=0.))
            for x,y in events(r):
                p,q=self.probs(x,y)
                z['tokens']+=1;z['adjacencies']+=x is not None;z['oov_initials']+=y not in self.v
                z['baseline']-=math.log2(p);z['context']-=math.log2(q)
        return out

def shuffle(rows,seed):
    rng=random.Random(seed);out=[]
    for r in rows:
        ws=list(r['words']);i=0
        while i<len(ws):
            if ws[i] is None:i+=1;continue
            j=i
            while j<len(ws) and ws[j] is not None:j+=1
            vals=ws[i:j];rng.shuffle(vals);ws[i:j]=vals;i=j
        assert C.Counter(ws)==C.Counter(r['words'])
        assert [x is None for x in ws]==[x is None for x in r['words']]
        out.append(dict(r,words=ws))
    return out

def counts(rows):
    return dict(segments=len(rows),groups=len({r['group'] for r in rows}),tokens=sum(w is not None for r in rows for w in r['words']),adjacencies=sum(x is not None for r in rows for x,y in events(r)),unknown_slots=sum(w is None for r in rows for w in r['words']))
def total(g):
    n=sum(v['tokens'] for v in g.values());a=sum(v['adjacencies'] for v in g.values());b=sum(v['baseline'] for v in g.values());c=sum(v['context'] for v in g.values())
    return dict(tokens=n,adjacencies=a,oov_initials=sum(v['oov_initials'] for v in g.values()),baseline_bits_per_token=b/n,context_bits_per_token=c/n,gain=(b-c)/n,gain_per_adjacency=(b-c)/a)
def interval(xs):
    xs=sorted(xs);return [xs[int(.025*len(xs))],xs[min(len(xs)-1,int(.975*len(xs)))]]
def analyse(splits):
    actual={};frozen=[{} for _ in range(99)];refit=[{} for _ in range(99)];folds=[]
    for fold,(train,test) in enumerate(splits):
        assert not {r['group'] for r in train}&{r['group'] for r in test}
        m=Model(train);a=m.score(test);actual.update(a)
        folds.append(dict(fold=fold,train=counts(train),test=counts(test),score=total(a),selection_sha256=hashlib.sha256(json.dumps([[r['id'] for r in train],[r['id'] for r in test]]).encode()).hexdigest()))
        for rep in range(99):
            te=shuffle(test,SEED+fold*10000+rep);tr=shuffle(train,SEED+500000+fold*10000+rep)
            fs=m.score(te);rs=Model(tr).score(te)
            for k,z in a.items():
                for g in [fs,rs]:
                    assert z['tokens']==g[k]['tokens'] and z['adjacencies']==g[k]['adjacencies']
                    assert abs(z['baseline']-g[k]['baseline'])<1e-8
            frozen[rep].update(fs);refit[rep].update(rs)
    grouped=C.defaultdict(lambda:[0,0.,0.])
    for k,z in actual.items():
        v=grouped[z['group']];v[0]+=z['tokens'];v[1]+=z['baseline']-z['context']
        v[2]+=sum(g[k]['baseline']-g[k]['context'] for g in refit)/99
    ids=sorted(grouped);rng=random.Random(SEED);boots=[]
    for _ in range(2000):
        zs=[grouped[k] for k in rng.choices(ids,k=len(ids))];n=sum(z[0] for z in zs)
        boots.append((sum(z[1] for z in zs)/n,sum(z[1]-z[2] for z in zs)/n))
    obs=total(actual);means={key:sum(total(g)['gain'] for g in gs)/99 for key,gs in [('frozen',frozen),('refit',refit)]}
    ci=interval([b[0] for b in boots]);delta_ci=interval([b[1] for b in boots])
    return dict(observed=obs,folds=folds,groups=actual,bootstrap_groups=len(ids),gain_ci95=ci,real_minus_refit=obs['gain']-means['refit'],real_minus_refit_ci95=delta_ci,control_mean_gain=means,detected=ci[0]>0 and delta_ci[0]>0,controls={key:[dict(summary=total(g),groups=g) for g in gs] for key,gs in [('frozen',frozen),('refit',refit)]})

def reference_splits():
    d=json.loads((ROOT/'research/phase2/references/local_corpus.json').read_text());ms=d['messages']
    assert len({m['key'] for m in ms})==len(ms)
    assert not {m['key'] for m in ms if m['split']=='train'}&{m['key'] for m in ms if m['split']=='test'}
    out={}
    for lang in ['en','de','fi','tr','es']:
        out[lang]=[([dict(id=m['rank'],group=m['rank'],words=tokens(m['text'][lang])) for m in ms if m['split']=='train'],[dict(id=m['rank'],group=m['rank'],words=tokens(m['text'][lang])) for m in ms if m['split']=='test'])]
    return out

def voynich_splits(mode):
    rows,audit=W.load(mode);indexed=[(j,r) for j,r in enumerate(rows) if r['family']=='P']
    def pack(candidates,budget):
        out=[];n=0
        for j,r in sorted(candidates,key=lambda jr:hashlib.sha256(('edge18|'+str(jr[0])).encode()).digest()):
            size=sum(w is not None for w in r['words'])
            if size and n+size<=budget:
                out.append(dict(id=str(j),group=r['group'],words=r['words']));n+=size
        return out
    return [(pack([(j,r) for j,r in indexed if r['fold']!=f],1417),pack([(j,r) for j,r in indexed if r['fold']==f],302)) for f in range(5)]

def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=HERE/'results.json');args=p.parse_args()
    before=W.integrity();out=dict(authorship="Flo's Lobster",date='2026-12-06',protocol_sha256=sha(HERE/'PROTOCOL.md'),seed=SEED,source_integrity=before,results={})
    sets=reference_splits()
    for mode in ['eva','coalesced']:sets['voynich_'+mode]=voynich_splits(mode)
    for name,splits in sets.items():
        out['results'][name]=analyse(splits);print(name,'complete (aggregates only)',flush=True)
    assert W.integrity()==before
    dump(args.output,out)
if __name__=='__main__':main()
