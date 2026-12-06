#!/usr/bin/env python3
"""Study 2 signature battery (checkpoint 25): layout skeletons and the frozen statistics.

Reusable by Study 3: build a skeleton with `skeletons()`, pour any token stream into it with
`layout()`, and score it with `battery()`. A token is a tuple of components; None is an
uncertain slot. Never emits tokens or text. Flo's Lobster."""
import sys
sys.dont_write_bytecode = True
import collections as C, csv, hashlib, importlib.util, json, math, random, re
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SEED = 25061408
SHUFFLES = 19
BOOTS = 2000
UNK = ('<UNK>',)

_spec = importlib.util.spec_from_file_location('cp21', ROOT / 'research/old_french/edge_calibration/run.py')
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)  # checkpoint 21 edge model, unchanged


def components(word, mode):
    return tuple(word) if mode == 'eva' else tuple(re.findall('ch|sh|.', word))


# ------------------------------------------------------------------ skeletons

def page_groups():
    """page -> (folio group, fold), exactly as saved for checkpoints 19-24."""
    import gzip, pickle
    rows, _ = pickle.loads(gzip.decompress((ROOT / 'research/old_french/analysis/resume_state/voynich_segments.pkl.gz').read_bytes()))
    out = {}
    for r in rows:
        assert out.setdefault(r['page'], (r['group'], r['fold'])) == (r['group'], r['fold'])
    return out


def skeletons(mode):
    """Voynich H prose texts for strata 'all', 'A', 'B': lists of lines in archive order."""
    faces = {r['page']: r for r in csv.DictReader((ROOT / 'research/metadata_audit/faces.csv').open())}
    groups = page_groups()
    lines = []
    for raw in (ROOT / 'research/results/H_records.jsonl').open():
        r = json.loads(raw)
        if r['kind'][0] != 'P':
            continue
        segs = [[None if w is None else components(w, mode) for w in s] for s in r['segments'] if s]
        if not segs:
            continue
        g, f = groups[r['page']]
        lines.append(dict(page=r['page'], group=g, fold=f, marker=r['marker'],
                          language=faces[r['page']]['currier_language_strict'], segments=segs))
    return {'all': lines, 'A': [l for l in lines if l['language'] == 'A'], 'B': [l for l in lines if l['language'] == 'B']}


def certain_count(text):
    return sum(t is not None for l in text for s in l['segments'] for t in s)


def layout(stream, skeleton):
    """Fill the skeleton's certain slots, in order, from an iterable of tokens."""
    it = iter(stream)
    out = []
    for l in skeleton:
        segs = [[None if t is None else tuple(next(it)) for t in s] for s in l['segments']]
        out.append(dict(l, segments=segs))
    return out


def tokens(text):
    return [t for l in text for s in l['segments'] for t in s if t is not None]


# ------------------------------------------------------------------ fit statistics

def entropy(counter):
    n = sum(counter.values())
    return -sum(c / n * math.log2(c / n) for c in counter.values() if c)


def fit_statistics(text):
    toks = tokens(text)
    n = len(toks)
    comp = C.Counter(c for t in toks for c in t)
    trans = C.defaultdict(C.Counter)
    for t in toks:
        s = ('<S>',) + t + ('<E>',)
        for a, b in zip(s, s[1:]):
            trans[a][b] += 1
    total = sum(sum(v.values()) for v in trans.values())
    h2 = sum(sum(v.values()) / total * entropy(v) for v in trans.values())
    lens = np.array([len(t) for t in toks], dtype=float)
    hist = C.Counter(min(len(t), 10) for t in toks)
    types = C.Counter(toks)
    ranked = sorted(types.values(), reverse=True)
    slot = lambda idx: [entropy(C.Counter(t[i] for t in toks if len(t) > max(i, -i - 1))) for i in idx]
    return dict(tokens=n, h1=entropy(comp), h2_within=h2,
                len_mean=float(lens.mean()), len_sd=float(lens.std()),
                len_hist={str(k) if k < 10 else '10+': hist[k] / n for k in range(1, 11)},
                type_token=len(types) / n, hapax_share=sum(v == 1 for v in types.values()) / len(types),
                top10_share=sum(ranked[:10]) / n, top100_share=sum(ranked[:100]) / n,
                slot_entropy_start=slot([0, 1, 2]), slot_entropy_end=slot([-1, -2, -3]))


# ------------------------------------------------------------------ held-out statistics

def segment_rows(text):
    return [dict(id=l['page'], group=l['group'], unit=l['group'], fold=l['fold'], metadata={}, words=s)
            for l in text for s in l['segments']]


def edge_gain(text):
    rs, K = R.prepare(segment_rows(text))
    ts = R.tables(rs, K)
    models, _ = R.fit(ts, K)
    sc = R.score(ts, models, K)
    per = C.defaultdict(lambda: [0, 0.])
    for z in sc.values():
        per[z['group']][0] += z['tokens']; per[z['group']][1] += z['gain_sum']
    n = sum(v[0] for v in per.values())
    return sum(v[1] for v in per.values()) / n, dict(per)


