"""Flo's Lobster — blinded local alignment, REALIGN.md. Zero-based coordinates."""
from collections import Counter, defaultdict
import json
from math import log2, prod
from pathlib import Path
import platform
from random import Random
import runpy
from statistics import mean

root = Path(__file__).parent
noise = runpy.run_path(str(root/'noise.py'))
old = noise['old']
shifts = range(-2, 3)
paths = [(a, b) for a in range(5) for b in range(5) if abs(a-b) <= 1]
conditions = ('clean', '-2', '-1', '1', '2', 'insert', 'omit', 'wrong', 'mixed')


def training(train, seed):
    rng = Random(seed)
    pool = [(w, i) for w in range(14) for i in range(176)]
    rng.shuffle(pool)
    used = set(pool[:20])
    fragments = []
    for w, i in pool[:20]:
        d, t = train[w]
        # Consume the old wrong-block and training-site draws, keeping training clean.
        j = rng.choice([j for j in range(176) if (w, j) not in used])
        used.add((w, j))
        a = 34*i+2
        fragments.append((d[a:a+30], t[a:a+30]))
    for _ in fragments:
        rng.randrange(30)
    return old['fit'](fragments, 600), [12+rng.randrange(6) for _ in range(400)]


def window(frame, kind, site):
    if kind in ('insert', 'omit'):
        return noise['corrupt'](frame, 2, 26, site, kind), (0, 1 if kind == 'insert' else -1)
    off = 0 if kind in ('clean', 'wrong') else int(kind)
    return frame[2+off:28+off], (-off, -off)


def lock(left, right, donor_left, donor_right, table):
    # Only two 4-symbol targets, two 8-symbol flanks and a learned lookup.
    def scores(x, y):
        decoded = ''.join(table.get(c, c) for c in y)
        return [sum(a == b for a, b in zip(x, decoded[j:j+4])) for j in range(5)]
    l, r = scores(left, donor_left), scores(right, donor_right)
    def choose(options):
        high, best = 5, None
        for i, j in options:
            value = l[i]+r[j]
            if value > high:
                high, best = value, (i-2, j-2)
            elif value == high:
                best = None
        return best
    return choose([(i, i) for i in range(5)]), choose(paths)


def forecast(w, path, model):
    a, b = path
    s = w[9+a:17+b]
    assert len(s) == 8+b-a
    maj, ctx = model
    raw = ''.join(ctx.get(s[i-1:i+2], maj.get(s[i], s[i])) for i in range(1, len(s)-1))
    if a == b:
        return raw, [raw]
    if b > a:
        candidates = [raw[:i]+raw[i+1:] for i in range(6)]
    else:
        candidates = [raw[:i]+'?'+raw[i:] for i in range(6)]
    def mode(col):
        votes = Counter(col)
        votes.pop('?', None)
        return max(sorted(votes), key=votes.get)
    return ''.join(map(mode, zip(*candidates, strict=True))), candidates


def probability(candidates, answer):
    if len(candidates) == 1:
        return old['soft'][sum(x == y for x, y in zip(candidates[0], answer, strict=True))]
    return sum(prod(1/26 if a == '?' else .8 if a == b else .008
                    for a, b in zip(c, answer, strict=True)) for c in candidates)/len(candidates)


def evaluate(w, visible, model, expected, truth, local, totals):
    fixed, full = lock(*visible, w[:8], w[18:], model[0])
    rules = {'raw': (0, 0), 'fixed': fixed, 'full': full}
    if expected is not None:
        rules['oracle'] = expected
    # Lock every choice before reading the middle. Score after forecasts are built.
    predictions = {p: forecast(w, p, model) for p in set(rules.values()) if p is not None}
    for arm, path in rules.items():
        if path is None:
            continue
        guess, candidates = predictions[path]
        p = probability(candidates, truth)
        hits = sum(a == b for a, b in zip(guess, truth, strict=True))
        totals[arm+'_symbol'] += hits/6
        totals[arm+'_exact'] += int(hits == 6)
        totals[arm+'_gain'] += (log2(1+p/local)-1)/6
        totals[arm+'_accept'] += 1
        if expected is not None:
            totals[arm+'_correct'] += int(path == expected)


