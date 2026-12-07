import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
#!/usr/bin/env python3
"""Reviewer's own quick measurements, part 3 (read-only on the repo). Aggregates only."""
import json, math, random, collections as C, gzip, re
import numpy as np
ROOT = _REPO + '/'
recs = [json.loads(l) for l in open(ROOT + 'research/results/H_records.jsonl')]
prose = [r for r in recs if r['kind'][0] == 'P']
labels = [r for r in recs if r['kind'][0] == 'L']
def lang(r): return r['meta'].get('L', '?')
rng = random.Random(3)
def comp(w): return tuple(re.findall('ch|sh|.', w))
def sel(L): return [r for r in prose if L == 'all' or lang(r) == L]

# ---- C1: vertical same-first-unit ratio by slot (is avoidance unique to the first column?)
for L in ('A', 'B'):
    bypage = C.defaultdict(list)
    for r in sel(L):
        toks = [t for s in r['segments'] for t in s]
        bypage[r['page']].append((toks, r['marker']))
    def rate(slot, feature, order=None):
        same = tot = 0
        for p, ls in bypage.items():
            idx = list(range(len(ls)))
            seq = [ls[i][0] for i in (order(idx) if order else idx)]
            for k in range(len(ls) - 1):
                if ls[k + 1][1] != '+': continue
                a, b = seq[k], seq[k + 1]
                if slot < 0:
                    if len(a) < 4 or len(b) < 4: continue
                    x, y = a[slot], b[slot]
                else:
                    if len(a) <= slot + 1 or len(b) <= slot + 1: continue
                    x, y = a[slot], b[slot]
                if x is None or y is None: continue
                tot += 1; same += feature(x) == feature(y)
        return same / max(tot, 1), tot
    for fname, f in (('first unit', lambda t: comp(t)[0]), ('whole token', lambda t: t), ('last unit', lambda t: comp(t)[-1])):
        out = []
        for slot in (0, 1, 2, 3, -1):
            obs, n = rate(slot, f)
            null = np.mean([rate(slot, f, lambda idx: rng.sample(idx, len(idx)))[0] for _ in range(60)])
            out.append((slot, n, round(obs, 4), round(null, 4), round(obs / null, 2) if null else None))
        print(f'[C1] {L} vertical same-{fname} (slot, n, obs, page-shuffle, ratio):', out)

# ---- C2: repeated token trigrams and bigrams vs within-line shuffle vs French words on the same layout
def ngram_repeat_share(lines, n):
    grams = C.Counter()
    for ln in lines:
        for i in range(len(ln) - n + 1):
            g = tuple(ln[i:i + n])
            if None not in g: grams[g] += 1
    tot = sum(grams.values())
    return sum(c for c in grams.values() if c >= 2) / tot, tot
fr = json.loads(gzip.decompress(open(ROOT + 'research/old_french/analysis/corpus_words.json.gz', 'rb').read()))
fr_ids = sorted(fr)[:]
rng2 = random.Random(5); rng2.shuffle(fr_ids)
for L in ('A', 'B'):
    lines = [[t for s in r['segments'] for t in s] for r in sel(L)]
    ntok = sum(len(l) for l in lines)
    # french stream: three long texts concatenated
    stream = []
    for i in fr_ids:
        if len(fr[i]) > 20000: stream += fr[i][:20000]
        if len(stream) >= ntok: break
    it = iter(stream); fl = [[next(it) for _ in l] for l in lines]
    for n in (2, 3):
        v, tot = ngram_repeat_share(lines, n)
        sh = np.mean([ngram_repeat_share([rng.sample(l, len(l)) for l in lines], n)[0] for _ in range(20)])
        f, _ = ngram_repeat_share(fl, n)
        fs = np.mean([ngram_repeat_share([rng.sample(l, len(l)) for l in fl], n)[0] for _ in range(20)])
        print(f'[C2] {L} share of within-line token {n}-grams that recur: Voynich {v:.4f} (line-shuffled {sh:.4f}, ratio {v/sh:.2f}); French words same layout {f:.4f} (shuffled {fs:.4f}, ratio {f/fs:.2f}); n={tot}')
    # ---- C3: identity ratio by distance, French words same layout
    def ident(lines, d):
        s = t = 0
        for l in lines:
            for i in range(len(l) - d):
                if l[i] is None or l[i + d] is None: continue
                t += 1; s += l[i] == l[i + d]
        return s / t
    row_v, row_f = [], []
    for d in (1, 2, 3, 4, 5):
        v = ident(lines, d); vs = np.mean([ident([rng.sample(l, len(l)) for l in lines], d) for _ in range(30)])
        f = ident(fl, d); fs = np.mean([ident([rng.sample(l, len(l)) for l in fl], d) for _ in range(30)])
        row_v.append(round(v / vs, 2)); row_f.append(round(f / fs, 2))
    print(f'[C3] {L} identical-token ratio at d=1..5 vs within-line shuffle: Voynich {row_v}; French words {row_f}')

# ---- C4: labels
ptypes = C.Counter(t for r in prose for s in r['segments'] for t in s if t)
ltoks = [t for r in labels for s in r['segments'] for t in s if t]
ltypes = C.Counter(ltoks)
single = sum(1 for r in labels if sum(len(s) for s in r['segments']) == 1)
print(f'[C4] label records {len(labels)}, single-token records {single}; label tokens {len(ltoks)}, types {len(ltypes)}; mean length {np.mean([len(comp(t)) for t in ltoks]):.2f} vs prose {np.mean([len(comp(t)) for t in ptypes.elements()]):.2f}')
print(f'     share of label types occurring in prose: {sum(t in ptypes for t in ltypes) / len(ltypes):.3f}; share of prose hapax-or-absent among label types: {sum(ptypes.get(t, 0) <= 1 for t in ltypes) / len(ltypes):.3f}')
# compare: prose types sampled by token from prose pages: leave-one-out presence elsewhere
# for a random prose token, probability its type occurs at least once elsewhere in prose
print(f'     for comparison, share of prose tokens whose type occurs elsewhere in prose: {sum(c for c in ptypes.values() if c > 1) / sum(ptypes.values()):.3f}; share of prose types with count>1: {sum(c > 1 for c in ptypes.values()) / len(ptypes):.3f}')
fl_ = C.Counter(comp(t)[0] for t in ltoks); fp = C.Counter(comp(t)[0] for t in ptypes.elements())
print('     first unit share labels vs prose:', {g: (round(fl_[g] / len(ltoks), 3), round(fp[g] / sum(fp.values()), 3)) for g in ['o', 'q', 'ch', 'sh', 'd', 'y', 'k', 't', 's', 'a']})
# same-page recurrence of label types in prose of that page vs other pages of same size (rough)
bypage_p = C.defaultdict(C.Counter)
for r in prose:
    for s in r['segments']:
        for t in s:
            if t: bypage_p[r['page']][t] += 1
hit = tot = 0; hit_other = []
pages = [p for p in bypage_p]
for r in labels:
    for s in r['segments']:
        for t in s:
            if t and r['page'] in bypage_p:
                tot += 1; hit += t in bypage_p[r['page']]
                hit_other.append(np.mean([t in bypage_p[q] for q in rng.sample(pages, 20)]))
print(f'     label tokens on pages that also have prose: {tot}; label type present in same-page prose: {hit / max(tot,1):.3f}; in a random other page: {np.mean(hit_other):.3f}')
