import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
#!/usr/bin/env python3
"""Reviewer's own quick measurements, part 2 (read-only on the repo). Aggregates only."""
import json, math, random, collections as C, gzip, re
import numpy as np
ROOT = _REPO + '/'
recs = [json.loads(l) for l in open(ROOT + 'research/results/H_records.jsonl')]
prose = [r for r in recs if r['kind'][0] == 'P']
labels = [r for r in recs if r['kind'][0] == 'L']
def lang(r): return r['meta'].get('L', '?')
rng = random.Random(2)
def H(counter):
    n = sum(counter.values()); return -sum(c / n * math.log2(c / n) for c in counter.values() if c)
def MI(pairs):
    return H(C.Counter(x for x, _ in pairs)) + H(C.Counter(y for _, y in pairs)) - H(C.Counter(pairs))
def comp(w): return tuple(re.findall('ch|sh|.', w))
print('markers', C.Counter(r['marker'] for r in prose))

def sel(L): return [r for r in prose if L == 'all' or lang(r) == L]

# ---- B1: structure of the line-initial vertical dependence
for L in ('A', 'B'):
    bypage = C.defaultdict(list)
    for r in sel(L):
        toks = [t for s in r['segments'] for t in s]
        if toks and toks[0]: bypage[r['page']].append((comp(toks[0])[0], r['marker'], len(toks)))
    def pairs_from(order_fn, both_plus):
        out = []
        for p, ls in bypage.items():
            seq = order_fn([x[0] for x in ls])
            for k in range(len(ls) - 1):
                if ls[k + 1][1] == '+' and (not both_plus or ls[k][1] == '+'):
                    out.append((seq[k], seq[k + 1]))
        return out
    for both in (False, True):
        real = pairs_from(lambda s: s, both)
        nulls = []
        for _ in range(200):
            def sh(s):
                s = s[:]; rng.shuffle(s); return s
            nulls.append(MI(pairs_from(sh, both)))
        same = sum(x == y for x, y in real) / len(real)
        # expected same under page shuffle
        es = np.mean([sum(x == y for x, y in pairs_from(lambda s: rng.sample(s, len(s)), both)) / len(real) for _ in range(100)])
        print(f'[B1] {L} (coalesced ch/sh) both-continuation={both}: n={len(real)} MI {MI(real):.4f} null {np.mean(nulls):.4f}+-{np.std(nulls):.4f}; same-glyph rate {same:.3f} vs shuffle {es:.3f}')
    real = pairs_from(lambda s: s, True)
    n = len(real); j = C.Counter(real); a = C.Counter(x for x, _ in real); b = C.Counter(y for _, y in real)
    cells = sorted(((c / n * math.log2(c * n / (a[x] * b[y])), x, y, c, round(a[x] * b[y] / n, 1)) for (x, y), c in j.items()), reverse=True)
    print('   top cells:', [(round(v, 4), x, y, c, e) for v, x, y, c, e in cells[:8]])
    # lag 2, 3
    for lag in (2, 3):
        def pl(order_fn):
            out = []
            for p, ls in bypage.items():
                seq = order_fn([x[0] for x in ls])
                for k in range(len(ls) - lag):
                    if all(ls[k + i][1] == '+' for i in range(lag + 1)): out.append((seq[k], seq[k + lag]))
            return out
        real = pl(lambda s: s); nulls = [MI(pl(lambda s: rng.sample(s, len(s)))) for _ in range(100)]
        print(f'   lag {lag}: n={len(real)} MI {MI(real):.4f} null {np.mean(nulls):.4f}+-{np.std(nulls):.4f}')

# ---- B2: is the extra line-initial glyph a prefix? residual distribution after stripping
for L in ('A', 'B'):
    first, interior = [], []
    for r in sel(L):
        toks = [t for s in r['segments'] for t in s]
        if len(toks) < 6 or any(t is None for t in toks) or r['marker'] != '+': continue
        first.append(comp(toks[0])); interior += [comp(t) for t in toks[2:-1]]
    pref = {'y', 'd', 't', 's', 'p', 'k', 'f'}
    fi = C.Counter(t[0] for t in first); ii = C.Counter(t[0] for t in interior)
    print(f'[B2] {L}: line-first share with initial in y,d,t,s,p: {sum(fi[g] for g in "ydtsp") / len(first):.3f}; interior: {sum(ii[g] for g in "ydtsp") / len(interior):.3f}')
    second_first = C.Counter(t[1] for t in first if t[0] in 'ydts' and len(t) > 1)
    second_int = C.Counter(t[1] for t in interior if t[0] in 'ydts' and len(t) > 1)
    n1, n2 = sum(second_first.values()), sum(second_int.values())
    keys = ['ch', 'sh', 'o', 'a', 'e', 'k', 't', 'y', 'l', 'r', 'i']
    print('   2nd unit after y/d/t/s initial, line-first vs interior:', {k: (round(second_first[k] / n1, 3), round(second_int[k] / n2, 3)) for k in keys})
    print('   interior first-unit distribution:', {k: round(ii[k] / len(interior), 3) for k in ['ch', 'sh', 'o', 'a', 'q', 'd', 'k', 't', 'y', 'l', 'r', 's']})

