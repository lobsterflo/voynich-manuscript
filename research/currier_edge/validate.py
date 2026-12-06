#!/usr/bin/env python3
"""Read-only validator for Study 1 (checkpoint 24). Writes nothing tracked.

  uv run python -B research/currier_edge/validate.py              # checks saved results
  uv run python -B research/currier_edge/validate.py --rerun DIR  # also reruns into DIR and compares

Flo's Lobster"""
import sys
sys.dont_write_bytecode = True
import argparse, json, math, subprocess
from pathlib import Path
import run as S  # noqa: E402  (same directory)

HERE, ROOT = S.HERE, S.ROOT
TOTAL_P_TOKENS, BFM_TOKENS = 34355, 6259603


def close(a, b, path='', rel=1e-12):
    if isinstance(a, dict):
        assert a.keys() == b.keys(), path
        for k in a:
            if path == '' and k == 'environment':
                continue
            close(a[k], b[k], f'{path}/{k}', rel)
    elif isinstance(a, list):
        assert len(a) == len(b), path
        for i, (x, y) in enumerate(zip(a, b)):
            close(x, y, f'{path}[{i}]', rel)
    elif isinstance(a, float) or isinstance(b, float):
        assert math.isclose(a, b, rel_tol=rel, abs_tol=1e-15), (path, a, b)
    else:
        assert a == b, (path, a, b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rerun', type=Path, help='directory outside the repository for a full rerun')
    args = ap.parse_args()
    d = json.loads((HERE / 'results.json').read_text())
    checks = []

    for p, h in d['input_sha256'].items():
        assert S.sha(ROOT / p) == h, p
    assert d['script_sha256'] == S.sha(HERE / 'run.py')
    checks.append('input, protocol and script hashes match')

    S.R.fixture()
    checks.append('checkpoint 21 model agrees with the checkpoint 18 reference Model on a fixture')

    cp21 = json.loads((ROOT / 'research/old_french/edge_calibration/results.json').read_text())['results']
    for mode, v in d['voynich'].items():
        cells = v['V1_stratified_pooled']['cells']
        langs = {k: c for k, c in cells.items() if '/' not in k}
        assert set(langs) == {'A', 'B', 'UNKNOWN'}
        n = sum(c['tokens'] for c in langs.values())
        assert n == TOTAL_P_TOKENS
        pooled = sum(c['gain'] * c['tokens'] for c in langs.values()) / n
        assert math.isclose(pooled, cp21[mode]['observed']['gain'], rel_tol=1e-12)
        sections = {k: c for k, c in cells.items() if '/' in k}
        assert sum(c['tokens'] for c in sections.values()) == n
        for L in 'AB':
            assert v[f'V2 {L}']['observed']['tokens'] == langs[L]['tokens']
            assert v[f'V3 {L}']['observed']['tokens'] == cells[f'H / {L}']['tokens']
            for arm in [f'V2 {L}', f'V3 {L}']:
                o = v[arm]['observed']
                assert math.isclose(o['baseline_bits_per_token'] - o['context_bits_per_token'], o['gain'], rel_tol=1e-9)
                assert len(v[arm]['controls']['refit']) == S.VOYNICH_REPS
        assert v['V4 B']['observed']['tokens'] == langs['B']['tokens']
        for t in v['V4 B']['training']:
            assert t['b_train_tokens'] >= t['a_train_tokens'] or t['b_train_groups'] == t['b_available_groups']
        for k, b in v['bootstrap'].items():
            lo, hi = b['gain_ci95']
            assert lo <= hi, k
    checks.append('V1 language cells reproduce checkpoint 21 pooled gain; arm token totals, '
                  'loss arithmetic, control counts, V4 training sizes and interval ordering consistent')

    f = d['french']
    assert f['L0_words']['observed']['tokens'] == BFM_TOKENS
    assert math.isclose(f['L0_words']['observed']['gain'], cp21['BFM']['observed']['gain'], rel_tol=1e-12)
    l1, sp = f['L1_letters']['observed'], f['L1_split']
    assert sp['initial']['tokens'] == BFM_TOKENS
    assert sp['initial']['tokens'] + sp['internal']['tokens'] == l1['tokens']
    assert math.isclose(sp['initial']['share_of_total_gain'] + sp['internal']['share_of_total_gain'], 1, rel_tol=1e-9)
    assert math.isclose((sp['initial']['gain'] * sp['initial']['tokens'] + sp['internal']['gain'] * sp['internal']['tokens']) / l1['tokens'],
                        l1['gain'], rel_tol=1e-9)
    assert len(f['L1_letters']['controls']['refit']) == S.FRENCH_REPS
    checks.append('L0 reproduces checkpoint 21 BFM gain; L1 split reconciles with L1 total and word count')

    if args.rerun:
        out = args.rerun.resolve()
        assert ROOT not in out.parents, 'rerun output must be outside the repository'
        out.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, '-B', str(HERE / 'run.py'), '--output', str(out / 'results.json')], check=True)
        close(d, json.loads((out / 'results.json').read_text()))
        checks.append('full rerun matches saved results (floats within 1e-12 relative, everything else exact)')

    print(json.dumps(dict(passed=True, checks=checks), indent=2))


if __name__ == '__main__':
    main()
