#!/usr/bin/env python3
"""Validator for the I1-2 plaintext check (read-only): hashes, spelling and sign-table fixtures,
line-order fixtures (opening, closing, aspect swap), permutation of every line, sealed groups
excluded, full rerun at 1e-12, and no plaintext word or transcription token in results.json.
Flo's Lobster

  uv run python -B research/program/rounds/01/i1_2_check/validate.py"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
import hashlib, importlib.util, json


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


R = _load('i1_2_run', HERE / 'run.py')
TV = _load('study_t_validate', R.ROOT / 'research/transliteration/validate.py')
TR = _load('study_t_run', R.ROOT / 'research/transliteration/run.py')


def main():
    res = json.loads((HERE / 'results.json').read_text())
    checks = []
    assert res['protocol_sha256'] == hashlib.sha256((HERE / 'PROTOCOL.md').read_bytes()).hexdigest()
    assert res['sealed_sha256'] == R.SEAL.SHA256
    checks.append('protocol and sealed-set hashes')
    cases = {'dominus': (('d', 'o', 'm', 'n', 'E0'), 'd', 0), 'amatur': (('a', 'm', 'a', 'E7'), 'a', 7),
             'rosae': (('r', 'o', 's', 'E4'), 'r', 4), 'a': (('a', 'E4'), 'a', 4), 'et': (('e', 'E6'), 'e', 6),
             'in': (('i', 'E8'), 'i', 8), 'est': (('e', 's', 'E6'), 'e', 6), 'vox': (('u', 'o', 'E9'), 'u', 9),
             'diei': (('d', 'i', 'e', 'E5'), 'd', 5), 'templum': (('t', 'e', 'm', 'l', 'E1'), 't', 1)}
    for w, want in cases.items():
        assert R.spell(w, 4) == want, (w, R.spell(w, 4))
    assert R.spell('dominus', 3)[0] == ('d', 'o', 'n', 'E0') and R.spell('dominus', 5)[0] == ('d', 'o', 'm', 'i', 'n', 'E0')
    signs, _ = R.head_table()
    assert sorted(signs) == sorted(R.CLASSES) and len(R.CLASSES) == 21 and set(signs.values()) == set(range(12))
    assert res['head_signs'] == signs
    checks.append('ending classes, stem caps, letter merging; head-sign table covers 21 classes on all 12 signs')
    assert R.order([2, 1, 4], [1, 1, 1], {6, 0}) == [1, 0, 2]                 # opening swap
    assert R.order([1, 1, 1], [1, 1, 0], {6}) == [0, 2, 1]                    # closing swap
    assert R.order([4, 4, 4, 7], [1, 1, 1, 1], {6}) == [0, 1, 3, 2]           # aspect swap
    assert R.order(list(range(14)), [1] * 14, set())[:12] == [d - 1 for d in R.DIGNITY]
    checks.append('line-order fixtures: dignity order, opening, closing and aspect swaps')
    sealed = R.SEAL.sealed_groups()
    sk = {s: [l for l in R.B.skeletons('eva')[s] if not R.SEAL.is_sealed(l['group'], sealed)] for s in 'AB'}
    assert {s: len(sk[s]) for s in 'AB'} == res['lines']
    words = R.G.plaintext('Latin', 0, 30000)
    for s in 'AB':
        text, pos = R.lay(sk[s], words, 4, signs, s), 0
        for l, out in zip(sk[s], text):
            k = sum(t is not None for seg in l['segments'] for t in seg)
            got = sorted(t for seg in out['segments'] for t in seg if t is not None)
            assert got == sorted(R.spell(w, 4)[0] for w in words[pos:pos + k]); pos += k
    checks.append('every reordered line is a permutation of its spelled words; sealed groups excluded')
    TV.close(res, R.compute())
    checks.append('full rerun equals results.json at 1e-12')
    strings = set(TV.strings(res))
    long_words = {w for r in R.REPLICATES for w in R.G.plaintext('Latin', r, 30000) if len(w) >= 5}
    long_tokens = {w for r in TR.h_records() for seg in r['segments'] for w in seg if w and len(w) >= 5}
    assert not (strings & long_words) and not (strings & long_tokens)
    checks.append('no plaintext word or transcription token of five or more letters in results.json')
    print(json.dumps(dict(passed=True, checks=checks), indent=2))


if __name__ == '__main__':
    main()
