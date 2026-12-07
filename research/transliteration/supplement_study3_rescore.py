#!/usr/bin/env python3
"""Study T post-hoc supplement: Study 3's simulated runs rescored against ZL targets.

The protocol made a Study 3 rerun on ZL targets a follow-up if a deciding component was sensitive
(H1 in A and H12 in A and B were). No re-simulation is needed: every simulated run's statistics are in
simulation/runs.json.gz, and only the Voynich target changes. This applies the frozen Study 3
summarise() rule, with Study 3's half-widths, to the ZL primary targets from results.json. Post hoc;
not part of either frozen protocol. Flo's Lobster

  uv run python -B research/transliteration/supplement_study3_rescore.py [--verify]"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SIM = ROOT / 'research/simulation'
sys.path.insert(0, str(ROOT / 'research/signature')); sys.path.insert(0, str(SIM))
import argparse, collections as C, gzip, json
import run as RUN   # simulation/run.py (first on sys.path)
import report as REP

OUT = HERE / 'supplement_study3_rescore.json'


def compute():
    zl = json.loads((HERE / 'results.json').read_text())['part2']['targets']['ZL_primary']
    s3 = json.loads((SIM / 'results.json').read_text())
    runs = [json.loads(l) for l in gzip.decompress((SIM / 'runs.json.gz').read_bytes()).decode().splitlines()]
    groups = C.defaultdict(list)
    for r in runs:
        if r['replicate'] < RUN.REPLICATES:
            groups[f"{RUN.config_id(r['family'], r['settings'])}|{r['language']}|{r['stratum']}"].append(r)
    out = {}
    for s in 'AB':
        target = dict(heldout=zl[s]['heldout'], fit=zl[s]['fit'])
        rows = {}
        for k, recs in sorted(groups.items()):
            if not k.endswith('|' + s):
                continue
            sm = REP.summarise(recs, target, s3['halfwidths'][s], bool(recs[0]['settings'].get('overlay')))
            rows[k] = dict(matches=sm['matches'], of=sm['of'], reproduces=sm['reproduces'], fit_ok=sm['fit_ok'],
                           matches_under_H=s3['configs'][k]['matches'])
        best = sorted(rows.items(), key=lambda kv: (-(kv[1]['matches'] + 19 - kv[1]['of']), kv[0]))[:10]
        out[s] = dict(reproducing=sorted(k for k, v in rows.items() if v['reproduces']),
                      fit_ok=sorted(k for k, v in rows.items() if v['fit_ok']),
                      best_by_misses=[dict(config=k, **v) for k, v in best],
                      max_matches_19=max(v['matches'] for v in rows.values() if v['of'] == 19),
                      max_matches_17=max(v['matches'] for v in rows.values() if v['of'] == 17),
                      mean_change_in_matches=sum(v['matches'] - v['matches_under_H'] for v in rows.values()) / len(rows),
                      configurations=len(rows))
    return dict(authorship="Flo's Lobster", study='Study T / checkpoint 36, post-hoc supplement', results=out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--verify', action='store_true')
    text = json.dumps(compute(), sort_keys=True, indent=1) + '\n'
    if ap.parse_args().verify:
        assert OUT.read_text() == text, 'supplement differs from a fresh computation'
        print('supplement reproduced'); return
    OUT.write_text(text)
    for s, v in json.loads(text)['results'].items():
        print(s, 'reproducing', v['reproducing'], 'max', v['max_matches_19'], v['max_matches_17'], 'mean change', round(v['mean_change_in_matches'], 3))
        for b in v['best_by_misses'][:5]:
            print('   ', b)


if __name__ == '__main__':
    main()
