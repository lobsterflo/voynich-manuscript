"""Flo's Lobster — aligned-fragment learning curve; see SPARSE.md."""
from collections import Counter, defaultdict
from math import log2, prod
import json
from pathlib import Path
import platform
from random import Random
import runpy
from statistics import mean

root = Path(__file__).parent
old = runpy.run_path(str(root / 'hidden.py'))
budgets = (30, 100, 300, 1000, 10000)
soft = [.8**n * .008**(6-n) for n in range(7)]


def fit(fragments, budget):
    pairs, triples = defaultdict(Counter), defaultdict(Counter)
    expected = 0
    for d, t in fragments:
        assert len(d) == len(t) and len(d) >= 3
        expected += len(d)-2
        for x, y in zip(d, t):
            pairs[x][y] += 1
        for i in range(1, len(d)-1):
            triples[d[i-1:i+2]][t[i]] += 1
    assert sum(c.total() for c in pairs.values()) == budget
    assert sum(c.total() for c in triples.values()) == expected
    assert all(len(c) <= 2 for c in pairs.values())
    majority = {x: max(sorted(c), key=c.get) for x, c in pairs.items()}
    context = {}
    for tri, hist in triples.items():
        c = pairs[tri[1]]
        n = c.total()
        context[tri] = max(sorted(c), key=lambda y: hist[y]*n + 4*c[y])
    return majority, context


def queries(training, held):
    rows = defaultdict(Counter)
    for _, t in training:
        for a, b in zip(t, t[1:]):
            rows[a][b] += 1
    local = {x: old['normal'](rows[x]) for x in old['alphabet']}
    cache = {}
    d, t = held
    result = []
    for i in range(12, 12000, 30):
        ends = t[i-1], t[i+6]
        if ends not in cache:
            cache[ends] = old['base']['bridge']({0: local}, *ends, [0]*7)
        p = prod(local[a][b] for a, b in zip(t[i-1:i+6], t[i:i+7])) / cache[ends]
        assert 0 < p <= 1
        result.append((d[i-1:i+7], t[i:i+6], p))
    assert len(result) == 400
    return result


def predict(s, maj, ctx):
    basic = ''.join(maj.get(x, x) for x in s[1:7])
    full = ''.join(ctx.get(s[k:k+3], basic[k]) for k in range(6))
    return basic, full


def score(training, n, test):
    maj, ctx = fit(training, n)
    names = ('majority', 'B', 'displaced')
    symbols, exact, loss = Counter(), Counter(), Counter()
    unseen = 0
    for i, (s, truth, p) in enumerate(test):
        wrong = test[(i+1) % 400][0]
        guesses = (*predict(s, maj, ctx), predict(wrong, maj, ctx)[1])
        unseen += sum(x not in maj for x in s[1:7])
        loss['local'] -= log2(p)
        for k, g in zip(names, guesses, strict=True):
            hits = sum(x == y for x, y in zip(g, truth, strict=True))
            symbols[k] += hits
            exact[k] += hits == 6
            loss[k] -= log2(.5*(p+soft[hits]))
    row = {'unseen': unseen/2400}
    for k in names:
        assert 6*exact[k] <= symbols[k] <= 2000+exact[k]
        row[k+'_symbol'] = symbols[k]/2400
        row[k+'_gap'] = exact[k]/400
    row.update({k: v/2400 for k, v in loss.items()})
    for k, v in [('local', 'majority'), ('local', 'B'), ('majority', 'B'), ('displaced', 'B')]:
        row[k+'_vs_'+v] = row[k]-row[v]
    return row


def prefix(pool, n):
    chunks, tail = divmod(n, 30)
    result = pool[:chunks]
    if tail:
        d, t = pool[chunks]
        result.append((d[:tail], t[:tail]))
    assert sum(len(d) for d, _ in result) == n
    return result


def summarise(grid):
    out = {}
    for k in grid[0][0]:
        works = [mean(x[k] for x in row) for row in grid]
        draws = [mean(x[k] for x in col) for col in zip(*grid, strict=True)]
        assert abs(mean(works)-mean(draws)) < 1e-12
        out[k] = dict(avg=mean(works), work_range=[min(works), max(works)],
                      draw_range=[min(draws), max(draws)])
        if '_vs_' in k:
            out[k].update(work_wins=sum(x > 0 for x in works), draw_wins=sum(x > 0 for x in draws),
                          min_delete=min(mean(works[:i]+works[i+1:]) for i in range(15)))
    return out


def run():
    majority, context = fit([('abc', 'xyz'), ('def', 'uvw')], 6)
    assert set(context) == {'abc', 'def'} and predict('zzzzzzzz', majority, context) == ('zzzzzz',)*2
    data = [old['data'](k)[:2] for k in old['base']['short']]
    ref = json.loads((root/'hidden.json').read_text())['folds']
    grids = {n: [] for n in (*budgets, 84000)}
    folds = []
    for h, held in enumerate(data):
        train = [(d[:6000], t[:6000]) for d, t in data[:h]+data[h+1:]]
        test = queries(train, held)
        row = score(train, 84000, test)
        for k in ('majority', 'B'):
            assert round(row[k+'_symbol']*2400) == ref[h]['correct'][k]
            assert round(row[k+'_gap']*400) == ref[h]['exact'][k]
        for k in ('majority', 'B', 'local'):
            assert abs(row[k]-ref[h]['loss'][k]) < 1e-8
        grids[84000].append([row])
        folds.append((train, test))
    assert len(folds) == 15
    for h, (train, test) in enumerate(folds):
        pool = [(d[i:i+30], t[i:i+30]) for d, t in train for i in range(0, 6000, 30)]
        assert len(pool) == 2800
        for n in budgets:
            grids[n].append([])
        for draw in range(20):
            order = list(range(2800))
            Random(14162+100*h+draw).shuffle(order)
            assert len(set(order)) == 2800
            shuffled = [pool[i] for i in order]
            previous = ''
            for n in budgets:
                sample = prefix(shuffled, n)
                stream = ''.join(d for d, _ in sample)
                assert stream.startswith(previous)
                previous = stream
                grids[n][h].append(score(sample, n, test))
    return {n: summarise(grid) for n, grid in grids.items()}


if __name__ == '__main__':
    print(json.dumps(dict(author="Flo's Lobster", python=platform.python_version(),
                          platform=platform.platform(), packages='stdlib only', results=run()), indent=2))
