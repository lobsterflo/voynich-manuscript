#!/usr/bin/env python3
"""Study 2b (checkpoint 27): diagnostics D1–D5 from research/diagnostics/PROTOCOL.md.
Aggregate output only; never emits tokens or text. Flo's Lobster."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/signature'))
import argparse, collections as C, csv, functools, hashlib, json, math, platform, random
import numpy as np
import battery as B

SEED = 27061408
REPS, BOOTS = 19, 2000
INPUTS = ['research/results/H_records.jsonl', 'research/old_french/analysis/resume_state/voynich_segments.pkl.gz',
          'research/metadata_audit/faces.csv', 'research/signature/battery.py', 'research/diagnostics/PROTOCOL.md']


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def ci(x):
    return np.quantile(np.asarray(x), [.025, .975], method='inverted_cdf').tolist()


# ------------------------------------------------------------------ generic smoothed predictor

def gain(events, xf=lambda t: t[-1], yf=lambda t: t[0]):
    """Out-of-fold gain (bits) of predicting yf(cur) from xf(prev) over the unigram of yf(cur).
    events: (fold, group, page, prev or None, cur). prev None = reset: trains the unigram, scores 0.
    Same smoothing as the checkpoint 21 model (additive .1 over train vocabulary + UNK; strength 20)."""
    per = C.defaultdict(lambda: [0, 0.])
    for f in range(5):
        u, ctx = C.Counter(), C.defaultdict(C.Counter)
        for e in events:
            if e[0] != f:
                y = yf(e[4]); u[y] += 1
                if e[3] is not None:
                    ctx[xf(e[3])][y] += 1
        N, V = sum(u.values()), len(u) + 1
        nctx = {k: sum(v.values()) for k, v in ctx.items()}
        for e in events:
            if e[0] != f:
                continue
            per[e[1]][0] += 1
            if e[3] is None:
                continue
            y, x = yf(e[4]), xf(e[3])
            p = (u.get(y, 0) + .1) / (N + .1 * V)
            n = nctx.get(x, 0)
            q = (ctx[x].get(y, 0) + 20 * p) / (n + 20) if n else p
            per[e[1]][1] += math.log2(q / p)
    tot = sum(v[0] for v in per.values())
    return sum(v[1] for v in per.values()) / tot, {g: tuple(v) for g, v in per.items()}


# ------------------------------------------------------------------ events

def flat(line):
    return [t for s in line['segments'] for t in s]


def events(text, kind):
    out, prev_line = [], None
    for l in text:
        if kind == 'within':
            for s in l['segments']:
                out += [(l['fold'], l['group'], l['page'], a, b) for a, b in zip(s, s[1:]) if a is not None and b is not None]
        elif kind == 'study2':  # Study 2 edge events: every certain token, prev None at segment start or after None
            for s in l['segments']:
                prev = None
                for t in s:
                    if t is None:
                        prev = None
                        continue
                    out.append((l['fold'], l['group'], l['page'], prev, t)); prev = t
        elif kind == 'cross_segment':
            segs = l['segments']
            out += [(l['fold'], l['group'], l['page'], a[-1], b[0]) for a, b in zip(segs, segs[1:])
                    if a[-1] is not None and b[0] is not None]
        elif kind == 'cross_line':
            if prev_line is not None and prev_line['page'] == l['page'] and l['marker'] == '+':
                a, b = prev_line['segments'][-1][-1], l['segments'][0][0]
                if a is not None and b is not None:
                    out.append((l['fold'], l['group'], l['page'], a, b))
            prev_line = l
    return out


def permute_prev(ev, rng):
    by = C.defaultdict(list)
    for i, e in enumerate(ev):
        by[e[2]].append(i)
    out = list(ev)
    for page in sorted(by):
        ids = by[page]
        prevs = [ev[i][3] for i in ids]
        rng.shuffle(prevs)
        for i, p in zip(ids, prevs):
            f, g, pg, _, c = ev[i]; out[i] = (f, g, pg, p, c)
    return out


def subsample(within, target, rng):
    out = []
    for f in range(5):
        pool = [e for e in within if e[0] == f]
        k = sum(e[0] == f for e in target)
        out += rng.sample(pool, k)
    return out


def boot(per_real, per_null, rng):
    gs = sorted(per_real)
    real, diff = [], []
    for _ in range(BOOTS):
        pick = [gs[j] for j in rng.integers(len(gs), size=len(gs))]
        n = sum(per_real[g][0] for g in pick)
        r = sum(per_real[g][1] for g in pick) / n
        real.append(r); diff.append(r - sum(per_null.get(g, 0.) for g in pick) / n)
    return dict(real_ci95=ci(real), real_minus_null_ci95=ci(diff), folio_groups=len(gs))


def d1(text):
    res = {}
    within = events(text, 'within')
    for kind in ['cross_line', 'cross_segment']:
        ev = events(text, kind)
        real, per = gain(ev)
        nulls, per_null = [], C.Counter()
        for r in range(REPS):
            g, pn = gain(permute_prev(ev, random.Random(SEED + 100 + r)))
            nulls.append(g)
            for k, v in pn.items():
                per_null[k] += v[1] / REPS
        res[kind] = dict(events=len(ev), real=real, null_mean=float(np.mean(nulls)), real_minus_null=real - float(np.mean(nulls)),
                         **boot(per, per_null, np.random.Generator(np.random.PCG64(SEED))))
    target = events(text, 'cross_line')
    subs = []
    for r in range(REPS):
        sub = subsample(within, target, random.Random(SEED + r))
        real, _ = gain(sub)
        null, _ = gain(permute_prev(sub, random.Random(SEED + 100 + r)))
        subs.append((real, null))
    W = float(np.mean([a - b for a, b in subs]))
    full, _ = gain(within)
    res['within_matched'] = dict(events_per_subsample=len(target), real_mean=float(np.mean([a for a, _ in subs])),
                                 null_mean=float(np.mean([b for _, b in subs])), real_minus_null=W,
                                 real_minus_null_range=[min(a - b for a, b in subs), max(a - b for a, b in subs)])
    res['within_all'] = dict(events=len(within), real=full)
    X, lo = res['cross_line']['real_minus_null'], res['cross_line']['real_minus_null_ci95']
    excl = lo[0] > 0 or lo[1] < 0
    res['verdict'] = 'persists' if (X >= W / 2 and excl) else 'vanishes' if (not excl and X < W / 4) else 'intermediate'
    return res


# ------------------------------------------------------------------ D2

def parts(t):
    return dict(first=t[0], body=''.join(t[1:-1]) if len(t) > 2 else '', last=t[-1])


def shuffle_segments(text, rng):
    out = []
    for l in text:
        segs = []
        for s in l['segments']:
            vals = [t for t in s if t is not None]
            rng.shuffle(vals)
            it = iter(vals)
            segs.append([None if t is None else next(it) for t in s])
        out.append(dict(l, segments=segs))
    return out


def d2(text):
    names = ['first', 'body', 'last']
    ev = events(text, 'within')
    shuffled = [events(shuffle_segments(text, random.Random(SEED + 200 + r)), 'within') for r in range(REPS)]
    out = {}
    for a in names:
        for b in names:
            xf, yf = (lambda t, a=a: parts(t)[a]), (lambda t, b=b: parts(t)[b])
            real, _ = gain(ev, xf, yf)
            null = float(np.mean([gain(s, xf, yf)[0] for s in shuffled]))
            out[f'{a}->{b}'] = dict(real=real, null_mean=null, real_minus_null=real - null)
    return out


# ------------------------------------------------------------------ D3

def shuffle_lines(text, rng):
    out = []
    for l in text:
        slots = flat(l)
        vals = [t for t in slots if t is not None]
        rng.shuffle(vals)
        it = iter(vals)
        new = [None if t is None else next(it) for t in slots]
        segs, k = [], 0
        for s in l['segments']:
            segs.append(new[k:k + len(s)]); k += len(s)
        out.append(dict(l, segments=segs))
    return out


def position_jsd(text):
    start = {p: C.Counter() for p in range(1, 7)}
    end = {q: C.Counter() for q in range(1, 4)}
    ref_first, ref_last = C.Counter(), C.Counter()
    for l in text:
        s = flat(l)
        n = len(s)
        if n < 9:
            continue
        for i, t in enumerate(s):
            if t is None:
                continue
            if i < 6:
                start[i + 1][t[0]] += 1
            if i >= n - 3:
                end[n - i][t[-1]] += 1
            if 6 <= i <= n - 4:
                ref_first[t[0]] += 1; ref_last[t[-1]] += 1
    return ({p: B.jsd(c, ref_first) for p, c in start.items()}, {q: B.jsd(c, ref_last) for q, c in end.items()},
            sum(1 for l in text if len(flat(l)) >= 9))


def d3(text, hands):
    s, e, lines = position_jsd(text)
    nulls = [position_jsd(shuffle_lines(text, random.Random(SEED + 300 + r))) for r in range(REPS)]
    out = dict(lines=lines,
               start={p: dict(real=s[p], null_mean=float(np.mean([n[0][p] for n in nulls])),
                              excess=s[p] - float(np.mean([n[0][p] for n in nulls]))) for p in s},
               end={q: dict(real=e[q], null_mean=float(np.mean([n[1][q] for n in nulls])),
                            excess=e[q] - float(np.mean([n[1][q] for n in nulls]))) for q in e})
    if hands:
        per = {}
        for h in sorted({hands[l['page']] for l in text}):
            sub = [l for l in text if hands[l['page']] == h]
            if sum(len(flat(l)) >= 9 for l in sub) < 100:
                continue
            s1, e1, n1 = position_jsd(sub)
            nn = [position_jsd(shuffle_lines(sub, random.Random(SEED + 300 + r))) for r in range(REPS)]
            per[h] = dict(lines=n1, start1_excess=s1[1] - float(np.mean([n[0][1] for n in nn])),
                          end1_excess=e1[1] - float(np.mean([n[1][1] for n in nn])))
        out['per_hand'] = per
    return out


# ------------------------------------------------------------------ D4

@functools.lru_cache(maxsize=None)
def similarity(a, b):
    if a == b:
        return 1.0
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return 1 - prev[-1] / max(len(a), len(b))


def neighbour_stats(text):
    hz = {d: [0, 0., 0] for d in range(1, 6)}
    vt = {k: [0, 0., 0] for k in range(1, 4)}
    pages = C.defaultdict(list)
    for l in text:
        s = flat(l)
        pages[l['page']].append(s)
        for d in hz:
            for a, b in zip(s, s[d:]):
                if a is not None and b is not None:
                    hz[d][0] += 1; hz[d][1] += similarity(a, b); hz[d][2] += a == b
    for lines in pages.values():
        for i, s in enumerate(lines):
            for k in vt:
                if i - k < 0:
                    continue
                for a, b in zip(s, lines[i - k]):
                    if a is not None and b is not None:
                        vt[k][0] += 1; vt[k][1] += similarity(a, b); vt[k][2] += a == b
    f = lambda v: dict(pairs=v[0], similarity=v[1] / v[0], identity=v[2] / v[0])
    return {d: f(v) for d, v in hz.items()}, {k: f(v) for k, v in vt.items()}


def permute_page_lines(text, rng):
    by = C.defaultdict(list)
    for i, l in enumerate(text):
        by[l['page']].append(i)
    out = list(text)
    for page in sorted(by):
        ids = by[page]
        perm = ids[:]
        rng.shuffle(perm)
        for i, j in zip(ids, perm):
            out[i] = dict(text[j], page=text[i]['page'])
    return out


def d4(text):
    h, v = neighbour_stats(text)
    hn = [neighbour_stats(shuffle_lines(text, random.Random(SEED + 400 + r)))[0] for r in range(REPS)]
    vn = [neighbour_stats(permute_page_lines(text, random.Random(SEED + 500 + r)))[1] for r in range(REPS)]
    ratio = lambda real, nulls, key: real[key] / float(np.mean([n[key] for n in nulls]))
    return dict(horizontal={d: dict(h[d], similarity_ratio=ratio(h[d], [n[d] for n in hn], 'similarity'),
                                    identity_ratio=ratio(h[d], [n[d] for n in hn], 'identity')) for d in h},
                vertical={k: dict(v[k], similarity_ratio=ratio(v[k], [n[k] for n in vn], 'similarity'),
                                  identity_ratio=ratio(v[k], [n[k] for n in vn], 'identity')) for k in v})


# ------------------------------------------------------------------ D5

def d5(sk):
    out = {}
    for stratum in ['all', 'A', 'B']:
        toks = B.tokens(sk[stratum])
        seen, curve = set(), {}
        for i, t in enumerate(toks, 1):
            seen.add(t)
            if i % 5000 == 0 or i == len(toks):
                curve[i] = len(seen)
        last = len(set(toks)) - len(set(toks[:-5000]))
        out[stratum] = dict(tokens=len(toks), types=len(set(toks)), new_types_last_5000=last, curve=curve)
    out['H2_rejected'] = out['all']['types'] > 2000 and out['all']['new_types_last_5000'] > 250
    pairs = C.Counter(); before = C.Counter()
    for t in B.tokens(sk['all']):
        c = C.Counter(t)
        singles = sorted(x for x, k in c.items() if k == 1)
        for i, a in enumerate(singles):
            for b in singles[i + 1:]:
                pairs[(a, b)] += 1
                before[(a, b)] += t.index(a) < t.index(b)
    shares = {f'{a}{b}': max(before[(a, b)], pairs[(a, b)] - before[(a, b)]) / pairs[(a, b)]
              for (a, b), n in pairs.items() if n >= 50}
    mixed = sorted(k for k, s in shares.items() if s < .9)
    out['H8'] = dict(pairs_tested=len(shares), pairs_below_090=len(mixed), min_majority_share=min(shares.values()),
                     median_majority_share=float(np.median(list(shares.values()))), rejected=len(mixed) >= 3)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, default=HERE / 'results.json')
    args = ap.parse_args()
    before = {p: sha(ROOT / p) for p in INPUTS}
    hands = {r['page']: r['hand_strict'] for r in csv.DictReader((ROOT / 'research/metadata_audit/faces.csv').open())}
    out = dict(authorship="Flo's Lobster", date='2026-12-07', study='Study 2b / checkpoint 27',
               protocol_sha256=before['research/diagnostics/PROTOCOL.md'], input_sha256=before, script_sha256=sha(__file__),
               seed=SEED, reps=REPS, bootstrap_draws=BOOTS,
               environment=dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform()),
               D1={}, D2={}, D3={}, D4={}, D5=None)
    for mode in ['eva', 'coalesced']:
        sk = B.skeletons(mode)
        out['D1'][mode] = {s: d1(sk[s]) for s in ['A', 'B', 'all']}
        out['D2'][mode] = {s: d2(sk[s]) for s in ['A', 'B']}
        out['D3'][mode] = {s: d3(sk[s], hands if s == 'B' else None) for s in ['A', 'B']}
        out['D4'][mode] = {s: d4(sk[s]) for s in ['A', 'B']}
        if mode == 'eva':
            out['D5'] = d5(sk)
        print(mode, 'complete', flush=True)
    assert {p: sha(ROOT / p) for p in INPUTS} == before
    args.output.write_text(json.dumps(out, sort_keys=True, indent=2) + '\n')


if __name__ == '__main__':
    main()
