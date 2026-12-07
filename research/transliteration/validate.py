#!/usr/bin/env python3
"""Study T validator (read-only). Checks the ZL hash, parser fixtures, H-side targets against Study 3,
internal consistency of the alignment tallies, a full rerun at 1e-12 relative tolerance, that no
transcription token of five or more glyphs appears in results.json, and the post-hoc supplement.
Flo's Lobster

  uv run python -B research/transliteration/validate.py --raw-dir ~/.cache/voynich-transliterations"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
import argparse, hashlib, importlib.util, json, math


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def close(a, b, path='$'):
    if isinstance(a, dict):
        assert isinstance(b, dict) and set(a) == set(b), path
        for k in a:
            close(a[k], b[k], f'{path}.{k}')
    elif isinstance(a, list):
        assert isinstance(b, list) and len(a) == len(b), path
        for i, (x, y) in enumerate(zip(a, b)):
            close(x, y, f'{path}[{i}]')
    elif isinstance(a, float) and isinstance(b, float):
        assert a == b or math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-15), (path, a, b)
    else:
        assert a == b, (path, a, b)


def strings(x):
    if isinstance(x, dict):
        for k, v in x.items():
            yield k; yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)
    elif isinstance(x, str):
        yield x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw-dir', type=Path, required=True)
    raw = ap.parse_args().raw_dir.expanduser().resolve()
    R = _load('study_t_run', HERE / 'run.py')
    checks = []
    assert hashlib.sha256((raw / R.FETCH.NAME).read_bytes()).hexdigest() == R.FETCH.SHA256
    res = json.loads((HERE / 'results.json').read_text())
    assert res['protocol_sha256'] == hashlib.sha256((HERE / 'PROTOCOL.md').read_bytes()).hexdigest()
    checks.append('ZL file and protocol hashes')
    clean = lambda body, v='primary': R.AS.clean(R.convert(body, v), 'split')
    assert clean('qo.[o:a]k<->dy<$>') == [['qo', 'ok'], ['dy']]
    assert clean('qo.[o:a]k<->dy<$>', 'alternative') == [['qo', 'ak'], ['dy']]
    assert clean('<%>ab.[a:?]c') == [['ab', 'ac']] and clean('<%>ab.[a:?]c', 'alternative') == [['ab', None]]
    assert clean('a{ikh}y.d') == [['aikhy', 'd']] and clean("a{ch'}y.d") == [[None, 'd']]
    assert clean('a@133;y.d') == [[None, 'd']] and clean('ab<!09:30>.cd') == [['ab', 'cd']]
    assert clean('ab,cd.e?f') == [['ab', 'cd', None]] and clean('ab.c!d-ef') == [['ab', 'cd'], ['ef']]
    checks.append('parser fixtures: alternatives (both versions), braces, rare-glyph codes, comments, paragraph marks, uncertain spaces, segment breaks')
    s3 = json.loads((ROOT / 'research/simulation/results.json').read_text())
    for s in 'AB':
        assert res['part2']['targets']['H'][s]['heldout'] == s3['targets'][s]['heldout']
        assert res['part2']['targets']['H'][s]['fit'] == s3['targets'][s]['fit']
    checks.append('H-side targets equal simulation/results.json exactly')
    for s, d in res['part1']['disagreement'].items():
        assert d['matches'] + d['substitutions'] + d['deletions'] == d['aligned_h_glyphs'], s
    da = res['part1']['disagreement']
    assert da['A']['loci'] + da['B']['loci'] <= da['all']['loci']
    checks.append('alignment tallies consistent (matches + substitutions + deletions = aligned H glyphs)')
    close(res, R.compute(raw))
    checks.append('full rerun equals results.json at 1e-12')
    long_tokens = {w for r in R.h_records() for s in r['segments'] for w in s if w and len(w) >= 5}
    leaked = {x for x in strings(res) if x in long_tokens}
    assert not leaked, f'{len(leaked)} transcription tokens found in results.json'
    checks.append('no transcription token of five or more glyphs in results.json')
    SUP = _load('study_t_supplement', HERE / 'supplement_study3_rescore.py')
    assert json.dumps(SUP.compute(), sort_keys=True, indent=1) + '\n' == SUP.OUT.read_text()
    checks.append('Study 3 rescoring supplement reproduced')
    print(json.dumps(dict(passed=True, checks=checks), indent=2))


if __name__ == '__main__':
    main()
