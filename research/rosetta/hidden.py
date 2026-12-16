"""Flo's Lobster — hidden-state checks on exposed short works. See HIDDEN_STATES.md."""
from collections import Counter, defaultdict
from itertools import product
import json
from math import fsum, isclose, log2, prod, sqrt
from pathlib import Path
import platform
import runpy
from statistics import mean
from string import ascii_lowercase as alphabet

# Reuse the pinned selection, keys and bridge, not earlier scores.
base = runpy.run_path(str(Path(__file__).with_name('two_streams.py')))
pi = .30/1.22


def posterior(seq, model):
    """One reset probability per adjacent pair, indexed by destination."""
    row, reset = model
    f = []
    p = pi
    for a, b in zip(seq, seq[1:]):
        x, y = (1-p)*row[a][b], p*reset[b]
        q = y/(x+y)
        f.append(q)
        p = .30*(1-q) + .08*q
    u = v = 1.
    for i in reversed(range(len(f))):
        q = f[i]
        f[i] = q*v/((1-q)*u+q*v)
        a, b = seq[i:i+2]
        x, y = row[a][b]*u, reset[b]*v
        u, v = .70*x+.30*y, .92*x+.08*y
        u, v = 1., v/u
    return f


def normal(count):
    z = sum(count.values()) + 13
    row = {b: (count.get(b, 0)+.5)/z for b in alphabet}
    assert isclose(fsum(row.values()), 1, rel_tol=1e-12)
    return row


def fit(seqs):
    total = Counter()
    pairs = {a: Counter() for a in alphabet}
    for seq in seqs:
        total.update(seq[1:])
        for a, b in zip(seq, seq[1:]):
            pairs[a][b] += 1
    assert total.total() == 14*5999
    local = {a: normal(c) for a, c in pairs.items()}
    model = local, normal(total)
    for step in range(17):
        reset = dict.fromkeys(alphabet, 0.)
        rows = {a: dict.fromkeys(alphabet, 0.) for a in alphabet}
        for seq in seqs:
            for a, b, q in zip(seq, seq[1:], posterior(seq, model)):
                reset[b] += q
                rows[a][b] += 1-q
        inside = {b: fsum(rows[a][b] for a in alphabet) for b in alphabet}
        assert all(abs(reset[b]+inside[b]-total[b]) < 1e-6 for b in alphabet)
        if step < 16:
            model = {a: normal(c) for a, c in rows.items()}, normal(reset)
    return model, (inside, reset, total), local


def fixture():
    s = 'abbac'
    row = {b: normal({b: 9}) for b in alphabet}
    reset = normal({'a': 11})
    weights = {}
    for h in product((0, 1), repeat=4):
        w = pi if h[0] else 1-pi
        for i, z in enumerate(h):
            if i:
                w *= ((.70, .30), (.92, .08))[h[i-1]][z]
            w *= (reset if z else row[s[i]])[s[i+1]]
        weights[h] = w
    for i, q in enumerate(posterior(s, (row, reset))):
        assert abs(q-sum(w*h[i] for h, w in weights.items())/sum(weights.values())) < 1e-12


def colours(counts):
    incident = defaultdict(list)
    for e in counts:
        for k in (0, 1):
            incident[k, e[k]].append(e)
    assert max(map(len, incident.values())) <= 2
    labels = {}
    for start in counts:
        if start in labels:
            continue
        col, stack = {start: 0}, [start]
        while stack:
            e = stack.pop()
            for k in (0, 1):
                for g in incident[k, e[k]]:
                    if g != e:
                        if g not in col:
                            col[g] = 1-col[e]
                            stack.append(g)
                        assert col[g] != col[e]
        n = [sum(counts[e] for e in col if col[e] == i) for i in (0, 1)]
        valid = len(col) > 1 and sum(n) >= 100 and n[0] != n[1]
        labels.update({e: int(n[c] < n[1-c]) if valid else None for e, c in col.items()})
    return labels


def paired(training):
    counts, contexts = Counter(), defaultdict(Counter)
    for d, t in training:
        counts.update(zip(d, t, strict=True))
        for i in range(1, len(d)-1):
            contexts[d[i-1:i+2]][t[i]] += 1
    assert counts.total() == 84000
    label = colours(counts)
    options = {a: [b for b in alphabet if counts[a, b]] for a in alphabet}
    def predict(s):
        a = s[1]
        if not options[a]:
            return a, a, None
        n = sum(counts[a, b] for b in options[a])
        best = max(options[a], key=lambda b: counts[a, b])
        c = contexts.get(s, {})
        y = max(options[a], key=lambda b: n*c.get(b, 0)+4*counts[a, b])
        return best, y, label[a, y]
    return predict


