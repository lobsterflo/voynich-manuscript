#!/usr/bin/env python3
"""Read-only validator for Study 2 (checkpoint 25). Writes nothing tracked.

  uv run python -B research/signature/validate.py              # fixtures + saved results
  uv run python -B research/signature/validate.py --rerun DIR  # also full rerun into DIR

Flo's Lobster"""
import sys
sys.dont_write_bytecode = True
import argparse, gzip, json, math, pickle, subprocess
from pathlib import Path
import battery as B
import run as S

HERE, ROOT = S.HERE, S.ROOT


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


def line(page, group, fold, segments, marker='+'):
    return dict(page=page, group=group, fold=fold, marker=marker, language='A', segments=segments)


def fixtures():
    import collections as C
    assert B.entropy(C.Counter('ab')) == 1
    t = [line('p', 'g', 0, [[('a', 'b'), ('a', 'b')]])]
    f = B.fit_statistics(t)
    assert f['h1'] == 1 and f['h2_within'] == 0 and f['len_mean'] == 2 and f['len_sd'] == 0
    assert f['type_token'] == .5 and f['hapax_share'] == 0 and f['top10_share'] == 1
    assert f['slot_entropy_start'] == [0, 0, 0] and f['slot_entropy_end'] == [0, 0, 0]
    assert B.edit1(('a', 'b'), ('a', 'c')) and B.edit1(('a',), ('a', 'b')) and B.edit1(('a', 'b'), ('b',))
    assert not B.edit1(('a',), ('a',)) and not B.edit1(('a', 'b'), ('b', 'a')) and not B.edit1(('a',), ('a', 'b', 'c'))
    assert B.jsd(C.Counter('aa'), C.Counter('aa')) == 0 and abs(B.jsd(C.Counter('a'), C.Counter('b')) - 1) < 1e-12
    a, b, mid = B.line_positions(line('p', 'g', 0, [[('x',), None], [('y',), ('z',)]]))
    assert a == ('x',) and b == ('z',) and mid == [('y',)]
    obs = B.pair_counts([line('p', 'g', 0, [[('a',), ('a',), None, ('a',), ('a', 'b')]])])
    assert obs['g'] == [1, 1]
    # Single-component tokens: whole-token bigram gain must equal the checkpoint 21 edge gain.
    import random
    rng = random.Random(1)
    text = [line(f'p{i}', f'g{i}', i % 5, [[(rng.choice('abcde'),) for _ in range(rng.randint(1, 8))] + [None] +
                                            [(rng.choice('abcde'),) for _ in range(3)]]) for i in range(40)]
    assert abs(B.bigram_gain(text)[0] - B.edge_gain(text)[0]) < 1e-12
    # Layout keeps the skeleton's slots and fills certain ones in order.
    lay = B.layout(iter([('q',), ('r',), ('s',)]), [line('p', 'g', 0, [[('a',), None], [('b',), ('c',)]])])
    assert lay[0]['segments'] == [[('q',), None], [('r',), ('s',)]]
    return 'fixtures: entropy, fit statistics, edit distance, JSD, line positions, pair counts, ' \
           'bigram = edge for one-component tokens, layout'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rerun', type=Path)
    args = ap.parse_args()
    checks = [fixtures()]
    d = json.loads((HERE / 'results.json').read_text())
    for p, h in d['input_sha256'].items():
        assert S.sha(ROOT / p) == h, p
    assert d['script_sha256'] == S.sha(HERE / 'run.py')
    checks.append('input, protocol, battery and script hashes match')

    rows, _ = pickle.loads(gzip.decompress((ROOT / 'research/old_french/analysis/resume_state/voynich_segments.pkl.gz').read_bytes()))
    P = [r for r in rows if r['family'] == 'P']
    for mode in ['eva', 'coalesced']:
        sk = d['voynich'][mode]['all']['skeleton']
        assert sk['certain_tokens'] == sum(w is not None for r in P for w in r['words']) == 34355
        assert sk['uncertain_slots'] == sum(w is None for r in P for w in r['words']) == 137
        assert sk['segments'] == len(P) and sk['folio_groups'] == 99
        assert d['voynich'][mode]['A']['skeleton']['certain_tokens'] + d['voynich'][mode]['B']['skeleton']['certain_tokens'] \
            + 533 == 34355
    checks.append('skeletons reproduce the saved parse: 34,355 certain tokens, 137 uncertain slots, 4,898 segments, 99 groups')

    s1 = json.loads((ROOT / 'research/currier_edge/results.json').read_text())['voynich']
    for mode in ['eva', 'coalesced']:
        for L in 'AB':
            assert math.isclose(d['voynich'][mode][L]['held_out']['edge_gain'], s1[mode][f'V2 {L}']['observed']['gain'], rel_tol=1e-12)
    checks.append('edge_gain for A and B equals Study 1 V2 in both encodings')

    for mode in ['eva', 'coalesced']:
        for stratum, r in d['voynich'][mode].items():
            for k, v in r['held_out_ci95'].items():
                if k != 'folio_groups':
                    assert v[0] <= r['held_out'][k] <= v[1] or k in ('adjacent_repeat_ratio', 'near_repeat_ratio'), (mode, stratum, k)
                    assert v[0] <= v[1]
            assert abs(sum(r['fit']['len_hist'].values()) - 1) < 1e-12
    for stratum in 'AB':
        fl = d['french_reference'][stratum]['FR-letters']['held_out']
        assert math.isclose(fl['edge_gain'], fl['bigram_gain'], rel_tol=1e-12)
    checks.append('intervals ordered and bracket gains; length histograms sum to 1; FR-letters bigram = edge')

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
