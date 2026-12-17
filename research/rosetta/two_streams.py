"""Flo's Lobster — paired two-stream variant of decode.py at 0541b8a."""
from collections import Counter
import gzip
from hashlib import sha256
import json
from math import isclose, log2, prod, fsum
from pathlib import Path
import platform
from random import Random
from string import ascii_lowercase as letters
import sys

assert __debug__ and sys.version_info[:3] == (3, 12, 3) and platform.python_implementation() == 'CPython'
base = Path(__file__).resolve().parents[1] / 'old_french/analysis'
audit, corpus = [base / ('corpus_' + suffix) for suffix in ('audit.json', 'words.json.gz')]
assert sha256(audit.read_bytes()).hexdigest() == '99e7300a41f2e066ce20a91b6203738f7f2f7df4f1dcf4ee7f15e560c8684fb0'
assert sha256(corpus.read_bytes()).hexdigest() == 'bbea49c641f10d9779188f5f5593e8c5b990a7a3507d2a11481e8aabca3832a2'
with gzip.open(corpus) as stream:
    words = json.load(stream)
sizes = {k: sum(map(len, v)) for k, v in words.items()}
groups = []
for row in json.loads(audit.read_text())['files']:
    k = row['id']
    if row['fold'] not in (3, 4) or sizes[k] < 12000:
        continue
    author = row['metadata']['auteur']
    tags = {('group', row['group'])}
    if author not in ('anonyme', 'anonyme (traducteur)'):
        tags.add(('author', author))
    ids = {k}
    for old, members in groups.copy():
        if tags & old:
            groups.remove((old, members))
            tags.update(old)
            ids.update(members)
    groups.append((tags, ids))
assert len(groups) == 51 and sum(len(g) for _, g in groups) == 64
short = sorted(min(g, key=lambda k: (-sizes[k], k)) for _, g in groups
               if max(sizes[k] for k in g) < 60000)
assert len(short) == 15


def sample(k):
    text = ''.join(words[k])[:12000]
    bits = ''.join('1'+'0'*(len(w)-1) for w in words[k])[:12000]
    assert len(text) == len(bits) == 12000 and set(text) <= set(letters) and all(words[k])
    return text, bits


rng = Random(14156)
key = {b: dict(zip(letters, rng.sample(letters, 26))) for b in '01'}
inverse = {b: {v: k for k, v in table.items()} for b, table in key.items()}
identity = {b: dict(zip(letters, letters)) for b in '01'}


def convert(table, x, bits):
    return ''.join(table[b][c] for c, b in zip(x, bits, strict=True))


def learn(ref, enc, states):
    result = {}
    for group in states:
        def order(hist):
            return sorted(letters, key=lambda x: -sum(hist[b, x] for b in group))
        table = dict(zip(order(enc), order(ref)))
        result.update({b: table for b in group})
    return result


target_rng = Random(14158)
target = {b: dict(zip(letters, target_rng.sample(letters, 26))) for b in '01'}
composed = {b: {d: target[b][inverse[b][d]] for d in letters} for b in '01'}


def encoded_training(training):
    for text, bits in training:
        yield (convert(target, text[:6000], bits[:6000]), bits[:6000],
               convert(key, text[6000:], bits[6000:]), bits[6000:])


def fit(streams):
    ref, enc, edges = Counter(), Counter(), Counter()
    for a, ab, d, db in streams:
        ref.update(zip(ab, a, strict=True))
        enc.update(zip(db, d, strict=True))
        edges.update(zip(ab[1:], a[:-1], a[1:], strict=True))
    assert ref.total() == enc.total() == 84000 and edges.total() == 14*5999
    transitions = {}
    for b in '01':
        transitions[b] = {}
        for x in letters:
            row = {y: edges[b, x, y]+.5 for y in letters}
            z = sum(row.values())
            transitions[b][x] = {y: w/z for y, w in row.items()}
            assert isclose(sum(transitions[b][x].values()), 1, rel_tol=1e-12)
    return learn(ref, enc, ['0', '1']), learn(ref, enc, ['01']), transitions


def bridge(t, left, right, bits):
    # Endpoint marginal by two directions; neither calculation receives the gap.
    f = {left: 1.0}
    for b in bits:
        f = {y: sum(w*t[b][x][y] for x, w in f.items()) for y in letters}
    g = {right: 1.0}
    for b in reversed(bits):
        g = {x: fsum(t[b][x][y]*w for y, w in g.items()) for x in letters}
    assert 0 < f[right] <= 1 and isclose(f[right], g[left], rel_tol=1e-12)
    return f[right]