def bigram_gain(text):
    """Whole-token analogue of the checkpoint 21 model (sparse)."""
    events = []  # (fold, group, prev or None, current)
    for l in text:
        for s in l['segments']:
            prev = None
            for t in s:
                if t is None:
                    prev = None
                    continue
                events.append((l['fold'], l['group'], prev, t))
                prev = t
    per = C.defaultdict(lambda: [0, 0.])
    for f in range(5):
        train = [e for e in events if e[0] != f]
        u = C.Counter(e[3] for e in train)
        N, V = sum(u.values()), len(u) + 1
        ctx = C.defaultdict(C.Counter)
        for e in train:
            if e[2] is not None:
                ctx[e[2]][e[3]] += 1
        nctx = {k: sum(v.values()) for k, v in ctx.items()}
        for fold, g, x, y in (e for e in events if e[0] == f):
            uy = u.get(y, 0)  # unseen target -> UNK, zero count
            p = (uy + .1) / (N + .1 * V)
            if x is not None and nctx.get(x, 0) > 0:
                q = (ctx[x].get(y, 0) + 20 * p) / (nctx[x] + 20)
            else:
                q = p
            per[g][0] += 1
            per[g][1] += math.log2(q) - math.log2(p)
    n = sum(v[0] for v in per.values())
    return sum(v[1] for v in per.values()) / n, dict(per)


def jsd(c1, c2):
    keys = set(c1) | set(c2)
    n1, n2 = sum(c1.values()), sum(c2.values())
    p = {k: c1.get(k, 0) / n1 for k in keys}
    q = {k: c2.get(k, 0) / n2 for k in keys}
    m = {k: (p[k] + q[k]) / 2 for k in keys}
    kl = lambda a: sum(a[k] * math.log2(a[k] / m[k]) for k in keys if a[k] > 0)
    return (kl(p) + kl(q)) / 2


def line_positions(line):
    """(initial token or None, final token or None, interior tokens) for one physical line."""
    slots = [t for s in line['segments'] for t in s]
    first, last = slots[0], slots[-1]
    interior = [t for i, t in enumerate(slots) if t is not None and i not in (0, len(slots) - 1)]
    return first, last, interior


def line_statistics(text):
    out = {}
    for name, lines in [('all', text), ('continuation', [l for l in text if l['marker'] == '+'])]:
        ini, fin, mid_first, mid_last = C.Counter(), C.Counter(), C.Counter(), C.Counter()
        for l in lines:
            a, b, mid = line_positions(l)
            if a is not None:
                ini[a[0]] += 1
            if b is not None:
                fin[b[-1]] += 1
            for t in mid:
                mid_first[t[0]] += 1; mid_last[t[-1]] += 1
        out[name] = dict(lines=len(lines), initial_tokens=sum(ini.values()), final_tokens=sum(fin.values()),
                         line_start_jsd=jsd(ini, mid_first), line_end_jsd=jsd(fin, mid_last))
    return out


def edit1(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    s, l = (a, b) if len(a) < len(b) else (b, a)
    i = 0
    while i < len(s) and s[i] == l[i]:
        i += 1
    return s[i:] == l[i + 1:]


def pair_counts(text):
    per = C.defaultdict(lambda: [0, 0])  # group -> [identical, edit-distance-1]
    for l in text:
        for s in l['segments']:
            for a, b in zip(s, s[1:]):
                if a is None or b is None:
                    continue
                per[l['group']][0] += a == b
                per[l['group']][1] += edit1(a, b)
    return per


def repeat_statistics(text, shuffles=SHUFFLES, seed=SEED):
    obs = pair_counts(text)
    exp = C.defaultdict(lambda: [0., 0.])
    for rep in range(shuffles):
        rng = random.Random(seed + rep)
        sh = []
        for l in text:
            segs = []
            for s in l['segments']:
                vals = [t for t in s if t is not None]
                rng.shuffle(vals)
                it = iter(vals)
                segs.append([None if t is None else next(it) for t in s])
            sh.append(dict(l, segments=segs))
        for g, (i, e) in pair_counts(sh).items():
            exp[g][0] += i / shuffles; exp[g][1] += e / shuffles
    groups = {g: dict(identical=obs[g][0], identical_expected=exp[g][0], near=obs[g][1], near_expected=exp[g][1])
              for g in set(obs) | set(exp)}
    tot = lambda k: sum(v[k] for v in groups.values())
    return dict(adjacent_repeat_ratio=tot('identical') / tot('identical_expected'),
                near_repeat_ratio=tot('near') / tot('near_expected'),
                identical_pairs=tot('identical'), near_pairs=tot('near')), groups


# ------------------------------------------------------------------ battery and uncertainty

def ci(x):
    return np.quantile(np.asarray(x), [.025, .975], method='inverted_cdf').tolist()


def battery(text, bootstrap=True):
    edge, edge_g = edge_gain(text)
    big, big_g = bigram_gain(text)
    rep, rep_g = repeat_statistics(text)
    out = dict(fit=fit_statistics(text),
               held_out=dict(edge_gain=edge, bigram_gain=big, lines=line_statistics(text), **rep))
    if bootstrap:
        names = sorted(edge_g)
        idx = np.random.Generator(np.random.PCG64(SEED)).integers(len(names), size=(BOOTS, len(names)))
        def draws(fn):
            return ci([fn([names[j] for j in row]) for row in idx])
        out['held_out_ci95'] = dict(
            edge_gain=draws(lambda gs: sum(edge_g[g][1] for g in gs) / sum(edge_g[g][0] for g in gs)),
            bigram_gain=draws(lambda gs: sum(big_g[g][1] for g in gs) / sum(big_g[g][0] for g in gs)),
            adjacent_repeat_ratio=draws(lambda gs: sum(rep_g.get(g, {}).get('identical', 0) for g in gs) /
                                        sum(rep_g.get(g, {}).get('identical_expected', 0) for g in gs)),
            near_repeat_ratio=draws(lambda gs: sum(rep_g.get(g, {}).get('near', 0) for g in gs) /
                                    sum(rep_g.get(g, {}).get('near_expected', 0) for g in gs)),
            folio_groups=len(names))
    return out
