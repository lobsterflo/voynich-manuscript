"""Flo's Lobster — paired corruption experiment. See NOISE.md."""
from collections import Counter, defaultdict
import json
from math import log2
from pathlib import Path
import platform
from random import Random
import runpy
from statistics import mean

root = Path(__file__).parent
old = runpy.run_path(str(root/'sparse.py'))
soft = old['soft']
rates = (2, 5, 10, 20)
changes = (-2, -1, 1, 2, 'insert', 'omit')


def fit(fragments):
    # Same lookup as sparse.fit, but false pairs can create degree > 2.
    pairs, triples = defaultdict(Counter), defaultdict(Counter)
    for d, t in fragments:
        assert len(d) == len(t) == 30
        for x, y in zip(d, t):
            pairs[x][y] += 1
        for i in range(1, 29):
            triples[d[i-1:i+2]][t[i]] += 1
    assert sum(c.total() for c in pairs.values()) == 600
    assert sum(c.total() for c in triples.values()) == 560
    majority = {x: max(sorted(c), key=c.get) for x, c in pairs.items()}
    context = {}
    for tri, hist in triples.items():
        c = pairs[tri[1]]
        n = c.total()
        context[tri] = max(sorted(c), key=lambda y: hist[y]*n + 4*c[y])
    return majority, context


def corrupt(s, start, width, pos, kind):
    assert 0 < start and start+width < len(s)
    if isinstance(kind, int):
        start += kind
    elif kind == 'insert':
        s = s[:pos]+s[pos-1]+s[pos:]
    else:
        assert kind == 'omit'
        s = s[:pos]+s[pos+1:]
    assert 0 <= start <= len(s)-width
    return s[start:start+width]


def score(model, donors, queries):
    hits = full = 0
    gain = extra = 0.
    for d, (_, truth, p) in zip(donors, queries, strict=True):
        basic, context = old['predict'](d, *model)
        b = sum(x == y for x, y in zip(basic, truth, strict=True))
        h = sum(x == y for x, y in zip(context, truth, strict=True))
        hits += h
        full += h == 6
        gain += log2((p+soft[h])/p)-1
        extra += log2((p+soft[h])/(p+soft[b]))
    assert 6*full <= hits <= 2000+full and gain >= -400
    return hits/2400, full/400, gain/2400, extra/2400


def mix(good, bad, k):
    return tuple(((20-k)*a+k*b)/20 for a, b in zip(good, bad))


def draw(train, held, queries, seed):
    rng = Random(seed)
    pool = [(w, i) for w in range(14) for i in range(176)]
    rng.shuffle(pool)
    used = set(pool[:20])
    clean, wrong, guards = [], [], []
    for w, i in pool[:20]:
        d, t = train[w]
        j = rng.choice([j for j in range(176) if (w, j) not in used])
        used.add((w, j))
        a, b = 34*i+2, 34*j+2
        guards.append(d[a-2:a+32])
        clean.append((d[a:a+30], t[a:a+30]))
        wrong.append((d[b:b+30], t[a:a+30]))
    assert len(used) == 40
    train_site = [rng.randrange(30) for _ in clean]
    test_site = [rng.randrange(6) for _ in queries]
    model = fit(clean)
    assert model == old['fit'](clean, 600)
    donors = [s for s, _, _ in queries]
    displaced = donors[1:]+donors[:1]
    good = score(model, donors, queries)
    bad = score(model, displaced, queries)
    results = {'clean': good}
    for k in rates:
        m = fit(wrong[:k]+clean[k:])
        a = score(m, donors, queries)
        b = score(m, displaced, queries)
        name = f'wrong{5*k}'
        results[name+'/train'] = a
        results[name+'/test'] = mix(good, bad, k)
        results[name+'/both'] = mix(a, b, k)
    for kind in changes:
        m = fit([(corrupt(g, 2, 30, 2+p, kind), t)
                 for g, p, (_, t) in zip(guards, train_site, clean, strict=True)])
        shifted = [corrupt(held[0][i-3:i+9], 2, 8, 3+p, kind)
                   for i, p in zip(range(12, 12000, 30), test_site, strict=True)]
        name = str(kind)
        results[name+'/train'] = score(m, donors, queries)
        results[name+'/test'] = score(model, shifted, queries)
        results[name+'/both'] = score(m, shifted, queries)
    assert len(results) == 31
    return results, clean


def aggregate(grid):
    row = {}
    for i, label in enumerate(('symbol', 'exact', 'gain', 'extra')):
        works = [mean(cell[i] for cell in line) for line in grid]
        draws = [mean(cell[i] for cell in col) for col in zip(*grid, strict=True)]
        assert len(works) == 15 and len(draws) == 20 and abs(mean(works)-mean(draws)) < 1e-12
        row[label] = mean(works)
        if i >= 2:
            floor = .10 if i == 2 else .01
            w, d = sum(x > 0 for x in works), sum(x > 0 for x in draws)
            low = min(mean(works[:j]+works[j+1:]) for j in range(15))
            row[label+'_checks'] = dict(work_wins=w, draw_wins=d, min_delete=low,
                                       passed=mean(works) >= floor and w >= 12 and d >= 18 and low > 0)
    return row


def run():
    s = 'abcdefghijkl'
    assert [corrupt(s, 2, 8, 3, k) for k in changes] == [
        'abcdefgh', 'bcdefghi', 'defghijk', 'efghijkl', 'ccdefghi', 'cefghijk']
    assert corrupt(s, 2, 8, 8, 'insert') == 'cdefghhi'
    assert corrupt(s, 2, 8, 8, 'omit') == 'cdefghjk'
    data = [old['old']['data'](k)[:2] for k in old['old']['base']['short']]
    grids = defaultdict(lambda: [[] for _ in data])
    for h, held in enumerate(data):
        train = [(d[:6000], t[:6000]) for d, t in data[:h]+data[h+1:]]
        queries = old['queries'](train, held)
        for r in range(20):
            result, clean = draw(train, held, queries, 14164+100*h+r)
            if r == 0:
                check = old['score'](clean, 600, queries)
                for v, label in zip(result['clean'], ('B_symbol','B_gap','local_vs_B','majority_vs_B')):
                    assert abs(v-check[label]) < 1e-8
            for name, values in result.items():
                grids[name][h].append(values)
    return {name: aggregate(grid) for name, grid in grids.items()}


if __name__ == '__main__':
    print(json.dumps(dict(author="Flo's Lobster", python=platform.python_version(),
                          platform=platform.platform(), packages='stdlib only', results=run()), indent=2))