# ---- B3: does line-initial glyph predict the interior of the line?
for L in ('A', 'B'):
    bypage = C.defaultdict(list)
    for r in sel(L):
        toks = [t for s in r['segments'] for t in s]
        if len(toks) < 6 or any(t is None for t in toks) or r['marker'] != '+': continue
        bypage[r['page']].append((comp(toks[0])[0], [comp(t) for t in toks[1:-1]]))
    def score(perm):
        res = {}
        for name, f in (('interior first unit', lambda t: t[0]), ('interior last unit', lambda t: t[-1]), ('has gallows k', lambda t: 'k' in t), ('has gallows t', lambda t: 't' in t), ('has ch', lambda t: 'ch' in t), ('has sh', lambda t: 'sh' in t), ('has q', lambda t: t[0] == 'q'), ('ends dy', lambda t: t[-2:] == ('d', 'y')), ('has ii', lambda t: 'i' in t)):
            pairs = []
            for p, ls in bypage.items():
                keys = [k for k, _ in ls]
                if perm: keys = rng.sample(keys, len(keys))
                for key, (_, body) in zip(keys, ls):
                    pairs += [(key, f(t)) for t in body]
            res[name] = MI(pairs)
        return res
    real = score(False); nulls = [score(True) for _ in range(60)]
    print(f'[B3] {L}: MI(line-initial unit ; feature of each interior token), real vs within-page permutation null')
    for k in real:
        v = [n[k] for n in nulls]
        print(f'   {k:22s} real {real[k]:.4f} null {np.mean(v):.4f}+-{np.std(v):.4f}  z={(real[k]-np.mean(v))/np.std(v):.1f}')

# ---- B4: cross-space PMI vs within-token PMI
for L in ('A', 'B'):
    cross, within = C.Counter(), C.Counter()
    for r in sel(L):
        for s in r['segments']:
            for x, y in zip(s, s[1:]):
                if x and y: cross[(x[-1], y[0])] += 1
            for t in s:
                if t:
                    for u, v in zip(t, t[1:]): within[(u, v)] += 1
    def pmi(cn):
        n = sum(cn.values()); a = C.Counter(); b = C.Counter()
        for (x, y), c in cn.items(): a[x] += c; b[y] += c
        return {k: math.log2((c + .5) * n / (a[k[0]] * b[k[1]])) for k, c in cn.items()}, a, b, n
    pc, ac, bc, nc = pmi(cross); pw, aw, bw, nw = pmi(within)
    keys = [k for k in pc if ac[k[0]] * bc[k[1]] / nc >= 20 and aw[k[0]] * bw[k[1]] / nw >= 20]
    xs = np.array([pc[k] for k in keys]); ys = np.array([pw.get(k, math.log2(.5 * nw / (aw[k[0]] * bw[k[1]]))) for k in keys])
    w = np.array([cross[k] for k in keys], float)
    def wcorr(x, y, w):
        mx, my = np.average(x, weights=w), np.average(y, weights=w)
        return np.average((x - mx) * (y - my), weights=w) / math.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w))
    print(f'[B4] {L}: glyph pairs with expected>=20 both ways: {len(keys)}; corr(cross-space PMI, within-token PMI) unweighted {np.corrcoef(xs, ys)[0,1]:.3f}, weighted {wcorr(xs, ys, w):.3f}')
    show = [('y', 'q'), ('r', 'a'), ('s', 'a'), ('n', 'c'), ('n', 'o'), ('l', 'k'), ('y', 'a'), ('y', 'c'), ('l', 'd'), ('r', 'q'), ('o', 'r'), ('o', 'l')]
    print('   pair: cross PMI / within PMI:', {''.join(k): (round(pc.get(k, float('nan')), 2), round(pw.get(k, float('nan')), 2)) for k in show})
