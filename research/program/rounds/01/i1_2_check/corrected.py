"""Checkpoint 40 correction: classify endings before folding letters. Flo's Lobster.

Use a new output path only. No changes to the frozen protocol or original run.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R


def spell(word, cap):
    # The original fallback treats y as a consonant because it expected folded input.
    k, n = (5, 1) if word.endswith('y') else R.ending(word)
    stem = word[:-n] or word[0]
    if len(stem) > cap:
        stem = stem[:cap - 1] + stem[-1]
    return tuple(stem.translate(R.MERGE)) + (f'E{k}',), word[0].translate(R.MERGE), k


def lay(skeleton, words, cap, signs, stratum, reorder=True):
    source = iter(words)
    out = []
    for line in skeleton:
        segs = line['segments']
        chunk = [spell(next(source), cap) for seg in segs for token in seg if token is not None]
        order = list(range(len(chunk)))
        if reorder:
            order = R.order([signs[h] for _, h, _ in chunk], [t for _, _, t in chunk], R.FORBIDDEN[stratum])
        assert sorted(order) == list(range(len(chunk)))
        it = iter(chunk[i][0] for i in order)
        out.append(dict(line, segments=[[None if t is None else next(it) for t in seg] for seg in segs]))
    return out


def compute():
    sealed = R.SEAL.sealed_groups()
    all_lines = R.B.skeletons('eva')
    sk = {s: [l for l in all_lines[s] if not R.SEAL.is_sealed(l['group'], sealed)] for s in 'AB'}
    assert all(not R.SEAL.is_sealed(l['group'], sealed) for lines in sk.values() for l in lines)
    need = max(sum(t is not None for l in sk[s] for seg in l['segments'] for t in seg) for s in 'AB')
    signs, freq = R.head_table()
    targets = {s: R.stats(sk[s]) for s in 'AB'}
    words = {r: R.G.plaintext('Latin', r, need) for r in R.REPLICATES}
    configs = {f'cap{c}': (c, True) for c in R.CAPS}
    configs['control_cap4_no_reorder'] = (4, False)
    results = {}
    for name, (cap, reorder) in configs.items():
        results[name] = {s: R.summary([R.stats(lay(sk[s], words[r], cap, signs, s, reorder))
                                      for r in R.REPLICATES], targets[s]) for s in 'AB'}
    passing = [n for n in configs if n.startswith('cap') and all(results[n][s]['passes'] for s in 'AB')]
    return dict(authorship="Flo's Lobster", study='I1-2 plaintext check / checkpoint 40 / ending-first',
                protocol_sha256=hashlib.sha256((HERE / 'PROTOCOL.md').read_bytes()).hexdigest(),
                sealed_sha256=R.SEAL.SHA256, environment=dict(python=R.platform.python_version(), numpy=R.np.__version__),
                lines={s:len(sk[s]) for s in 'AB'}, head_signs=signs, initial_letter_counts=freq,
                targets=targets, results=results, passing_caps=passing,
                verdict='goes to design and screening' if passing else 'stops')


def check_output(result):
    # No free text at ANY length: only fixed schema keys, metadata and enumerations.
    # A Latin word can coincide with a schema label; do not treat labels as data.
    raw = (HERE / 'results.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == 'e648accbb2ed34b87740e9fb407147ac8734d478665636bfde7dd6730a3ad74b'
    schema = json.loads(raw)
    schema['study'] += ' / ending-first'
    caps = [k for k in ('cap3', 'cap4', 'cap5') if all(result['results'][k][s]['passes'] for s in 'AB')]
    schema['passing_caps'] = caps
    schema['verdict'] = 'goes to design and screening' if caps else 'stops'

    def check(value, sample):
        assert type(value) is type(sample)
        if isinstance(sample, dict):
            assert value.keys() == sample.keys()
            for k, v in sample.items():
                check(value[k], v)
        elif isinstance(sample, list):
            assert len(value) == len(sample)
            for x, y in zip(value, sample):
                check(x, y)
        elif isinstance(sample, str):
            assert value == sample
    check(result, schema)
    json.dumps(result, allow_nan=False)


def fixtures():
    for word, want in [('bys', ('b','i','E9')), ('by', ('b','E5')), ('bv', ('b','E9')),
                       ('bvm', ('b','u','E8')), ('bvs', ('b','u','E9')), ('bjs', ('b','i','E9')),
                       ('amatur', ('a','m','a','E7')), ('a', ('a','E4')), ('dominus', ('d','o','m','n','E0'))]:
        assert spell(word, 4)[0] == want
    assert spell('dominus', 3)[0] == ('d','o','n','E0')
    assert spell('dominus', 5)[0] == ('d','o','m','i','n','E0')
    assert R.order([2,1,4], [1,1,1], {6,0}) == [1,0,2]
    assert R.order([1,1,1], [1,1,0], {6}) == [0,2,1]
    assert R.order([4,4,4,7], [1,1,1,1], {6}) == [0,1,3,2]
    old = json.loads((HERE / 'results.json').read_bytes())
    signs = old['head_signs']
    assert set(signs) == set(R.CLASSES) and set(signs.values()) == set(range(12))
    skeleton = [{'segments': [[1, None], [1, 1]]}, {'segments': [[None]]}]
    for s in 'AB':
        for cap in R.CAPS:
            words = ['bys', 'by', 'amatur']
            x, y = lay(skeleton, words, cap, signs, s)
            assert x['segments'][0][1] is None and y['segments'] == [[None]]
            assert sorted(t for seg in x['segments'] for t in seg if t) == sorted(spell(w, cap)[0] for w in words)
    old['study'] += ' / ending-first'
    check_output(old)
    for leak in ('a', 'et', 'abcde'):
        old['targets']['A']['H2_order'] = leak
        try:
            check_output(old)
        except AssertionError:
            continue
        raise AssertionError('free text accepted')


def main():
    if not __debug__:
        raise RuntimeError('assertions required')
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--fixtures-only', action='store_true')
    mode.add_argument('--output', type=Path)
    mode.add_argument('--validate', type=Path)
    args = parser.parse_args()
    fixtures()
    if args.fixtures_only:
        print('PASS: fixtures only; no manuscript inputs or scoring')
        return
    fresh = compute()
    check_output(fresh)
    if args.output:
        with args.output.open('x') as out:
            out.write(json.dumps(fresh, sort_keys=True, indent=1, allow_nan=False) + '\n')
    else:
        saved = json.loads(args.validate.read_bytes())
        check_output(saved)
        R._load('study_t_validate', R.ROOT / 'research/transliteration/validate.py').close(saved, fresh)
        print('PASS: corrected rerun, schema, spelling, permutation and exclusion checks')


if __name__ == '__main__':
    main()
