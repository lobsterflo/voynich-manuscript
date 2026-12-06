#!/usr/bin/env python3
"""Report original fixed proxies by raw century/genre/form; no new fits. Flo's Lobster."""
import collections as C,gzip,json
from pathlib import Path
from prepare import dump
HERE=Path(__file__).resolve().parent

def main():
 results=json.loads(gzip.decompress((HERE/'results.json.gz').read_bytes()));refs=[r for r in results['french_heldout_texts'] if r['status']=='scored'];out={};lines=['# Fixed-proxy stratum diagnostics',"\nFlo's Lobster —2026-12-06. Supplementary reporting of the original fixed mean-length, lexical coverage and15 suffix proxies, using raw metadata. No extra fit, key selection, score model, threshold, hypothesis test or change to the original interest criterion. These are descriptive text ranges; single-text strata are especially weak. Candidate summaries pool disjoint held-out folios scored under their five discovery-only keys, not a single universal decoder. If keys are unstable this pooling cannot establish a stable morphology.\n"]
 def metrics(s):return dict(mean_length=s['mean_length'],lexical_token_coverage=s['lexical_token_coverage'],**{'suffix_'+k:v for k,v in s['suffix_rates'].items()})
 for mode,e in results['experiments'].items():
  stats=[x['statistics'] for f in e['folds'] for x in f['per_group'].values()];n=sum(s['tokens'] for s in stats);actual={k:sum(s['tokens']*metrics(s)[k] for s in stats)/n for k in metrics(stats[0])};strata=C.defaultdict(list)
  for r in refs:strata[(r['metadata']['siècle'],r['metadata']['genre'],r['metadata']['forme'])].append(r)
  rows=[];lines.extend(['## '+mode,'\n| Century / genre / form | Files / families | Tokens | Length range | Coverage range | Fixed proxies within observed text ranges |\n|---|---:|---:|---|---|---:|'])
  for key,rs in sorted(strata.items()):
   ranges={k:dict(candidate=v,reference_min=min(metrics(r['statistics'])[k] for r in rs),reference_max=max(metrics(r['statistics'])[k] for r in rs)) for k,v in actual.items()}
   for k,x in ranges.items():x['within']=x['reference_min']<=x['candidate']<=x['reference_max']
   row=dict(century=key[0],genre=key[1],form=key[2],files=len(rs),families=len({r['group'] for r in rs}),tokens=sum(r['statistics']['tokens'] for r in rs),text_ids=[r['id'] for r in rs],metrics=ranges);rows.append(row);le=ranges['mean_length'];co=ranges['lexical_token_coverage'];within=sum(x['within'] for x in ranges.values())
   lines.append(f"| {' / '.join(key)} | {row['files']} / {row['families']} | {row['tokens']:,} | {le['reference_min']:.3f}–{le['reference_max']:.3f} | {co['reference_min']:.2%}–{co['reference_max']:.2%} | {within}/17 |")
  out[mode]=dict(candidate=actual,strata=rows);lines.append('\nAll17 per-stratum values/ranges, including each suffix separately, are in stratified_diagnostics.json. The count column is a compact descriptive index, not a multiplicity-adjusted test or new interest gate. Unrepresented genres/dates are missing evidence, not negative results. Token/type/hapax and complete word-length histograms remain in the original per-text/per-folio results; their dependence on sample size prevents naive equal-size interpretation.\n')
 dump(HERE/'stratified_diagnostics.json',dict(authorship="Flo's Lobster",date='2026-12-06',primary_interest_gate_unchanged=True,experiments=out));(HERE/'STRATA.md').write_text('\n'.join(lines)+"\nFlo's Lobster\n");print('Original fixed proxies reported by century/genre/form; no extra scoring or key fits.')
if __name__=='__main__':main()
