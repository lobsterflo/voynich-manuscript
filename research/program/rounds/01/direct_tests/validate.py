#!/usr/bin/env python3
"""Validator for the round 1 direct tests (read-only). Checks the protocol and sealed-set hashes,
fixtures for D1a, D1b and D1c on hand-made tables, that no sealed folio group contributes, a full
rerun at 1e-12, and that no transcription token of five or more glyphs is in results.json.
Flo's Lobster

  uv run python -B research/program/rounds/01/direct_tests/validate.py --raw-dir ~/.cache/voynich-transliterations"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
import argparse, collections as C, hashlib, importlib.util, json, math
import numpy as np


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


R = _load('direct_tests_run', HERE / 'run.py')
TV = _load('study_t_validate', R.ROOT / 'research/transliteration/validate.py')


def table(rows):
    return {j: C.Counter({f: int(round(v * 10000)) for f, v in row.items()}) for j, row in rows.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw-dir', type=Path, required=True)
    raw = ap.parse_args().raw_dir.expanduser().resolve()
    res = json.loads((HERE / 'results.json').read_text())
    checks = []
    assert res['protocol_sha256'] == hashlib.sha256((HERE / 'PROTOCOL.md').read_bytes()).hexdigest()
    assert res['sealed_sha256'] == R.SEAL.SHA256
    checks.append('protocol and sealed-set hashes')
    cols = list('abcde')
    # D1a: pure avoidance (one column at 0, the rest equal) must not trigger clause 1 or 2
    N = table({j: {f: (0. if f == j else .25) for f in cols} for j in cols})
    a = R.d1a(N, R.marginal(N), cols, cols)
    assert a['mean_share_on_r_ge_2'] == 0 and a['rows_with_avoided_cell'] == len(cols)
    # D1b: rows that are cyclic shifts of one profile must beat the permutation null
    prof = np.array([.4, .25, .15, .1, .06, .04]); K = list('abcdef')
    N = table({f'r{i}': dict(zip(K, np.roll(prof, i))) for i in range(6)})
    b = R.d1b(N, sorted(N), 6, R.marginal(N), C.Counter(), 1)
    assert b['beats_null'] and b['best_fit'] < 1e-6
    # D1c: one raised cell per row gives share 1
    N = table({j: {f: (.5 if f == j else .125) for f in cols} for j in cols})
    c = R.top_cells(N, R.marginal(N), cols)
    assert all(t == j and abs(s - 1) < 1e-9 for j, (t, s, _) in c.items())
    checks.append('fixtures: pure avoidance (D1a), cyclic-shift rows beat the null (D1b), one raised cell per row (D1c)')
    sealed = R.SEAL.sealed_groups()
    full = {'H': R.B.skeletons('eva'), 'H_coalesced': R.B.skeletons('coalesced'),
            'ZL': R.T.skeletons(R.T.zl_records(raw / R.T.FETCH.NAME, 'primary'))[0]}
    for k, sk in full.items():
        for s in 'AB':
            kept = [l for l in sk[s] if not R.SEAL.is_sealed(l['group'], sealed)]
            assert len(kept) < len(sk[s]) and not any(R.SEAL.is_sealed(l['group'], sealed) for l in kept)
            assert len(R.junctions(kept)) == res['results'][k][s]['junction_events'], (k, s)
    checks.append('sealed groups removed on every layer; junction counts equal those of the filtered skeletons')
    TV.close(res, R.compute(raw))
    checks.append('full rerun equals results.json at 1e-12')
    long_tokens = {w for r in R.T.h_records() for s in r['segments'] for w in s if w and len(w) >= 5}
    assert not ({x for x in TV.strings(res) if x in long_tokens})
    checks.append('no transcription token of five or more glyphs in results.json')
    print(json.dumps(dict(passed=True, checks=checks), indent=2))


if __name__ == '__main__':
    main()
