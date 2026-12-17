"""Flo's Lobster — aggregate-only development preview. See PREVIEW.md."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
import importlib.util
import json
from math import log2, prod
from pathlib import Path
import platform
from random import Random
import sys
from string import ascii_lowercase as ABC

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = 'research/line_openings/results.json'
PIN = '1c60d385f2d6385515991e2d957740892ffc447940314f4c1a8cfcd0fccec260'
API = 'research/program/seal.py'
DATA = 'research/results/H_records.jsonl'
GROUPS = 'research/old_french/analysis/resume_state/voynich_segments.pkl.gz'
SEED = 14175
ARMS = ('literal', 'structure')
CONTROLS = ('fragment', 'chain', 'copy')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def frames(segment):
    text = flags = ''
    for w in segment:
        if w is None:
            text = flags = ''
            continue
        assert w and all(x in ABC for x in w)
        text += w
        flags += '1'+'0'*(len(w)-1)
        while len(text) >= 12:
            yield text[:12], flags[:12]
            text, flags = text[12:], flags[12:]


def collect(records, pages, allowed):
    by_group = {g: [] for g in allowed}
    certain = 0
    for row in records:
        if not row['kind'].startswith('P'):
            continue
        group = pages[row['page']][0]
        if group not in allowed:
            continue
        for segment in row['segments']:
            certain += sum(len(w) for w in segment if w is not None)
            by_group[group].extend(frames(segment))
    return by_group, certain


def load():
    # Never invoke the draw CLI, accept alternate lists, or open records on failure.
    if not (Path.home()/'.cache/voynich-sealed/sealed.json').is_file():
        raise SystemExit('BLOCKED: original exclusion file absent; no transcription opened.')
    assert digest(ROOT/MANIFEST) == PIN
    hashes = json.loads((ROOT/MANIFEST).read_text())['sha256']
    for name in (API, 'research/signature/battery.py', 'research/old_french/edge_calibration/run.py'):
        assert digest(ROOT/name) == hashes[name]
    import numpy as np
    assert np.__version__ == '2.4.6'
    spec = importlib.util.spec_from_file_location('preview_filter', ROOT/API)
    api = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(api)
    excluded = api.sealed_groups()
    assert len(excluded) == 21
    assert digest(ROOT/GROUPS) == hashes[GROUPS]
    pages = api.B.page_groups()
    groups = {g for g, _ in pages.values()}
    allowed = {g for g in groups if not api.is_sealed(g, excluded)}
    assert len(groups) == 102 and len(allowed) == len(groups)-len(excluded)
    assert digest(ROOT/DATA) == hashes[DATA]
    with (ROOT/DATA).open() as source:
        rows, certain = collect(map(json.loads, source), pages, allowed)
    return rows, certain, np.__version__


def distribution(hist):
    z = hist.total()+13
    return {x: (hist[x]+.5)/z for x in ABC}


def fit(train):
    edges, initial = defaultdict(Counter), defaultdict(Counter)
    for _, text, bits in train:
        initial[bits[0]][text[0]] += 1
        for x, y, b in zip(text, text[1:], bits[1:]):
            edges[b, x][y] += 1
    return ({(b, x): distribution(edges[b, x]) for b in '01' for x in ABC},
            {b: distribution(initial[b]) for b in '01'})


def bridge(t):
    @lru_cache(None)
    def forward(x, bits):
        if not bits:
            return {x: 1.}
        prev = forward(x, bits[:-1])
        out = {y: sum(w*t[bits[-1], a][y] for a, w in prev.items()) for y in ABC}
        assert abs(sum(out.values())-1) < 1e-10
        return out
    def score(text, bits):
        p = prod(t[bits[i], text[i-1]][text[i]] for i in range(4, 9))
        return p/forward(text[3], bits[4:9])[text[8]]
    return score


def chunks(text, bits):
    cuts = [0]+[i for i in range(1, 12) if bits[i] == '1']+[12]
    return [text[i:j] for i, j in zip(cuts, cuts[1:])]


def control(block, mode, generator, rng):
    if mode == 'fragment':
        pool = defaultdict(list)
        parts = [chunks(s, b) for _, s, b in block]
        for row in parts:
            for w in row:
                pool[len(w)].append(w)
        for values in pool.values():
            rng.shuffle(values)
        return [(g, ''.join(pool[len(w)].pop() for w in row), b)
                for (g, _, b), row in zip(block, parts, strict=True)]
    t, initial = generator
    result = []
    for g, _, bits in block:
        s = ''
        for i, b in enumerate(bits):
            weights = t[b, s[-1]] if s else initial[b]
            if mode == 'copy' and i >= 4 and rng.random() < .5:
                s += s[-4]
            else:
                s += rng.choices(ABC, weights=list(weights.values()))[0]
        result.append((g, s, bits))
    return result


def visible(s):
    return s[:4]+s[8:]


def pattern(s):
    ids = {}
    return tuple(ids.setdefault(x, len(ids)) for x in s)


def index(flanks):
    exact, holes, shapes = (defaultdict(list) for _ in range(3))
    for i, s in enumerate(flanks):
        exact[s].append(i)
        shapes[pattern(s)].append(i)
        for j in range(8):
            holes[j, s[:j]+s[j+1:]].append(i)
    return exact, holes, shapes


def locks(q, flanks, idx):
    exact, holes, shapes = idx
    matches = exact.get(q, ())
    if not matches:
        matches = {i for j in range(8) for i in holes.get((j, q[:j]+q[j+1:]), ())}
    literal = (next(iter(matches)), None) if len(matches) == 1 else None
    eligible = len(set(q)) <= 6
    candidates = shapes.get(pattern(q), ()) if eligible else ()
    structural = None
    if len(candidates) == 1:
        i = candidates[0]
        mapping = dict(zip(flanks[i], q, strict=True))
        if sum(x != y for x, y in mapping.items()) >= 2:
            structural = (i, mapping)
    return (literal, structural), eligible


def alternatives(donors):
    buckets = defaultdict(list)
    for i, (_, _, b) in enumerate(donors):
        buckets[b[4:9]].append(i)
    return {i: j for group in buckets.values() for i, j in zip(group, group[1:]+group[:1])}


def forecast(s, mapping):
    return s if mapping is None else ''.join(mapping.get(x, '?') for x in s)


def gain(guess, truth, local):
    if guess == '????':
        return 0.
    d = prod(1/26 if a == '?' else .8 if a == b else .008 for a, b in zip(guess, truth, strict=True))
    result = (log2(1+d/local)-1)/4
    assert result >= -.25
    return result


def compare(s, alt, mapping, truth, local):
    a, b = forecast(s, mapping), forecast(alt, mapping)
    literal = ''.join(x if y != '?' else '?' for x, y in zip(s, a))
    # Both sides of the displacement contrast use identical mapped support.
    keep = [x != '?' and y != '?' for x, y in zip(a, b)]
    def restrict(z):
        return ''.join(x if k else '?' for x, k in zip(z, keep))
    score = gain(a, truth, local)
    return dict(gain=score, mapped=4-a.count('?'), informative=int(a != '????'),
                common=sum(keep), copy_delta=score-gain(literal, truth, local),
                swap_delta=gain(restrict(a), truth, local)-gain(restrict(b), truth, local))


def search(train, donors, queries, totals):
    score = bridge(fit(train)[0])
    flanks = [visible(s) for _, s, _ in donors]
    idx = index(flanks)
    swap = alternatives(donors)
    for group, text, bits in queries:
        chosen, eligible = locks(visible(text), flanks, idx)
        for arm, lock in zip(ARMS, chosen):
            c, hit_groups = totals[arm]
            c['queries'] += 1
            c['eligible'] += int(arm == 'literal' or eligible)
            if lock is None:
                continue
            i, mapping = lock
            j = swap[i]
            hit_groups.add(group)
            c['accepted'] += 1
            c['singleton'] += int(i == j)
            c['same_shape'] += int(donors[i][2][4:9] == bits[4:9])
            c.update(compare(donors[i][1][4:8], donors[j][1][4:8], mapping, text[4:8], score(text, bits)))


def split(rows):
    groups = sorted(rows, key=str)
    rng = Random(SEED)
    rng.shuffle(groups)
    blocks = []
    for i in range(3):
        pool = [(g, s, b) for g in groups[i::3] for s, b in rows[g]]
        sample = rng.sample(pool, min(1200, len(pool)))
        assert len({g for g, _, _ in sample}) >= 5
        blocks.append(sample)
    return blocks


def trial(blocks, mode, rep):
    totals = {a: (Counter(), set()) for a in ARMS}
    for i in range(3):
        roles = blocks[i:]+blocks[:i]
        if mode:
            generator = fit(roles[0])
            rng = Random(f'{SEED}/{mode}/{rep}/{i}')
            roles = [control(role, mode, generator, rng) for role in roles]
        search(*roles, totals)
    return totals


def analyse(rows, certain, repetitions=19):
    blocks = split(rows)
    actual = trial(blocks, None, 0)
    out = {'certain_components': certain, 'complete_frames': sum(map(len, rows.values())),
           'sampled_frames': sum(map(len, blocks)), 'arms': {}}
    tests = {k: [trial(blocks, k, i) for i in range(repetitions)] for k in CONTROLS}
    for arm, (c, groups) in actual.items():
        n, a = c['queries'], c['accepted']
        detail = dict(queries=n, eligible=c['eligible'], accepted=a, rate=a/n,
                      breadth_ok=len(groups) >= 5, controls={})
        for name, results in tests.items():
            detail['controls'][name] = [dict(rate=z[arm][0]['accepted']/n, gain=z[arm][0]['gain']/n)
                                        for z in results]
        if len(groups) >= 5:
            detail.update({k: c[k] for k in ('singleton','same_shape','mapped','common','informative')})
            for k in ('gain','copy_delta','swap_delta'):
                detail[k] = dict(all_queries=c[k]/n, accepted_only=c[k]/a)
            detail['discussion_only'] = (a >= 30 and c['swap_delta'] > 0 and c['gain'] > 0
                and (arm == 'literal' or c['copy_delta'] > 0)
                and all(c['gain']/n > z['gain'] for values in detail['controls'].values() for z in values))
        else:
            detail['discussion_only'] = False
        out['arms'][arm] = detail
    return out


def check():
    pages = {'open': (1, 0), 'excluded': (2, 0)}
    rec = [{'page': 'excluded', 'kind': 'P'}, {'page':'open','kind':'P',
           'segments': [['a'*8, None, 'b'*8], ['c'*6], ['d'*6], ['abcdef', 'ghijkl']]}]
    rows, n = collect(rec, pages, {1})
    assert n == 40 and rows == {1: [('abcdefghijkl', '100000100000')]}
    q = 'abcdabcd'
    assert locks(q, [q,q], index([q,q]))[0] == (None,None)
    flanks = ['wxyzwxyz','abcxabcd']
    chosen = locks(q, flanks, index(flanks))[0]
    assert chosen[0] == (1,None) and chosen[1] == (0,dict(zip('wxyz','abcd')))
    for x in ('abcd','yyyy'):
        assert locks(visible('abcd'+x+'abcd'), flanks, index(flanks))[0] == chosen
    assert compare('klmw','klmx',chosen[1][1],'efgh',.25**4)['copy_delta'] == 0
    assert gain('????','aaaa',.01) == 0 and abs(.8+25*.008-1)<1e-12
    t = {(b,x): distribution(Counter()) for b in '01' for x in ABC}
    assert abs(bridge(t)('abcdefghijkl','0'*12)-26**-4)<1e-12
    rng = Random(21)
    toy = {i:[(''.join(rng.choices('abcdef',k=12)), '100010001000') for _ in range(8)] for i in range(21)}
    assert analyse(toy, 2016, 2) == analyse(toy, 2016, 2)
    print('Invented fixtures passed. No manuscript inputs used.')


if __name__ == '__main__':
    if not __debug__ or platform.python_version() != '3.12.3' or platform.python_implementation() != 'CPython':
        raise SystemExit('Requires pinned CPython 3.12.3 with assertions enabled.')
    parser = argparse.ArgumentParser()
    parser.add_argument('--development', action='store_true')
    args = parser.parse_args()
    if not args.development:
        check()
    else:
        try:
            rows, certain, numpy = load()
            output = analyse(rows, certain)
            output.update(author="Flo's Lobster", python=platform.python_version(), numpy=numpy,
                          platform=platform.platform(), script=digest(Path(__file__)), manifest=PIN)
            print(json.dumps(output, sort_keys=True, indent=2, allow_nan=False))
        except Exception:
            raise SystemExit('BLOCKED: input, filter, coverage or validation failed. No results released.') from None
