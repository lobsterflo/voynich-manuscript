#!/usr/bin/env python3
"""Study 3 post-hoc supplement: how often does the frozen match rule accept a mechanism that is true?

Calibration 2 showed that the true settings match only 14 of 19 components against their own output.
To measure the rule's sensitivity, every configuration's replicate i is treated as a target and scored
against the other 9 replicates of the same configuration, with the frozen summarise() rule. This is
done once with w = 0, and once with the Voynich half-widths w that the real comparison uses. Uses
runs.json.gz only; no new simulation. Not part of the frozen protocol. Flo's Lobster

  uv run python -B research/simulation/supplement_power.py [--verify]"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/signature')); sys.path.insert(0, str(HERE))
import argparse, collections as C, gzip, json
import run as RUN
import report as REP

OUT = HERE / 'supplement_power.json'


def compute():
    runs = [json.loads(l) for l in gzip.decompress((HERE / 'runs.json.gz').read_bytes()).decode().splitlines()]
    groups = C.defaultdict(list)
    for r in runs:
        if r['replicate'] < RUN.REPLICATES:
            groups[(RUN.config_id(r['family'], r['settings']), str(r['language']), r['stratum'])].append(r)
    W = REP.halfwidths()
    tally = {}
    for (cid, lang, s), recs in sorted(groups.items()):
        ov = bool(recs[0]['settings'].get('overlay'))
        for wname in ('w0', 'voynich_w'):
            w = W[s] if wname == 'voynich_w' else {k: 0. for k in W[s]}
            t = tally.setdefault(f"{wname}|{'of17_overlay' if ov else 'of19'}",
                                 dict(n=0, matches=C.Counter(), reproduces=0, fit_ok=0))
            for i, target in enumerate(recs):
                sm = REP.summarise(recs[:i] + recs[i + 1:], dict(heldout=target['heldout'], fit=target['fit']), w, ov)
                t['n'] += 1; t['matches'][sm['matches']] += 1
                t['reproduces'] += sm['reproduces']; t['fit_ok'] += sm['fit_ok']
    out = {}
    for k, t in sorted(tally.items()):
        n, need = t['n'], (15 if 'of17' in k else 17)
        out[k] = dict(targets=n, mean_matches=sum(m * c for m, c in t['matches'].items()) / n,
                      match_distribution={str(m): t['matches'][m] / n for m in sorted(t['matches'])},
                      p_at_least_threshold=sum(c for m, c in t['matches'].items() if m >= need) / n,
                      p_fit_ok=t['fit_ok'] / n, p_reproduces=t['reproduces'] / n)
    return dict(authorship="Flo's Lobster", study='Study 3 / checkpoint 32, post-hoc supplement',
                method='leave-one-replicate-out self-match with the frozen summarise() rule, 9 reference replicates',
                results=out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--verify', action='store_true')
    text = json.dumps(compute(), sort_keys=True, indent=1) + '\n'
    if ap.parse_args().verify:
        assert OUT.read_text() == text, 'supplement differs from a fresh computation'
        print('supplement reproduced'); return
    OUT.write_text(text); print(text)


if __name__ == '__main__':
    main()