def ba(pairs):
    c = Counter(pairs)
    a, b, e, d = (c[t, p] for t, p in product((0, 1), repeat=2))
    return .5*(a/(a+b)+d/(e+d)) if (a+b)*(e+d) else None


def metrics(records, truth_train):
    freq = Counter(truth_train)
    rate = {a: freq[a, 1]/max(1, freq[a, 0]+freq[a, 1]) for a in alphabet}
    cases, swaps = [], []
    for seq, truth, pred in records:
        last = None
        for a, t, p in zip(seq, truth, pred, strict=True):
            if p is None:
                last = None
                continue
            item = (int(t), p, int(rate[a] > .5))
            cases.append((a, item))
            if last is not None:
                swaps.append(tuple(x ^ y for x, y in zip(last, item)))
            last = item
    def compare(rows):
        return [ba((x[0], x[i]) for x in rows) for i in (1, 2)]
    within, positions, missing = [], 0, 0
    for a in alphabet:
        if .2 <= rate[a] <= .8:
            group = [x for b, x in cases if b == a]
            score = compare(group)[0]
            if score is None:
                missing += 1
            else:
                within.append(score)
                positions += len(group)
    values = [x for _, x in cases]
    mcc = []
    for i in (1, 2):
        n = len(values)
        t, p = sum(x[0] for x in values), sum(x[i] for x in values)
        den = sqrt(t*p*(n-t)*(n-p))
        mcc.append((n*sum(x[0]*x[i] for x in values)-t*p)/den if den else 0)
    return dict(covered=len(cases), ambiguous_n=positions, strata=len(within), missing=missing,
                within=mean(within) if within else None, balanced=compare(values), mcc=mcc,
                change=compare(swaps), adjacent=len(swaps))


def fold(train, held):
    model, donor, _ = fit([d[6000:] for d, t, b in train])
    _, target, local = fit([t[:6000] for d, t, b in train])
    def order(c):
        return sorted(alphabet, key=lambda a: -c[a])
    maps = [dict(zip(order(x), order(y))) for x, y in zip(donor, target)]
    edge = paired([(d[:6000], t[:6000]) for d, t, b in train])
    def route(s):
        flags = [int(q >= .5) for q in posterior(s, model)[:6]]
        return ''.join(maps[h][a] for h, a in zip(flags, s[1:7])), flags
    d, t, bits = held
    states = {'A': [], 'B': []}
    loss, correct, exact = Counter(), Counter(), Counter()
    minority = recovered = 0
    cache = {}
    for i in range(12, 12000, 30):
        j = (i+30) % 12000
        s = d[i-1:i+7]
        a, flags = route(s)
        maj, ctx, inferred = zip(*(edge(s[k:k+3]) for k in range(6)))
        guesses = dict(A=a, pooled=''.join(maps[2][x] for x in s[1:7]),
                       displaced=route(d[j-1:j+7])[0], majority=''.join(maj), B=''.join(ctx))
        left, right = t[i-1], t[i+6]
        if (left, right) not in cache:
            cache[left, right] = base['bridge']({0: local}, left, right, [0]*7)
        truth = t[i:i+6]
        assert base['convert'](base['composed'], s[1:7], bits[i:i+6]) == truth
        for arm, pred in [('A', flags), ('B', inferred)]:
            states[arm].append((s[1:7], bits[i:i+6], pred))
        for x, y, z in zip(maj, ctx, truth):
            minority += x != z
            recovered += x != z and y == z
        prob = prod(local[x][y] for x, y in zip(left+truth, truth+right))/cache[left, right]
        assert 0 < prob <= 1
        loss['local'] -= log2(prob)
        for name, g in guesses.items():
            n = sum(x == y for x, y in zip(g, truth, strict=True))
            correct[name] += n
            exact[name] += n == 6
            p = .5*(prob + .8**n*.008**(6-n))
            assert prob/2 <= p <= 1
            loss[name] -= log2(p)
    result = {}
    for arm, start in [('A', 6000), ('B', 0)]:
        labelled = ((x, int(y)) for dd, tt, bb in train for x, y in
                    zip(dd[start:start+6000], bb[start:start+6000]))
        result[arm] = metrics(states[arm], labelled)
    assert minority == 2400-correct['majority']
    return dict(states=result, minority=minority, recovered=recovered, correct=dict(correct),
                exact=dict(exact), loss={k: v/2400 for k, v in loss.items()})


def data(k):
    raw, bits = base['sample'](k)
    return tuple(base['convert'](base[key], raw, bits) for key in ('key', 'target')) + (bits,)


if __name__ == '__main__':
    fixture()
    works = [data(k) for k in base['short']]
    rows = [fold(works[:i]+works[i+1:], held) for i, held in enumerate(works)]
    print(json.dumps(dict(author="Flo's Lobster", python=platform.python_version(),
                          platform=platform.platform(), packages='stdlib only', folds=rows), indent=2))
