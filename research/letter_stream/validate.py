#!/usr/bin/env python3
"""Read-only validator for Study 2d (checkpoint 29). Writes nothing tracked.

  uv run python -B research/letter_stream/validate.py              # fixtures + saved results
  uv run python -B research/letter_stream/validate.py --rerun DIR  # also full rerun into DIR

Flo's Lobster"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/signature'))
import argparse, collections as C, importlib.util, json, math, random, subprocess
_spec = importlib.util.spec_from_file_location('letter_stream_run', HERE / 'run.py')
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
    lk = S.likeness(C.Counter({'a': 3}), C.Counter({'a': 1, 'b': 2}), ['a', 'b'])
    assert math.isclose(lk['a'], math.log2(3.5 / 4) - math.log2(1.5 / 4)) and math.isclose(lk['b'], math.log2(.5 / 4) - math.log2(2.5 / 4))
    assert math.isclose(S.wcorr([(1, -1, 1), (2, -2, 3), (3, -3, 2)]), -1)
    skel = [L('p', [[('x',), ('x',), None]]), L('p', [[None]]), L('p', [[('x',)] * 5])]
    words = ['ab', 'c', 'defg', 'hi', 'j']
    text, used = S.word_aligned_letters(skel, iter(words))
    lines = [[t[0] for s in l['segments'] for t in s if t is not None] for l in text]
    assert lines == [['a', 'b'], [], ['c', 'd', 'e', 'f', 'g']] and used == 3   # breaks only between words
    ev = S.boundaries([L('p', [[('a', 'b'), ('c',), None, ('d',), ('e', 'f')]])])
    assert [(e[2][1], e[3][0], e[4]) for e in ev] == [('a', 'b', 0), ('b', 'c', 1), ('d', 'e', 1), ('e', 'f', 0)]
    rng = random.Random(4)
    toks = [tuple(rng.choice('abc')) + ('z',) for _ in range(3000)]      # 'z' always ends a token
    text = [L(f'p{i}', [toks[i * 30:(i + 1) * 30]], fold=i % 5, group=f'g{i}') for i in range(100)]
    per = S.space_model(S.boundaries(text), 'left')
    frac = 1 - sum(v[1] for v in per.values()) / sum(v[2] for v in per.values())
    assert frac > .95
    return 'fixtures: likeness smoothing, weighted correlation, word-aligned letter layout, space labelling, backoff model'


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
    d1 = json.loads((ROOT / 'research/diagnostics/results.json').read_text())['D1']
    for mode in ['eva', 'coalesced']:
        for s in 'AB':
            x = d['T1'][mode][s]
            assert math.isclose(x['mean_gain'], d1[mode][s]['within_all']['real'], rel_tol=1e-12)
            assert x['events'] == d1[mode][s]['within_all']['events']
            assert x['boundary_signature_present'] == (x['r_fwd'] < 0 and x['r_fwd_ci95'][1] < 0 and x['r_bwd'] < 0 and x['r_bwd_ci95'][1] < 0)
    for s in 'AB':
        v = d['T2'][s]
        assert v['voynich_eva_exceeds_all_languages'] == all(v['Voynich eva']['both']['fraction_removed'] > v[n]['both']['fraction_removed']
                                                          for n in S.CORPORA)
    checks.append('T1 mean held-out gain equals Study 2b within-line gain; verdicts follow the frozen rules')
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