def evaluate(training, held):
    two, one, t = fit(encoded_training(training))
    raw, bits = held
    text = convert(target, raw, bits)
    source = convert(key, raw, bits)
    locked = []
    frames = list(range(12, 12000, 30))
    masks = {}
    for i in frames:
        masks.setdefault(bits[i:i+7], []).append(i)
    other = {i: j for group in masks.values() for i, j in zip(group, group[1:]+group[:1])}
    assert sorted(other.values()) == frames
    scores, correct, exact = Counter(), Counter(), Counter()
    same = single = 0
    for i in frames:
        j = other[i]
        state = bits[i:i+7]
        assert state == bits[j:j+7]
        left, right = text[i-1], text[i+6]
        z = bridge(t, left, right, state)
        donor, swap = [source[k:k+6] for k in (i, j)]
        predictions = {name: convert(table, donor, state[:6]) for name, table in
                       [('two', two), ('pooled', one), ('literal', identity), ('oracle', composed)]}
        predictions['displaced'] = convert(two, swap, state[:6])
        locked.append((i, donor, predictions['two']))
        truth = text[i:i+6]
        assert predictions['oracle'] == truth
        same += donor == swap
        single += i == j
        local = prod(t[b][x][y] for b, x, y in zip(state, left+truth, truth+right, strict=True))/z
        assert 0 < local <= 1
        scores['local'] -= log2(local)
        for name, guess in predictions.items():
            n = sum(x == y for x, y in zip(guess, truth, strict=True))
            correct[name] += n
            exact[name] += n == 6
            p = .5*(local + .8**n*(.2/25)**(6-n))
            assert local/2 <= p <= 1
            scores[name] -= log2(p)
        scores['hard'] -= log2(.5*(local + (predictions['two'] == truth)))
    assert correct['oracle'] == 2400 and exact['oracle'] == 400
    return dict(loss={k: v/2400 for k, v in scores.items()}, letters=dict(correct),
                blocks=dict(exact), singleton=single, identical=same), locked


def audit(training, held, locked, previous, current):
    # Separate evaluator-only replay after all scored forecasts in this fold.
    raw, bits = held
    counts, donor_counts = Counter(), Counter()
    for text, b in training:
        counts.update(zip(b[:6000], text[:6000]))
        donor_counts.update(zip(b[6000:], convert(key, text[6000:], b[6000:])))
    old = learn(counts, donor_counts, ['0', '1'])
    result = dict(changed=0, gained=0, lost=0, block_flips=0, old_letters=0, old_blocks=0)
    assert len(locked) == 400
    for i, donor, guess in locked:
        old_guess = convert(old, donor, bits[i:i+6])
        before = old_guess == raw[i:i+6]
        after = guess == convert(target, raw[i:i+6], bits[i:i+6])
        result['old_blocks'] += before
        result['block_flips'] += before != after
        for k, (x, y) in enumerate(zip(old_guess, guess, strict=True), i):
            b = bits[k]
            hit = x == raw[k]
            now = y == target[b][raw[k]]
            result['old_letters'] += hit
            if target[b][x] != y:
                other = next(c for c in letters if target[b][c] == y)
                assert x != other and counts[b, x] == counts[b, other]
                result['changed'] += 1
            result['gained'] += now and not hit
            result['lost'] += hit and not now
    for metric in ('letters', 'blocks'):
        assert result['old_'+metric] == previous[metric]['two']
    assert current['letters']['two'] == result['old_letters'] + result['gained'] - result['lost']
    return result


if __name__ == '__main__':
    samples = [sample(k) for k in short]
    previous = json.loads(Path(__file__).with_name('decode.json').read_text())['folds']
    folds = []
    for h, held in enumerate(samples):
        training = samples[:h]+samples[h+1:]
        row, locked = evaluate(training, held)
        row['audit'] = audit(training, held, locked, previous[h], row)
        folds.append(row)
    means = {k: fsum(r['loss'][k] for r in folds)/15 for k in folds[0]['loss']}
    comparison = {}
    for k in means:
        delta = [r['loss'][k]-r['loss']['two'] for r in folds]
        comparison[k] = dict(gain=fsum(delta)/15, wins=sum(d > 0 for d in delta),
                             min_delete=(fsum(delta)-max(delta))/14, worst=min(delta))
    totals = {k: {name: sum(r[k][name] for r in folds) for name in folds[0][k]} for k in ('letters', 'blocks', 'audit')}
    print(json.dumps(dict(author="Flo's Lobster", python=platform.python_version(),
                          platform=platform.platform(), packages='stdlib only', means=means,
                          comparison=comparison, totals=totals, folds=folds), indent=2))
