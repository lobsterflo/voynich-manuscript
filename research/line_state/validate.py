#!/usr/bin/env python3
"""Read-only validator for Study 2c (checkpoint 28). Writes nothing tracked.

  uv run python -B research/line_state/validate.py              # fixtures + saved results
  uv run python -B research/line_state/validate.py --rerun DIR  # also full rerun into DIR

Flo's Lobster"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/signature'))
import argparse, collections as C, importlib.util, json, math, random, subprocess
_spec = importlib.util.spec_from_file_location('line_state_run', HERE / 'run.py')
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


def L(page, segs, fold=0, group='g'):
    return dict(page=page, group=group, fold=fold, marker='+', language='A', segments=segs)


def fixtures():
    t = [L('p', [[('a', 'b'), ('c',), ('d', 'e'), None, ('f',), ('g',), ('h', 'i')]])]
    assert S.windows(t, 2) == [(0, 'g', 'b', 'a', 'c', 'd'), (0, 'g', 'f', 'f', 'g', 'h')]
    # Extended contexts unseen in training: the hierarchical model reduces to first order (zero gain).
    ev = [(f, f'g{f}', f'z{f}', f'z{f}', 'x', 'y') for f in range(5) for _ in range(3)]
    assert S.m1_gain(ev, 2)[0] == 0
    # Conditional permutation keeps (fold, x1, target) and the xk multiset within each (fold, x1).
    rng = random.Random(1)
    ev = [(rng.randrange(5), 'g', rng.choice('ab'), rng.choice('cd'), rng.choice('xy'), rng.choice('uv')) for _ in range(200)]
    pe = S.conditional_permute(ev, random.Random(2))
    assert [(e[0], e[4], e[5]) for e in pe] == [(e[0], e[4], e[5]) for e in ev]
    key = lambda es: C.Counter((e[0], e[4], e[2], e[3]) for e in es)
    assert key(pe) == key(ev)
    # Early/late parts and cohesion: identical parts everywhere give zero cohesion.
    line = L('p', [[('a',), ('b',), ('c',), ('d',), ('e',), ('f',), ('g',), ('h',)]])
    pages = S.parts_by_page([line])
    assert pages['p'][0][1] == C.Counter('bcd') and pages['p'][0][2] == C.Counter('fg')
    same = {'p': [('g', C.Counter('ab'), C.Counter('ab'))] * 3}
    coh = S.cohesion(same)
    assert all(abs(v[1]) < 1e-15 for k in coh for v in coh[k].values())
    assert S.run_class(('a', 'i', 'i', 'n'), 'i') == 2 and S.run_class(tuple('eeeee'), 'e') == 4 and S.run_class(('o',), 'e') == 0
    return 'fixtures: windows, hierarchical model reduction, conditional permutation invariants, parts, cohesion, run classes'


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
    d4 = json.loads((ROOT / 'research/diagnostics/results.json').read_text())['D4']
    for mode in ['eva', 'coalesced']:
        for s in 'AB':
            for k in '123':
                for f in ['similarity', 'identity', 'pairs']:
                    a, b = d['M3'][mode][s][k][f], d4[mode][s]['horizontal'][k][f]
                    assert (a == b) if f == 'pairs' else math.isclose(a, b, rel_tol=1e-12), (mode, s, k, f)
            m = d['M1'][mode][s]
            assert m['memory_present'] == (m['k2_last']['excess'] > 0 and m['k2_last']['excess_ci95'][0] > 0)
            m = d['M2'][mode][s]
            assert m['line_cohesion_present'] == (m['neighbour']['excess'] > 0 and m['neighbour']['excess_ci95'][0] > 0)
    checks.append('M3 distances 1-3 equal Study 2b D4 observed values; M1/M2 verdicts follow the frozen rules')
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
