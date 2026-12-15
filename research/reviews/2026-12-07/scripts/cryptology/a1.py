import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
#!/usr/bin/env python3
"""Reviewer's own quick measurements (read-only on the repo). Prints aggregates only."""
import json, math, random, collections as C, gzip, sys
import numpy as np
ROOT = _REPO + '/'
recs = [json.loads(l) for l in open(ROOT + 'research/results/H_records.jsonl')]
kinds = C.Counter(r['kind'] for r in recs)
print('kinds', dict(kinds))
prose = [r for r in recs if r['kind'][0] == 'P']
def lang(r): return r['meta'].get('L', '?')
rng = random.Random(1)

def H(counter):
    n = sum(counter.values())
    return -sum(c / n * math.log2(c / n) for c in counter.values() if c)

def MI(pairs):
    j = C.Counter(pairs); a = C.Counter(x for x, _ in pairs); b = C.Counter(y for _, y in pairs)
    return H(a) + H(b) - H(j)

def lines_of(L):
    out = []
    for r in prose:
        if L != 'all' and lang(r) != L: continue
        out.append(r)
    return out

# ---------- A1 junction table structure
for L in ('A', 'B'):
    pairs = []
    for r in lines_of(L):
        for s in r['segments']:
            for x, y in zip(s, s[1:]):
                if x and y: pairs.append((x[-1], y[0]))
    mi = MI(pairs)
    # shuffle null
    nulls = []
    for _ in range(20):
        ys = [y for _, y in pairs]; rng.shuffle(ys)
        nulls.append(MI(list(zip([x for x, _ in pairs], ys))))
    n = len(pairs)
    j = C.Counter(pairs); a = C.Counter(x for x, _ in pairs); b = C.Counter(y for _, y in pairs)
    cells = sorted(((c / n * math.log2(c * n / (a[x] * b[y])), x, y, c, a[x] * b[y] / n) for (x, y), c in j.items()), reverse=True)
    print(f'\n[A1] {L}: junction pairs {n}, plug-in MI {mi:.4f}, shuffle null {np.mean(nulls):.4f}')
    print('  top + cells (contrib bits, last, first, obs, exp):', [(round(v, 4), x, y, c, round(e)) for v, x, y, c, e in cells[:10]])
    print('  top - cells:', [(round(v, 4), x, y, c, round(e)) for v, x, y, c, e in cells[-8:]])
    # correspondence analysis inertia shares
    xs = sorted(a); ys = sorted(b)
    M = np.array([[j.get((x, y), 0) for y in ys] for x in xs], float)
    keep_r = M.sum(1) >= 30; keep_c = M.sum(0) >= 30
    M = M[keep_r][:, keep_c]; P = M / M.sum(); r_ = P.sum(1); c_ = P.sum(0)
    S = (P - np.outer(r_, c_)) / np.sqrt(np.outer(r_, c_))
    sv = np.linalg.svd(S, compute_uv=False)
    print('  CA inertia shares of first dims:', np.round(sv[:6] ** 2 / (sv ** 2).sum(), 3), 'rows', int(keep_r.sum()), 'cols', int(keep_c.sum()))
    # best single binary rule: (last == g1) x (first == g2)
    best = []
    for g1 in a:
        for g2 in b:
            pp = [(x == g1, y == g2) for x, y in pairs]
            best.append((MI(pp), g1, g2))
    best.sort(reverse=True)
    print('  best binary rules (MI bits, last-glyph, first-glyph):', [(round(m, 4), g1, g2) for m, g1, g2 in best[:5]])

# ---------- A2 acrostic / telestich sequence
for L in ('A', 'B'):
    bypage = C.defaultdict(list)
    for r in lines_of(L):
        toks = [t for s in r['segments'] for t in s]
        if toks and toks[0] and toks[-1]:
            bypage[r['page']].append((toks[0][0], toks[-1][-1], r['marker']))
    for name, idx in (('line-initial first glyph', 0), ('line-final last glyph', 1)):
        pairs = []
        for p, ls in bypage.items():
            for u, v in zip(ls, ls[1:]):
                if v[2] == '+': pairs.append((u[idx], v[idx]))
        mi = MI(pairs); nulls = []
        for _ in range(200):
            pp = []
            for p, ls in bypage.items():
                seq = [x[idx] for x in ls]; sh = seq[:]; rng.shuffle(sh)
                for k, (u, v) in enumerate(zip(ls, ls[1:])):
                    if v[2] == '+': pp.append((sh[k], sh[k + 1]))
            nulls.append(MI(pp))
        print(f'[A2] {L} {name}: consecutive-line pairs {len(pairs)}, MI {mi:.4f}, within-page shuffle null {np.mean(nulls):.4f} +- {np.std(nulls):.4f}; alphabet {len(set(x for x, _ in pairs))}, H {H(C.Counter(x for x,_ in pairs)):.2f}')

# ---------- A3 length by position, strip-first-glyph test
for L in ('A', 'B'):
    first, second, interior, last = [], [], [], []
    for r in lines_of(L):
        toks = [t for s in r['segments'] for t in s]
        if len(toks) < 6 or any(t is None for t in toks) or r['marker'] != '+': continue
        first.append(toks[0]); second.append(toks[1]); last.append(toks[-1]); interior += toks[2:-1]
    types_int = C.Counter(interior)
    def strip_rate(ts, cond=None):
        ts = [t for t in ts if len(t) >= 3 and (cond is None or t[0] in cond)]
        return sum(t[1:] in types_int for t in ts) / max(1, len(ts)), len(ts)
    def in_rate(ts):
        return sum(t in types_int for t in ts) / len(ts)
    print(f'[A3] {L}: continuation lines>=6 full: {len(first)}; mean len first {np.mean([len(t) for t in first]):.2f}, second {np.mean([len(t) for t in second]):.2f}, interior {np.mean([len(t) for t in interior]):.2f}, last {np.mean([len(t) for t in last]):.2f}')
    print(f'      share that is an interior type: first {in_rate(first):.3f} second {in_rate(second):.3f} last {in_rate(last):.3f}')
    for g in 'sdyotqc':
        fr, fn = strip_rate(first, g); ir, inn = strip_rate(interior, g)
        print(f'      initial {g}: strip-first-glyph gives interior type: line-first {fr:.3f} (n={fn}) vs interior {ir:.3f} (n={inn})')
    fc = C.Counter(t[0] for t in first); ic = C.Counter(t[0] for t in interior)
    print('      first-glyph share line-first vs interior:', {g: (round(fc[g] / len(first), 3), round(ic[g] / len(interior), 3)) for g in 'sdyotqckpa'})
    lc = C.Counter(t[-1] for t in last); ic2 = C.Counter(t[-1] for t in interior)
    print('      last-glyph share line-last vs interior:', {g: (round(lc[g] / len(last), 3), round(ic2[g] / len(interior), 3)) for g in 'ymnrlsdog'})
