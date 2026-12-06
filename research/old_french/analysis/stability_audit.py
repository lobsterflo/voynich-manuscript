#!/usr/bin/env python3
"""Evaluate frozen keys with protocol-consistent discovery weights. Flo's Lobster."""
import collections as C,gzip,itertools,json
from pathlib import Path
import run as R
from prepare import dump
HERE=Path(__file__).resolve().parent

def evaluate(results):
 out={}
 for mode,e in results['experiments'].items():
  rows,_=R.get_voynich(mode);counts={f:C.Counter(c for r in rows if r['fold']!=f for w in r['words'] for c in w) for f in range(5)};pairs=[]
  for a,b in itertools.combinations(range(5),2):
   x=e['folds'][a]['fit'];y=e['folds'][b]['fit'];ma=x['starts'][x['selected_start']]['mapping'];mb=y['starts'][y['selected_start']]['mapping'];shared=sorted(counts[a].keys()&counts[b].keys());weights={c:counts[a][c]+counts[b][c] for c in shared};den=sum(weights.values());same=sum(n for c,n in weights.items() if ma[c]==mb[c]);pairs.append(dict(folds=[a,b],shared_symbols=shared,pooled_discovery_symbol_counts=weights,weighted_agreement=same/den,unweighted_agreement=sum(ma[c]==mb[c] for c in shared)/len(shared)))
  within=[v for f in e['folds'] for v in f['fit']['within_start_weighted_agreement']];stable=all(p['weighted_agreement']>=.9 for p in pairs) and all(v>=.9 for v in within);clauses=dict(e['interest_clauses']);clauses['mapping_stability']=stable
  out[mode]=dict(discovery_only_pairs=pairs,within_seed_min=min(within),protocol_mapping_stability_pass=stable,original_saved_mapping_stability_pass=e['key_stability_pass'],interest_clauses=clauses,all_interest_clauses_pass=all(clauses.values()))
 return dict(authorship="Flo's Lobster",method='Pooled discovery counts on pairwise shared symbols; same frozen keys and likelihood scores.',experiments=out)
if __name__=='__main__':
 results=json.loads(gzip.decompress((HERE/'results.json.gz').read_bytes()));dump(HERE/'stability_audit.json',evaluate(results));print('Discovery-weighted mapping stability evaluated without key or score changes.')
