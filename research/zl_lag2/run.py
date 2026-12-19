"""ZL re-check of the Currier B distance-two pattern. Flo's Lobster. See PROTOCOL.md.

H and ZL 3b prose records go through M1's unchanged collect/manuscript/edges/shuffled and
M2's unchanged measure, on V2 development groups (via research/program/v2.py; the held-out
list is never printed). H must reproduce M1's and M2's published counts first.

  .venv/bin/python -I -B research/zl_lag2/run.py --raw-dir ~/.cache/voynich-transliterations > out.json
"""
import argparse
import hashlib
import importlib.util
import json
import platform
import sys
from pathlib import Path
from random import Random

import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
INPUTS = ['research/multilingual/run.py', 'research/matched_lags/score.py', 'research/program/seal.py',
          'research/program/v2.py', 'research/transliteration/run.py', 'research/results/H_records.jsonl',
          'research/metadata_audit/faces.csv', 'research/multilingual/results.json',
          'research/matched_lags/results.json', 'research/zl_lag2/PROTOCOL.md', 'research/zl_lag2/run.py']


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def per_group(text, lag):
    """Pairs and nonidentical >=3-initial matches at one lag, per group (M1's edges rule)."""
    n, pre = {}, {}
    for g, _, row in text:
        if len(row) <= lag:
            continue
        for a, b in zip(row, row[lag:]):
            n[g] = n.get(g, 0) + 1
            if a != b and len(a) >= 3 and len(b) >= 3 and a[:3] == b[:3]:
                pre[g] = pre.get(g, 0) + 1
    return n, pre


def panel(M1, M2, B, text):
    obs = M1.edges(text, B)
    sums = [dict.fromkeys(('n', 'prefix', 'suffix', 'exact', 'near'), 0) for _ in obs]
    g_exp = {}
    for r in range(19):  # M1's within-run shuffle draws: Random(142270 + 2r + 0)
        mock = M1.shuffled(text, Random(142270 + 2 * r), 0)
        for j, row in enumerate(M1.edges(mock, B)):
            if row is not None:
                for k in sums[j]:
                    sums[j][k] += row[k]
        _, pre = per_group(mock, 2)
        for g, v in pre.items():
            g_exp[g] = g_exp.get(g, 0) + v
    within = [{k: v / 19 for k, v in s.items()} for s in sums]
    lags = []
    for o, w in zip(obs, within):
        lags.append(dict(observed=o, within=w,
                         prefix_excess_pp=100 * (o['prefix'] - w['prefix']) / o['n'],
                         prefix_oe=o['prefix'] / w['prefix'],
                         suffix_excess_pp=100 * (o['suffix'] - w['suffix']) / o['n'],
                         suffix_oe=o['suffix'] / w['suffix']))
    n_g, obs_g = per_group(text, 2)
    groups = sorted(n_g, key=str)
    rng = Random(142780)
    dist = []
    for _ in range(999):
        draw = [rng.choice(groups) for _ in groups]
        num = sum(obs_g.get(g, 0) - g_exp.get(g, 0) / 19 for g in draw)
        dist.append(100 * num / sum(n_g[g] for g in draw))
    dist.sort()
    m2 = M2.measure(text)
    n2, o2, loc = m2['n'], m2['observed']['prefix'], m2['local']['prefix']
    exc = [o2[k] - loc[k] / 19 for k in range(3)]
    q = [o2[k] / (loc[k] / 19) for k in range(3)]
    return dict(lags=lags, lag2_prefix_range=[dist[24], dist[974]], groups=len(groups),
                m2=dict(n=n2, observed_prefix=o2, local_prefix_sum=loc,
                        c2_prefix_pp=100 * (exc[1] - (exc[0] + exc[2]) / 2) / n2,
                        c2_prefix_ratio=q[1] / ((q[0] + q[2]) / 2)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw-dir', type=Path, required=True)
    args = ap.parse_args()
    assert platform.python_version() == '3.12.3' and np.__version__ == '2.4.6', 'locked environment required'
    V2 = load('v2_filter', 'research/program/v2.py')
    sealed = V2.sealed_groups()
    M1 = load('m1_run', 'research/multilingual/run.py')
    M2 = load('m2_score', 'research/matched_lags/score.py')
    B = load('seal_helper', 'research/program/seal.py').B
    T = load('translit', 'research/transliteration/run.py')
    pages = B.page_groups()
    groups = {g for g, _ in pages.values()}
    allowed = {g for g in groups if not V2.is_sealed(g, sealed)}
    assert len(groups) == 102 and len(allowed) == 81
    h = [json.loads(l) for l in (ROOT / 'research/results/H_records.jsonl').open()]
    h = [r for r in h if r['kind'].startswith('P') and any(r['segments'])]
    zpath = Path(args.raw_dir).expanduser() / T.FETCH.NAME
    assert hashlib.sha256(zpath.read_bytes()).hexdigest() == T.FETCH.SHA256
    z_all = [r for r in T.zl_records(zpath, 'primary') if r['kind'].startswith('P') and any(r['segments'])]
    z = [r for r in z_all if r['page'] in pages]
    m1 = json.loads((ROOT / 'research/multilingual/results.json').read_text())['panels']
    m2 = json.loads((ROOT / 'research/matched_lags/results.json').read_text())['panels']
    out = {}
    for name, records in (('H', h), ('ZL', z)):
        rows, certain = M1.collect(records, pages, allowed)
        out[name] = {}
        for s in 'AB':
            text = M1.manuscript(rows, s)
            res = panel(M1, M2, B, text)
            res['words'] = sum(len(r) for _, _, r in text); res['runs'] = len(text)
            out[name][s] = res
            if name == 'H':  # loader check against the published M1 and M2 panels
                ref = m1[s]['H']
                assert [l['observed'] for l in res['lags']] == ref['observed']
                assert [l['within'] for l in res['lags']] == [{k: v for k, v in w.items()} for w in ref['within']]
                assert res['m2']['observed_prefix'] == m2[s]['H']['observed']['prefix']
                assert res['m2']['local_prefix_sum'] == m2[s]['H']['local']['prefix']
    hb, zb = out['H']['B'], out['ZL']['B']
    h_exc, z_exc = hb['lags'][1]['prefix_excess_pp'], zb['lags'][1]['prefix_excess_pp']
    park = z_exc < h_exc / 2 or zb['lag2_prefix_range'][0] <= 0 <= zb['lag2_prefix_range'][1]
    res = dict(author="Flo's Lobster", protocol='research/zl_lag2/PROTOCOL.md',
               environment=dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform()),
               v2_sha256=V2.SHA256, zl_sha256=T.FETCH.SHA256, sha256={p: sha(p) for p in INPUTS},
               zl_prose_records=len(z_all), zl_records_without_folio_group=len(z_all) - len(z),
               panels=out, loader_check='H reproduces M1 and M2 published counts',
               decision=dict(h_lag2_prefix_excess_pp=h_exc, zl_lag2_prefix_excess_pp=z_exc,
                             zl_range=zb['lag2_prefix_range'], park=park))
    print(json.dumps(res, sort_keys=True, indent=1, allow_nan=False))


if __name__ == '__main__':
    main()