def draw(train, held, queries, h, r):
    model, sites = training(train, 14164+100*h+r)
    jitter = ['-1', '1', 'clean', 'clean']*100
    Random(14166+100*h+r).shuffle(jitter)
    donor, target = held
    totals = {k: Counter() for k in conditions}
    for i, (_, truth, local) in enumerate(queries):
        a = i*30
        frame = donor[a:a+30]
        visible = target[a+4:a+8], target[a+22:a+26]
        for k in conditions:
            j = (a+30) % 12000
            w, expected = window(donor[j:j+30] if k == 'wrong' else frame,
                                 jitter[i] if k == 'mixed' else k, sites[i])
            evaluate(w, visible, model, None if k == 'wrong' else expected, truth, local, totals[k])
    return totals


def summarise(grid, kind):
    result = {}
    for arm in ('raw', 'fixed', 'full', 'oracle'):
        if kind == 'wrong' and arm == 'oracle':
            continue
        for metric in ('symbol', 'exact', 'gain', 'accept', 'correct'):
            if kind == 'wrong' and metric == 'correct':
                continue
            key = arm+'_'+metric
            result[key] = mean(cell[key] for row in grid for cell in row)/400
        assert result[arm+'_gain'] >= -1/6 and result[arm+'_exact'] <= result[arm+'_symbol']+1e-10
    for other in ('raw', 'fixed'):
        for m, floor in [('gain', .10), ('exact', .05)]:
            delta = [[(cell['full_'+m]-cell[other+'_'+m])/400 for cell in line] for line in grid]
            works = list(map(mean, delta))
            draws = list(map(mean, zip(*delta, strict=True)))
            assert len(works) == 15 and len(draws) == 20
            minimum = min(mean(works[:i]+works[i+1:]) for i in range(15))
            w, d = sum(x > 0 for x in works), sum(x > 0 for x in draws)
            result['vs_'+other+'_'+m] = dict(avg=mean(works), work_wins=w, draw_wins=d,
                min_delete=minimum, passed=mean(works) >= floor and w >= 12 and d >= 18 and minimum > 0)
    return result


def fixtures():
    assert len(paths) == 13
    frame = 'abcdefghijklmnopqrstuvwxyzABCD'
    for kind in conditions[:-1]:
        for site in range(12, 18):
            encoded, (a, b) = window(frame, kind, site)
            coords = [frame.index(c) for c in encoded]
            assert not set(coords[:8]+coords[18:]) & set(range(12, 18))
            assert coords[2+a:6+a] == list(range(4, 8)) and coords[20+b:24+b] == list(range(22, 26))
            w, path = window(frame, kind, site)
            assert lock(frame[4:8], frame[22:26], w[:8], w[18:], {})[1] == path
            guess, candidates = forecast(w, path, ({}, {}))
            assert all(len(c) == 6 for c in candidates)
            want = frame[12:18]
            if kind == 'omit':
                want = want[:site-12]+'?'+want[site-11:]
            assert want in candidates
            for c in candidates:
                assert abs(prod(sum(1/26 if a == '?' else .8 if a == x else .008 for x in old['old']['alphabet']) for a in c)-1) < 1e-10
    assert lock('aaaa', 'aaaa', 'aaaaaaaa', 'aaaaaaaa', {}) == (None, None)


def run():
    fixtures()
    data = [old['old']['data'](k)[:2] for k in old['old']['base']['short']]
    grid = {k: [[] for _ in data] for k in conditions}
    for h, held in enumerate(data):
        train = [(d[:6000], t[:6000]) for d, t in data[:h]+data[h+1:]]
        queries = old['queries'](train, held)
        for r in range(20):
            for k, totals in draw(train, held, queries, h, r).items():
                grid[k][h].append(totals)
    rows = {k: summarise(v, k) for k, v in grid.items()}
    prior = json.loads((root/'noise.json').read_text())['results']
    for k in conditions[:-1]:
        earlier = prior['clean' if k == 'clean' else 'wrong100/test' if k == 'wrong' else k+'/test']
        for m in ('symbol', 'exact', 'gain'):
            assert abs(earlier[m]-rows[k]['raw_'+m]) < 1e-8
    return rows


if __name__ == '__main__':
    print(json.dumps(dict(author="Flo's Lobster", python=platform.python_version(),
                          platform=platform.platform(), packages='stdlib only', results=run()), indent=2))
