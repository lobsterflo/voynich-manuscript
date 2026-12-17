"""Flo's Lobster — paired candidate banks; see BANK.md."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
import json
from math import log2, prod
from pathlib import Path
import platform
from random import Random
import runpy
from statistics import mean
from string import ascii_lowercase as letters

root = Path(__file__).parent
prior = runpy.run_path(str(root/'realign.py'))
old = prior['old']
paths = prior['paths']


def bridge(t):
    alphabet = sorted(t)

    @lru_cache(None)
    def steps(origin, reverse):
        rows = [{origin: 1.}]
        for _ in range(7):
            rows.append({x: sum(p*(t[x][y] if reverse else t[y][x])
                                for y, p in rows[-1].items()) for x in alphabet})
        return rows

    @lru_cache(None)
    def local(left, right):
        f, b = steps(left, False), steps(right, True)
        z = f[7][right]
        assert abs(b[7][left]-z) < 1e-12 and z > 0
        rows = [{x: f[i][x]*b[7-i][x]/z for x in alphabet} for i in range(1, 7)]
        assert all(abs(sum(row.values())-1) < 1e-10 for row in rows)
        return rows, z
    return local


def readout(marginals, candidates):
    result = ''
    for loc, col in zip(marginals, zip(*candidates, strict=True), strict=True):
        votes = Counter(col)
        probs = {x: .5*(loc[x] + (.792*votes[x]+.008*(len(col)-votes['?'])+
                                  votes['?']/26)/len(col)) for x in letters}
        assert abs(sum(probs.values())-1) < 1e-10
        result += max(letters, key=probs.get)
    return result


def index(flanks, table):
    # One posting per matching position and side shift. Only guarded flanks enter.
    postings = defaultdict(list)
    for j, pair in enumerate(flanks):
        for side, s in enumerate(pair):
            assert len(s) == 8
            for shift in range(5):
                for p, x in enumerate(s[shift:shift+4]):
                    postings[side, p, table.get(x, x)].append(5*j+shift)
    return postings


def scores(visible, postings, size):
    sides = []
    for side, flank in enumerate(visible):
        counts = [0]*(5*size)
        for p, x in enumerate(flank):
            for k in postings.get((side, p, x), ()):
                counts[k] += 1
        sides.append(counts)
    return sides


def lock(sides, bank):
    l, r = sides
    high, best = 5, None
    for j in bank:
        k = 5*j
        # A score >=6 requires >=2 of four on each side.
        if max(l[k:k+5]) < 2 or max(r[k:k+5]) < 2:
            continue
        for i, h in paths:
            v = l[k+i]+r[k+h]
            if v > high:
                high, best = v, (j, (i-2, h-2))
            elif v == high:
                best = None
    return high, best


def fixtures():
    prior['fixtures']()
    t = {'a': {'a': .7, 'b': .3}, 'b': {'a': .1, 'b': .9}}
    m, z = bridge(t)('a', 'b')
    dist = {}
    for seq in product('ab', repeat=6):
        s = 'a'+''.join(seq)+'b'
        dist[seq] = prod(t[x][y] for x, y in zip(s, s[1:]))
    assert abs(sum(dist.values())-z) < 1e-12
    for i, row in enumerate(m):
        assert abs(row['a']-sum(v for seq, v in dist.items() if seq[i] == 'a')/z) < 1e-12
    before, cand = prior['forecast']('x'*10+'abdef'+'x'*11, (0, -1), ({}, {}))
    loc = [{x: float(x == y) for x in letters} for y in 'abcdef']
    assert before == 'abddef' and readout(loc, cand) == 'abcdef'
    rng = Random(14171)
    for _ in range(100):
        fs = [[''.join(rng.choices('abcd', k=8)) for _ in range(2)] for _ in range(9)]
        vis = (fs[0][0][2:6], fs[0][1][2:6])
        idx = index(fs, {})
        for bank in (list(range(9)), list(range(1, 9))):
            ref = [(sum(a == b for a, b in zip(vis[0]+vis[1], fs[j][0][i:i+4]+fs[j][1][h:h+4])),
                    (j, (i-2, h-2))) for j in bank for i, h in paths]
            high = max(5, max(v for v, _ in ref))
            top = [a for v, a in ref if v == high and v >= 6]
            expected = (high, top[0] if len(top) == 1 else None)
            s = scores(vis, idx, 9)
            assert lock(s, bank) == lock(s, reversed(bank)) == expected
    assert lock(scores(('aaaa', 'aaaa'), index([('aaaaaaaa', 'aaaaaaaa')]*2, {}), 2), [0, 1]) == (8, None)


def measure(w, path, model, loc, answer, p):
    direct, candidates = prior['forecast'](w, path, model)
    fixed = readout(loc, candidates)
    gain = (log2(1+prior['probability'](candidates, answer)/p)-1)/6
    assert gain >= -1/6
    return dict(gain=gain, old_symbol=sum(a == b for a, b in zip(direct, answer))/6,
                old_exact=int(direct == answer), symbol=sum(a == b for a, b in zip(fixed, answer))/6,
                exact=int(fixed == answer))


def fold(train, held, h):
    counts = defaultdict(Counter)
    for _, t in train:
        for a, b in zip(t, t[1:]):
            counts[a][b] += 1
    transitions = {x: old['old']['normal'](counts[x]) for x in letters}
    local = bridge(transitions)
    queries = old['queries'](train, held)
    donor, target = held
    frames = [donor[i:i+30] for i in range(0, 12000, 30)]
    totals = defaultdict(Counter)
    for draw in range(5):
        model, sites = prior['training'](train, 14164+100*h+draw)
        rng = Random(14171+100*h+draw)
        kinds = ['-2', '-1', '0', '1', '2', 'insert', 'omit', '0']*50
        rng.shuffle(kinds)
        windows, correct = zip(*(prior['window'](s, k, site) for s, k, site in zip(frames, kinds, sites)))
        idx = index([(w[:8], w[18:]) for w in windows], model[0])
        for i in range(400):
            absent = rng.sample([j for j in range(400) if j != i], 200)
            present = absent[:-1]+[i]
            rng.shuffle(absent)
            rng.shuffle(present)
            assert len(set(absent)&set(present)) == 199 and i not in absent
            a = 30*i
            sides = scores((target[a+4:a+8], target[a+22:a+26]), idx, 400)
            locks = {'absent': lock(sides, absent), 'present': lock(sides, present)}
            # Both choices and thresholds are fixed before the evaluator reveals interiors.
            loc, z = local(target[a+11], target[a+18])
            _, answer, p = queries[i]
            assert abs(prod(transitions[x][y] for x, y in zip(target[a+11:a+18], target[a+12:a+19]))/z-p) < 1e-10
            for arm, (high, chosen) in locks.items():
                record = Counter(n=1)
                if chosen is not None:
                    j, path = chosen
                    record.update(measure(windows[j], path, model, loc, answer, p))
                    record.update(accept=1, donor=int(i == j), path=int(i == j and path == correct[i]), wrong=int(i != j))
                for cutoff in (6, 7):
                    v = record if high >= cutoff else Counter(n=1)
                    totals[f'{cutoff}/{arm}'].update(v)
                    if arm == 'present':
                        k = kinds[i]
                        group = 'clean' if k == '0' else k if k in ('insert', 'omit') else 'shift'
                        totals[f'{cutoff}/{group}'].update(v)
            w, path = prior['window'](frames[i], 'omit', sites[i])
            totals['forced'].update(n=1, **measure(w, path, model, loc, answer, p))
    out = {}
    for k, c in totals.items():
        n = c['n']
        assert c['accept'] == c['donor']+c['wrong'] and c['path'] <= c['donor']
        out[k] = {field: c[field]/n for field in ('gain','symbol','exact','old_symbol','old_exact','accept','donor','path','wrong')}
        out[k]['n'] = n
    assert all(out[k]['n'] == 2000 for k in ('forced','6/present','7/present','6/absent','7/absent'))
    return out


def summary(rows):
    result = {k: {m: mean(r[k][m] for r in rows) for m in rows[0][k]} for k in rows[0]}
    for k, v in result.items():
        v['n'] = sum(r[k]['n'] for r in rows)
    for cut in ('6','7'):
        p, a = result[cut+'/present'], result[cut+'/absent']
        den = .05*p['accept']+.95*a['accept']
        result[cut+'/projection'] = dict(precision=.05*p['donor']/den if den else 0,
                                        gain=.05*p['gain']+.95*a['gain'])
    result['forced']['improvement'] = result['forced']['exact']-result['forced']['old_exact']
    return result


def run():
    fixtures()
    works = [old['old']['data'](k)[:2] for k in old['old']['base']['short']]
    folds = [fold([(d[:6000], t[:6000]) for d, t in works[:h]+works[h+1:]], held, h)
             for h, held in enumerate(works)]
    overall = summary(folds)
    deletes = [summary(folds[:i]+folds[i+1:]) for i in range(15)]
    minimum = {k: {m: min(d[k][m] for d in deletes) for m in v if m != 'n'} for k, v in overall.items()}
    return dict(overall=overall, deletion_minima=minimum, primary_folds=[{k: row[k] for k in
                ('7/present','7/absent','forced')} for row in folds])


if __name__ == '__main__':
    print(json.dumps(dict(author="Flo's Lobster", python=platform.python_version(),
                          platform=platform.platform(), packages='stdlib only', **run()), indent=2))
