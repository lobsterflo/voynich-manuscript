#!/usr/bin/env python3
"""Read-only validator for Study 2b (checkpoint 27). Writes nothing tracked.

  uv run python -B research/diagnostics/validate.py              # fixtures + saved results
  uv run python -B research/diagnostics/validate.py --rerun DIR  # also full rerun into DIR

Flo's Lobster"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/signature'))
import argparse, importlib.util, json, math, random, subprocess
import battery as B
_spec = importlib.util.spec_from_file_location('diagnostics_run', HERE / 'run.py')
D = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(D)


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


def L(page, segs, marker='+', fold=0, group='g'):
    return dict(page=page, group=group, fold=fold, marker=marker, language='A', segments=segs)


def fixtures():
    t = [L('p', [[('a', 'b'), ('c',), None, ('d', 'e')], [('f',), ('g', 'h')]], marker='@'),
         L('p', [[('i',), ('j', 'k')]]), L('q', [[('l',), ('m',)]])]
    w = D.events(t, 'within')   # the None slot breaks c-de; segments and lines are separate
    assert [(e[3], e[4]) for e in w] == [(('a', 'b'), ('c',)), (('f',), ('g', 'h')), (('i',), ('j', 'k')), (('l',), ('m',))]
    assert [(e[3], e[4]) for e in D.events(t, 'cross_segment')] == [(('d', 'e'), ('f',))]
    assert [(e[3], e[4]) for e in D.events(t, 'cross_line')] == [(('g', 'h'), ('i',))]   # q starts a new page
    assert D.parts(('a', 'b', 'c', 'd')) == dict(first='a', body='bc', last='d') and D.parts(('a', 'b'))['body'] == ''
    assert D.similarity(('a', 'b', 'c'), ('a', 'b', 'd')) == 1 - 1 / 3 and D.similarity(('a',), ('a', 'b')) == .5
    rng = random.Random(3)
    text = [L(f'p{i}', [[tuple(rng.choice('abcd') for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(2, 7))]],
              fold=i % 5, group=f'g{i}') for i in range(60)]
    assert abs(D.gain(D.events(text, 'study2'))[0] - B.edge_gain(text)[0]) < 1e-12
    return 'fixtures: junction extraction (within, cross-segment, cross-line, page reset), parts, similarity, gain = checkpoint 21 edge model'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rerun', type=Path)
    args = ap.parse_args()
    checks = [fixtures()]
    d = json.loads((HERE / 'results.json').read_text())
    for p, h in d['input_sha256'].items():
        assert D.sha(ROOT / p) == h, p
    assert d['script_sha256'] == D.sha(HERE / 'run.py')
    checks.append('input, protocol and script hashes match')

    s1 = json.loads((ROOT / 'research/currier_edge/results.json').read_text())['voynich']
    s2 = json.loads((ROOT / 'research/signature/results.json').read_text())['voynich']
    for mode in ['eva', 'coalesced']:
        sk = B.skeletons(mode)
        for s in 'AB':
            assert d['D1'][mode][s]['within_all']['events'] == s1[mode][f'V2 {s}']['observed']['adjacencies']
            assert abs(D.gain(D.events(sk[s], 'study2'))[0] - s2[mode][s]['held_out']['edge_gain']) < 1e-12
        for s, v in d['D1'][mode].items():
            X, W = v['cross_line']['real_minus_null'], v['within_matched']['real_minus_null']
            lo, hi = v['cross_line']['real_minus_null_ci95']
            excl = lo > 0 or hi < 0
            assert v['verdict'] == ('persists' if X >= W / 2 and excl else 'vanishes' if not excl and X < W / 4 else 'intermediate')
            assert lo <= hi
    checks.append('within-segment junctions equal Study 1 adjacencies; generic model reproduces Study 2 edge gain; '
                  'verdicts follow the frozen rule; intervals ordered')
    assert d['D5']['all']['tokens'] == 34355
    checks.append('D5 token total equals the prose skeleton')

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
