#!/usr/bin/env python3
"""Read-only validator for Study 2e (checkpoint 30). Writes nothing tracked.

  uv run python -B research/key_structure/validate.py              # fixtures + saved results
  uv run python -B research/key_structure/validate.py --rerun DIR  # also full rerun into DIR

Flo's Lobster"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/signature'))
import argparse, collections as C, importlib.util, json, math, subprocess
_spec = importlib.util.spec_from_file_location('key_structure_run', HERE / 'run.py')
S = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(S)


def close(a, b, path='', rel=1e-12):
    if isinstance(a, dict):
        assert a.keys() == b.keys(), path
        for k in a:
            if not (path == '' and k == 'environment'):
                close(a[k], b[k], f'{path}/{k}', rel)
    elif isinstance(a, list):
        assert len(a) == len(b), path
        for i, (x, y) in enumerate(zip(a, b)):
            close(x, y, f'{path}[{i}]', rel)
    elif isinstance(a, float) or isinstance(b, float):
        assert math.isclose(a, b, rel_tol=rel, abs_tol=1e-15), (path, a, b)
    else:
        assert a == b, (path, a, b)


def fixtures():
    faces = dict(S.FACES)
    S.FACES.clear()
    meta = lambda q: dict(quire=q, currier_language_strict='A', illustration='H', hand_strict='1')
    S.FACES.update(p1=meta('A'), p2=meta('A'), p3=meta('B'), p4=meta('B'), p5=meta('B'))
    toks = {'p1': [('a',)] * 120, 'p2': [('b',)] * 120, 'p3': [('a',)] * 120, 'p4': [('a',)] * 50, 'p5': [('a',)] * 120}
    pairs = S.matched_pairs(['p1', 'p2', 'p3', 'p4', 'p5'], toks)
    S.FACES.clear(); S.FACES.update(faces)
    assert pairs == [('p1', 'p2')]            # p2-p3 differ in quire; p3-p4 and p4-p5 fail the size threshold
    same = [('a', 'b')] * 120
    assert S.pair_excess(same, same, 'all', 1) == 0           # one token type: real JSD 0 and every split 0
    mixed = [('a', 'b'), ('c',)] * 60
    assert S.pair_excess(mixed, mixed, 'all', 1) <= 0          # identical pages: real 0, splits can only add divergence
    alpha = ['a', 'b', 'c']
    rel = S.relabel([('a', 'b', 'c')], alpha)
    assert rel == [('b', 'c', 'a')] and len(set(rel[0])) == 3
    per = S.lag_counts([('g', [('a', 'x'), ('b',), ('a', 'y'), ('a', 'x')])])
    assert per[1]['g'] == [3, 1, 0] and per[2]['g'] == [2, 1, 0] and per[3]['g'] == [1, 1, 1]
    return 'fixtures: matched consecutive pairs and size threshold, null on identical pages, cyclic relabelling, lag counts'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rerun', type=Path)
    args = ap.parse_args()
    checks = [fixtures()]
    d = json.loads((HERE / 'results.json').read_text())
    for p, h in d['input_sha256'].items():
        assert S.sha(ROOT / p) == h, p
    assert d['script_sha256'] == S.sha(HERE / 'run.py')
    checks.append('input, protocol and script hashes match')
    s1 = json.loads((ROOT / 'research/currier_edge/results.json').read_text())['voynich']['eva']
    assert math.isclose(d['P3']['herbal_A_full']['held_out']['edge_gain'], s1['V3 A']['observed']['gain'], rel_tol=1e-12)
    assert math.isclose(d['P3']['herbal_B']['held_out']['edge_gain'], s1['V3 B']['observed']['gain'], rel_tol=1e-12)
    for mode, v in d['P1'].items():
        for s, x in v.items():
            assert x['counter_on_glyphs_excluded'] == (x['all']['mean_excess_ci95'][1] < .1 * x['all']['relabelled_mean_excess'])
    checks.append('P3 herbal edge gains equal Study 1 V3; P1 verdicts follow the frozen rule')
    if args.rerun:
        out = args.rerun.resolve()
        assert ROOT not in out.parents, 'rerun output must be outside the repository'
        out.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, '-B', str(HERE / 'run.py'), '--output', str(out / 'results.json')], check=True,
                       stdout=subprocess.DEVNULL)
        close(d, json.loads((out / 'results.json').read_text()))
        checks.append('full rerun matches saved results (floats within 1e-12 relative)')
    print(json.dumps(dict(passed=True, checks=checks), indent=2))


if __name__ == '__main__':
    main()
