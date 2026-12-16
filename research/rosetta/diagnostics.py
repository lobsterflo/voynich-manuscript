"""Flo's Lobster — exploratory short-work checks, not the R2a evaluation."""
from collections import Counter
import gzip
from hashlib import sha256
import json
from math import comb, isclose, log2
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
rng = Random(14154)
banks, halves = [], [[], []]
bins = Counter()
for k in short:
    assert all(words[k])
    text = ''.join(words[k])
    bits = ''.join('1' + '0' * (len(w) - 1) for w in words[k])
    assert len(bits) == len(text) and set(text) <= set(letters)
    if len(bits) >= 36000:
        frames = [bits[i:i+30] for i in range(0, 36000, 30)]
        rng.shuffle(frames)
        bank = frames[:1000]
        counts = Counter(bank)
        unique = sum(n == 1 for n in counts.values())
        hits = sum(counts[m] == 1 for m in frames[1000:])
        assert unique == sum(bank.count(m) == 1 for m in bank)
        assert hits == sum(bank.count(m) == 1 for m in frames[1000:])
        banks.append(dict(unique=unique, ordinary_hits=hits))
    pools = {}
    for i in range(6000, 11994, 6):
        pools.setdefault(bits[i:i+7], set()).add(text[i:i+6])
    for i in range(12, 6000, 30):
        n = len(pools.get(bits[i:i+7], ()))
        bins[str(n) if n < 2 else '2-5' if n <= 5 else '6+'] += 1
    for h in (0, 1):
        a = 6000*h
        halves[h].extend(zip(text[a:a+6000], bits[a:a+6000], strict=True))
assert sum(bins.values()) == 3000 and all(len(h) == 90000 for h in halves)
rng = Random(14155)
keys = {b: dict(zip(letters, rng.sample(letters, 26))) for b in '01'}
reverse = {b: {v: k for k, v in table.items()} for b, table in keys.items()}


def rank(data, state):
    counts = Counter(x for x, b in data if b in state)
    return sorted(letters, key=lambda x: -counts[x])


def measure(ref, src, states):
    enc = [(keys[b][x], b) for x, b in src]
    assert [(reverse[b][x], b) for x, b in enc] == src
    tables = {b: dict(zip(rank(enc, s), rank(ref, s))) for s in states for b in s}
    ok = [tables[b][x] == y for (x, b), (y, _) in zip(enc, src, strict=True)]
    by_state = {}
    for state in '01':
        subset = [v for v, (_, b) in zip(ok, src) if b == state]
        by_state[state] = [sum(subset), len(subset)]
    exact = sum(all(ok[i:i+6]) for i in range(0, len(ok), 6))
    assert 6*exact <= sum(ok) <= 5*15000 + exact
    return dict(correct=sum(ok), exact=exact, by_state=by_state)


maps = [{name: measure(halves[h], halves[1-h], states)
         for name, states in [('two', ['0', '1']), ('one', ['01'])]} for h in (0, 1)]
gains = []
for soft in (False, True):
    total = 0
    row = []
    for n in range(7):
        d = .8**n * (.2/25)**(6-n) if soft else int(n == 6)
        p = .5 * (26**-6 + d)
        total += comb(6, n)*25**(6-n)*p
        assert p >= .5*26**-6
        row.append(round(log2(p*26**6)/6, 10))
    assert isclose(total, 1, abs_tol=1e-12, rel_tol=0)
    gains.append(row)
print(json.dumps({'author': "Flo's Lobster", 'python': platform.python_version(),
                  'platform': platform.platform(), 'packages': 'stdlib only',
                  'banks': banks, 'pools': bins, 'maps': maps, 'hard_soft': gains}, indent=2))
