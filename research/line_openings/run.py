#!/usr/bin/env python3
"""Line-openings study (log checkpoint 37). Implements PROTOCOL.md, frozen at 845831a.
Writes aggregate statistics only: no transcription text, no per-page or per-group entries.

  PYTHONDONTWRITEBYTECODE=1 uv run python -B research/line_openings/run.py \
      --raw-dir ~/.cache/voynich-transliterations /tmp/line-openings.json

Flo's Lobster"""
import sys
sys.dont_write_bytecode = True
import argparse, collections as C, csv, gzip, hashlib, importlib.util, json, math, platform, random, re
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SEED = 20261207
BOOTS = 2000
PERMS = 1999
LAGS = range(1, 7)
UNK = '<UNK>'
INPUTS = [
    'research/line_openings/PROTOCOL.md', 'research/line_openings/run.py',
    'research/results/H_records.jsonl', 'research/metadata_audit/faces.csv',
    'research/signature/battery.py', 'research/old_french/edge_calibration/run.py',
    'research/old_french/analysis/resume_state/voynich_segments.pkl.gz',
    'research/analyze_structure.py', 'research/program/seal.py',
    'research/transliteration/run.py', 'research/transliteration/fetch.py',
    'resources/LSI_ivtff_0d.txt',
    'research/old_french/analysis/corpus_words.json.gz', 'research/old_french/analysis/corpus_audit.json',
    'research/corpora/latin_alc/words.json.gz', 'research/corpora/latin_alc/audit.json',
]
CORPORA = {
    'French': ('research/old_french/analysis/corpus_audit.json', 'research/old_french/analysis/corpus_words.json.gz'),
    'Latin': ('research/corpora/latin_alc/audit.json', 'research/corpora/latin_alc/words.json.gz'),
}


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


B = _load('battery', 'research/signature/battery.py')


# ====================================================================== statistics (pure functions)

def para_counts(vals, d=1, pair_ok=None):
    """One paragraph. vals: one value per continuation line, None where the line has no opening.
    Returns (n, P_d, O_d, E_d) under the null that permutes values among the lines that have one."""
    present = [v for v in vals if v is not None]
    n = len(present)
    if n < 2:
        return n, 0, 0, 0.0
    q = sum(c * (c - 1) for c in C.Counter(present).values()) / (n * (n - 1))
    P = O = 0
    for i in range(len(vals) - d):
        a, b = vals[i], vals[i + d]
        if a is None or b is None or (pair_ok is not None and not pair_ok(i, i + d)):
            continue
        P += 1
        O += a == b
    return n, P, O, P * q


_IDX = {}


def boot_index(k):
    """A fresh PCG64(SEED) per statistic: the same draws for every statistic over k groups."""
    if k not in _IDX:
        _IDX[k] = np.random.Generator(np.random.PCG64(SEED)).integers(k, size=(BOOTS, k))
    return _IDX[k]


def boot_ratio(names, num, den):
    """95% interval of sum(num)/sum(den) over resampled folio groups."""
    idx = boot_index(len(names))
    a = np.array([num.get(g, 0.0) for g in names], float)[idx].sum(1)
    b = np.array([den.get(g, 0.0) for g in names], float)[idx].sum(1)
    ok = b > 0
    return B.ci(a[ok] / b[ok]) if ok.any() else [float('nan')] * 2


def ratio(paras, names, d=1, min_n=3, pair_ok=None):
    """paras: list of (group, vals). Match ratio at lag d over paragraphs with n >= min_n."""
    O, E, P = C.Counter(), C.Counter(), C.Counter()
    for k, (g, vals) in enumerate(paras):
        ok = None if pair_ok is None else (lambda i, j, k=k: pair_ok(k, i, j))
        n, p, o, e = para_counts(vals, d, ok)
        if n >= min_n:
            O[g] += o; E[g] += e; P[g] += p
    so, se, sp = sum(O.values()), sum(E.values()), sum(P.values())
    return dict(pairs=sp, observed=so, expected=se, R=so / se if se else None,
                ci95=boot_ratio(names, O, E) if se else None)


def permutation_p(paras, stratum, d=1, min_n=3):
    """One-sided p for a deficit: (1 + #{perm matches <= observed}) / (PERMS + 1)."""
    rng = random.Random('perm/' + stratum)
    use = [vals for _, vals in paras if sum(v is not None for v in vals) >= min_n]
    obs = sum(para_counts(v, d)[2] for v in use)
    exp = sum(para_counts(v, d)[3] for v in use)
    perm = []
    for _ in range(PERMS):
        tot = 0
        for vals in use:
            slots = [i for i, v in enumerate(vals) if v is not None]
            vs = [vals[i] for i in slots]
            rng.shuffle(vs)
            new = list(vals)
            for i, v in zip(slots, vs):
                new[i] = v
            tot += para_counts(new, d)[2]
        perm.append(tot)
    return dict(p=(1 + sum(t <= obs for t in perm)) / (PERMS + 1), permutation_mean=float(np.mean(perm)),
                permutation_sd=float(np.std(perm, ddof=1)), exact_expectation=exp, permutations=PERMS)


def lag1_pairs(paras, pair_ok=None):
    """All lag-1 pairs (group, above, below), every paragraph, including n = 2."""
    out = []
    for k, (g, vals) in enumerate(paras):
        for i in range(len(vals) - 1):
            a, b = vals[i], vals[i + 1]
            if a is None or b is None or (pair_ok is not None and not pair_ok(k, i, i + 1)):
                continue
            out.append((g, a, b))
    return out


def _golden(ll, rows):
    """Maximise ll(x) row-wise on ln(alpha) in [-8, 3] by golden-section search, 80 iterations."""
    gr = (math.sqrt(5) - 1) / 2
    lo, hi = np.full(rows, -8.0), np.full(rows, 3.0)
    for _ in range(80):
        x1, x2 = hi - gr * (hi - lo), lo + gr * (hi - lo)
        left = ll(x1) > ll(x2)
        hi = np.where(left, x2, hi)
        lo = np.where(left, lo, x1)
    return (lo + hi) / 2


def _alpha_rows(S, U, L):
    """Row-wise M1 fit. S: matches (R,), U: counts of the glyph above (R,G), L: counts below (R,G).
    M0 from the lower lines with k = 0.5; glyphs unseen below are UNK."""
    inV = L > 0
    den = (L.sum(1) + 0.5 * (inV.sum(1) + 1))[:, None]
    m = np.where(inV, (L + 0.5) / den, 0.0)
    m_unk = 0.5 / den[:, 0]
    Uv = np.where(inV, U, 0.0)
    u_unk = np.where(inV, 0.0, U).sum(1)

    def ll(x):
        ex = np.exp(x)
        return S * x - (Uv * np.log1p(m * (ex[:, None] - 1))).sum(1) - u_unk * np.log1p(m_unk * (ex - 1))
    return np.exp(_golden(ll, len(S)))


def alpha(pairs, names=None):
    """M1's alpha (an odds ratio) on lag-1 pairs; with names, a folio-group bootstrap interval in
    which M0 and alpha are refitted per draw."""
    if not pairs:
        return dict(pairs=0, alpha=None, ci95=None)
    glyphs = sorted({a for _, a, _ in pairs} | {b for _, _, b in pairs})
    gi = {g: i for i, g in enumerate(glyphs)}
    groups = names if names is not None else sorted({g for g, _, _ in pairs}, key=str)
    ni = {g: i for i, g in enumerate(groups)}
    S = np.zeros(len(groups)); U = np.zeros((len(groups), len(glyphs))); L = np.zeros_like(U)
    for g, a, b in pairs:
        S[ni[g]] += a == b; U[ni[g], gi[a]] += 1; L[ni[g], gi[b]] += 1
    full = float(_alpha_rows(S.sum(0, keepdims=True), U.sum(0, keepdims=True), L.sum(0, keepdims=True))[0])
    out = dict(pairs=len(pairs), matches=int(S.sum()), alpha=full, ci95=None)
    if names is not None:
        idx = boot_index(len(groups))
        Sb, Ub, Lb = S[idx].sum(1), U[idx].sum(1), L[idx].sum(1)
        ok = Lb.sum(1) > 0
        out['ci95'] = B.ci(_alpha_rows(Sb[ok], Ub[ok], Lb[ok]))
    return out


class Models:
    """M0, M1, M2 fitted on lag-1 pairs (PROTOCOL 'Structure beyond avoidance')."""

    def __init__(self, pairs):
        low = C.Counter(b for _, _, b in pairs)
        self.V = sorted(low) + [UNK]
        self.N = sum(low.values())
        self.m0 = {g: (low[g] + 0.5) / (self.N + 0.5 * len(self.V)) for g in self.V}
        mapped = [(self.v(a), b) for _, a, b in pairs]
        self.up = C.Counter(a for a, _ in mapped)
        self.pair = C.Counter(mapped)
        S = np.array([float(sum(a == b for a, b in mapped))])
        U = np.array([[float(self.up[g]) for g in self.V]])
        m = np.array([self.m0[g] for g in self.V])

        def ll(x):
            ex = np.exp(x)
            return S * x - (U * np.log1p(m * (ex[:, None] - 1))).sum(1)
        self.alpha = float(np.exp(_golden(ll, 1))[0])

    def v(self, g):
        return g if g in self.m0 else UNK

    def p0(self, b):
        return self.m0[self.v(b)]

    def p1(self, b, a, alpha=None):
        al = self.alpha if alpha is None else alpha
        a, b = self.v(a), self.v(b)
        return self.m0[b] * (al if a == b else 1.0) / (1 - self.m0[a] + al * self.m0[a])

    def p2(self, b, a):
        a, b = self.v(a), self.v(b)
        return (self.pair[a, b] + 20 * self.p1(b, a)) / (self.up[a] + 20)

    def sampler(self, kind, alpha=None):
        """draw(rng, above) -> glyph; above None means draw from M0."""
        cum0 = np.cumsum([self.m0[g] for g in self.V]).tolist()
        table = {}
        for a in self.V:
            w = [self.p1(b, a, alpha) if kind == 'M1' else self.p2(b, a) for b in self.V]
            table[a] = np.cumsum(w).tolist()

        def draw(rng, above):
            cum = cum0 if above is None else table[self.v(above)]
            return rng.choices(self.V, cum_weights=cum)[0]
        return draw


def simulate(paras, draw, rng):
    """New openings on the same line structure: each line that has an opening gets one drawn given
    the line above, or from M0 when the line above has none or is the paragraph's first."""
    out = []
    for g, vals in paras:
        new, prev = [], None
        for v in vals:
            if v is None:
                new.append(None); prev = None
            else:
                prev = draw(rng, prev); new.append(prev)
        out.append((g, new))
    return out


def lag_profile(paras, names, stratum, sims=200):
    """R_d for d = 1..6 with a reference band simulated from M1 at alpha_sim, the value at which the
    mean simulated R_1 equals the observed R_1."""
    obs = {d: ratio(paras, names, d) for d in LAGS}
    model = Models(lag1_pairs(paras))
    rng = random.Random('lagsim/' + stratum)

    def r1(al, k):
        draw = model.sampler('M1', al)
        return float(np.mean([ratio_plain(simulate(paras, draw, rng), 1) for _ in range(k)]))
    lo, hi = -3.0, 1.0
    for _ in range(10):
        mid = (lo + hi) / 2
        if r1(math.exp(mid), 20) < obs[1]['R']:
            lo = mid
        else:
            hi = mid
    a_sim = math.exp((lo + hi) / 2)
    draw = model.sampler('M1', a_sim)
    runs = [[ratio_plain(s, d) for d in LAGS] for s in (simulate(paras, draw, rng) for _ in range(sims))]
    arr = np.array(runs, float)
    band = {d: dict(median=float(np.median(arr[:, i])), band95=B.ci(arr[:, i])) for i, d in enumerate(LAGS)}
    return dict(observed={d: {k: obs[d][k] for k in ('pairs', 'observed', 'expected', 'R', 'ci95')} for d in LAGS},
                alpha_sim=a_sim, fitted_alpha=model.alpha, simulated=band, simulations=sims)


def ratio_plain(paras, d=1, min_n=3):
    O = E = 0.0
    for _, vals in paras:
        n, _, o, e = para_counts(vals, d)
        if n >= min_n:
            O += o; E += e
    return O / E if E else float('nan')


def transition_table(paras, min_expected=5.0, min_n=3):
    O, E = C.Counter(), C.Counter()
    for _, vals in paras:
        present = [v for v in vals if v is not None]
        n = len(present)
        if n < min_n:
            continue
        cnt = C.Counter(present)
        P = 0
        for a, b in zip(vals, vals[1:]):
            if a is not None and b is not None:
                P += 1; O[a, b] += 1
        for g in cnt:
            for h in cnt:
                E[g, h] += P * (cnt[g] * (cnt[g] - 1) if g == h else cnt[g] * cnt[h]) / (n * (n - 1))
    cells = [dict(above=g, below=h, observed=O[g, h], expected=E[g, h], ratio=O[g, h] / E[g, h],
                  post_hoc=(g, h) == ('q', 'c'))
             for (g, h) in sorted(E) if g != h and E[g, h] >= min_expected]
    diag = [dict(glyph=g, observed=O[g, g], expected=E[g, g], ratio=O[g, g] / E[g, g] if E[g, g] else None)
            for g in sorted({g for g, _ in E})]
    return dict(off_diagonal=cells, diagonal=diag)


def held_out(lines, names):
    """lines: list of (group, fold, vals) per paragraph. Five-fold rotation; gains in bits per pair."""
    g1, g2, cnt = C.Counter(), C.Counter(), C.Counter()
    for f in sorted({f for _, f, _ in lines}):
        train = lag1_pairs([(g, v) for g, ff, v in lines if ff != f])
        test = lag1_pairs([(g, v) for g, ff, v in lines if ff == f])
        if not train or not test:
            continue
        m = Models(train)
        for g, a, b in test:
            l0, l1, l2 = math.log2(m.p0(b)), math.log2(m.p1(b, a)), math.log2(m.p2(b, a))
            g1[g] += l1 - l0; g2[g] += l2 - l1; cnt[g] += 1
    n = sum(cnt.values())
    if not n:
        return None
    return dict(test_pairs=n,
                m1_over_m0=dict(gain=sum(g1.values()) / n, ci95=boot_ratio(names, g1, cnt)),
                m2_over_m1=dict(gain=sum(g2.values()) / n, ci95=boot_ratio(names, g2, cnt)))


def power_check(lines, names, stratum, sims=200):
    """How often the held-out M2 - M1 interval lies above 0 on texts simulated from fitted M2
    (an upper bound on power) and from fitted M1 (the test's size)."""
    paras = [(g, v) for g, _, v in lines]
    model = Models(lag1_pairs(paras))
    out = {}
    for kind in ('M2', 'M1'):
        rng = random.Random(kind.lower() + 'sim/' + stratum)
        draw = model.sampler(kind)
        hits = 0
        for _ in range(sims):
            sim = simulate(paras, draw, rng)
            res = held_out([(g, f, s[1]) for (g, f, _), s in zip(lines, sim)], names)
            hits += res['m2_over_m1']['ci95'][0] > 0
        out['rate_above_0_from_' + kind] = hits / sims
    out['simulations'] = sims
    return out


# ====================================================================== section 3 (pure)

def deletion_measures(tok, known, mode='coalesced'):
    """tok: token string. Six indicator measures of PROTOCOL section 3, in `mode` components."""
    c = B.components(tok, mode)
    kw = known(tok)
    d1 = known(''.join(c[1:]))
    d2 = known(''.join(c[:1] + c[2:]))
    dl = known(''.join(c[:-1]))
    return [kw, d1, d2, dl, (not kw) and d1, (not kw) and d2]


MEASURES = ['K_whole', 'K_del1', 'K_del2', 'K_delL', 'D1', 'D2']


def matched_contrasts(scored, interior, names):
    """scored, interior: lists of (group, cell, measures). Interior is reweighted to the scored group's
    cell distribution; cells without interior support are dropped from both sides. Returns contrasts
    (scored minus matched interior) with folio-group bootstrap intervals, weights recomputed per draw."""
    cells = sorted({c for _, c, _ in scored} | {c for _, c, _ in interior})
    ci_ = {c: i for i, c in enumerate(cells)}
    ni = {g: i for i, g in enumerate(names)}
    M = len(MEASURES)
    SC = np.zeros((len(names), len(cells))); SS = np.zeros((len(names), len(cells), M))
    IC = np.zeros_like(SC); IS = np.zeros_like(SS)
    for g, c, m in scored:
        SC[ni[g], ci_[c]] += 1; SS[ni[g], ci_[c]] += m
    for g, c, m in interior:
        IC[ni[g], ci_[c]] += 1; IS[ni[g], ci_[c]] += m

    def contrast(sc, ss, ic, is_):
        sup = (ic > 0) & (sc > 0)
        w = sc[sup]
        if not w.sum():
            return np.full(M + 1, np.nan), 0.0
        a = ss[sup].sum(0) / w.sum()
        b = (w[:, None] * (is_[sup] / ic[sup][:, None])).sum(0) / w.sum()
        d = a - b
        return np.append(d, d[4] - d[5]), float(sc[(ic == 0) & (sc > 0)].sum())
    full, dropped = contrast(SC.sum(0), SS.sum(0), IC.sum(0), IS.sum(0))
    sup = (IC.sum(0) > 0) & (SC.sum(0) > 0)
    w = SC.sum(0)[sup]
    means = SS.sum(0)[sup].sum(0) / w.sum()
    matched = (w[:, None] * (IS.sum(0)[sup] / IC.sum(0)[sup][:, None])).sum(0) / w.sum()
    idx = boot_index(len(names))
    draws = np.array([contrast(SC[r].sum(0), SS[r].sum(0), IC[r].sum(0), IS[r].sum(0))[0] for r in idx])
    labels = MEASURES + ['D1_minus_D2']
    out = dict(scored_tokens=int(SC.sum()), dropped_without_interior_support=int(dropped),
               interior_tokens=int(IC.sum()))
    for i, lab in enumerate(labels):
        col = draws[:, i]
        col = col[~np.isnan(col)]
        out[lab] = dict(contrast=float(full[i]), ci95=B.ci(col),
                        **({} if i >= M else dict(scored_mean=float(means[i]), matched_interior_mean=float(matched[i]))))
    return out


def section3_reading(c):
    above = lambda k: c[k]['ci95'][0] > 0
    c1, c2, c3 = above('D1'), above('D1_minus_D2'), above('K_del1')
    reading = ('addition' if c1 and c2 and c3 else
               'first glyph differs; addition not shown' if c1 and c2 else 'unresolved')
    return dict(condition_1=bool(c1), condition_2=bool(c2), condition_3=bool(c3), reading=reading)


# ====================================================================== data

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def nonempty(segments):
    return [s for s in segments if s]


def opening(segs, mode='eva', k=0):
    """First component of the first slot of segment k (0-based among non-empty segments), or None."""
    if len(segs) <= k or segs[k][0] is None:
        return None
    return B.components(segs[k][0], mode)[0]


def flat(segs):
    return [t for s in segs for t in s]


def slot_value(segs, what):
    f = flat(segs)
    if what in ('token2', 'token3', 'token4'):
        k = int(what[-1]) - 1
        return B.components(f[k], 'eva')[0] if len(f) > k and f[k] is not None else None
    if what == 'first_token_second_component':
        c = B.components(f[0], 'eva') if f and f[0] is not None else ()
        return c[1] if len(c) > 1 else None
    if what == 'first_token_whole':
        return f[0] if f and f[0] is not None else None
    if what == 'last_token_last_component':
        return B.components(f[-1], 'eva')[-1] if f and f[-1] is not None else None
    raise ValueError(what)


SLOTS = ['token2', 'token3', 'token4', 'first_token_second_component', 'first_token_whole',
         'last_token_last_component']


def h_paragraphs(records, kind='P0'):
    """Maximal runs of consecutive `kind` records on one page in which every record after the first
    has marker '+' and follows a record without '<$>' (the rule of research/run_controls.py)."""
    out, cur, prev = [], None, None
    for r in records:
        if r['kind'] != kind:
            cur = prev = None
            continue
        if cur is not None and prev['page'] == r['page'] and r['marker'] == '+' and '<$>' not in prev['body']:
            cur.append(r)
        else:
            cur = [r]; out.append(cur)
        prev = r
    return out


def zl_paragraphs(records, kind='P0'):
    """ZL's own marks: no line after the first has '<%>', no line before the last has '<$>';
    a record of any other kind ends the run."""
    out, cur, prev = [], None, None
    for r in records:
        if r['kind'] != kind:
            cur = prev = None
            continue
        if cur is not None and prev['page'] == r['page'] and '<%>' not in r['raw'] and '<$>' not in prev['raw']:
            cur.append(r)
        else:
            cur = [r]; out.append(cur)
        prev = r
    return out


LSI_LINE = re.compile(r'^<(f[^.,]+)\.(\d+[a-z]?),([@+*=&~]?)([^;]+);([A-Z])>\s*(.*)')


def lsi_layers(path, codes, clean):
    out = {c: {} for c in codes}
    for line in Path(path).read_text(encoding='latin-1').splitlines():
        m = LSI_LINE.match(line)
        if m and m.group(5) in out:
            out[m.group(5)][m.group(1), m.group(2), m.group(4)] = nonempty(clean(m.group(6), 'split'))
    return out


class Data:
    def __init__(self, raw_dir):
        AS = _load('analyze_structure', 'research/analyze_structure.py')
        SEAL = _load('seal', 'research/program/seal.py')
        T = _load('translit', 'research/transliteration/run.py')
        self.faces = {r['page']: r for r in csv.DictReader((ROOT / 'research/metadata_audit/faces.csv').open())}
        self.groups = B.page_groups()
        sealed = SEAL.sealed_groups()
        self.open_page = lambda page: page in self.groups and not SEAL.is_sealed(self.groups[page][0], sealed)
        self.H = [json.loads(l) for l in (ROOT / 'research/results/H_records.jsonl').open()]
        for r in self.H:
            r['segs'] = nonempty(r['segments'])
        # the loader must agree with the Study 2 skeletons line for line
        mine = [[[None if w is None else B.components(w, 'eva') for w in s] for s in r['segs']]
                for r in self.H if r['kind'][0] == 'P' and r['segs']]
        assert mine == [l['segments'] for l in B.skeletons('eva')['all']], 'loader differs from battery.skeletons'
        zpath = Path(raw_dir).expanduser() / T.FETCH.NAME
        assert sha(zpath) == T.FETCH.SHA256, 'ZL file does not match the frozen hash'
        self.zl_sha = T.FETCH.SHA256
        self.ZL = {v: T.zl_records(zpath, v) for v in ('primary', 'alternative')}
        for v in self.ZL.values():
            for r in v:
                r['segs'] = nonempty(r['segments'])
        self.layers = lsi_layers(ROOT / 'resources/LSI_ivtff_0d.txt', 'FC', AS.clean)

    def lang(self, page):
        return self.faces[page]['currier_language_strict']

    def group(self, page):
        return self.groups[page][0]

    def fold(self, page):
        return self.groups[page][1]


def corpus(name):
    audit, archive = (ROOT / p for p in CORPORA[name])
    rows = json.loads(audit.read_text())['files']
    words = json.loads(gzip.decompress(archive.read_bytes()))
    ids = sorted(r['id'] for r in rows if not r.get('excluded_unsupported_words')
                 and (name != 'French' or r['metadata']['siècle'] in ('14', '15')))
    return {i: words[i] for i in ids}


def word_stream(works, seed):
    """Works in sorted-id order, shuffled by Random(seed), concatenated, started at a uniform word
    offset drawn by the same generator, wrapping around."""
    rng = random.Random(seed)
    ids = sorted(works)
    rng.shuffle(ids)
    off = rng.randrange(sum(len(works[i]) for i in ids))
    k = 0
    while off >= len(works[ids[k]]):
        off -= len(works[ids[k]]); k += 1
    while True:
        w = works[ids[k]]
        for j in range(off, len(w)):
            yield w[j]
        off = 0
        k = (k + 1) % len(ids)


def lay(layout, paragraphs, words):
    """paragraphs: list of lists of segs (certain slots are strings, uncertain None). Returns, per
    paragraph, one dict per line with 'open' and, for W, the flat tokens."""
    letters = (ch for w in words for ch in w) if layout == 'E' else None
    pending, out = None, []
    for para in paragraphs:
        rows = []
        for segs in para:
            f = flat(segs)
            first_ok = bool(f) and f[0] is not None
            if layout == 'W':
                toks = [None if t is None else next(words) for t in f]
                rows.append(dict(open=toks[0][0] if first_ok else None, toks=toks))
            elif layout == 'E':
                toks = [None if t is None else next(letters) for t in f]
                rows.append(dict(open=toks[0] if first_ok else None))
            else:
                cap = sum(t is not None for t in f)
                placed, first = 0, None
                while cap > 0:
                    w = pending if pending is not None else next(words)
                    pending = None
                    if placed == 0 or placed + len(w) <= cap:
                        if placed == 0:
                            first = w[0]
                        placed += len(w)
                        if placed >= cap:
                            break
                    else:
                        pending = w
                        break
                rows.append(dict(open=first if first_ok else None, letters=placed, capacity=cap))
        out.append(rows)
    return out


def plant(laid, words, stratum, p=0.5):
    """Positive control on a W layout: replace the first word of a continuation line whose opening
    letter equals that of the line above (after any replacement), with probability p, by the next
    word in the stream whose first letter differs."""
    rng = random.Random('plant/' + stratum)
    n = 0
    for rows in laid:
        for i in range(1, len(rows)):
            a, b = rows[i - 1]['open'], rows[i]['open']
            if a is None or b is None or a != b or rng.random() >= p:
                continue
            w = next(words)
            while w[0] == a:
                w = next(words)
            rows[i]['toks'][0] = w
            rows[i]['open'] = w[0]
            n += 1
    return n


# ====================================================================== the study

def stratum_paras(D, records, builder, lang, value, kind='P0'):
    """Unsealed paragraphs of one Currier language as (group, fold, vals, recs), continuation lines only."""
    out = []
    for p in builder(records, kind):
        page = p[0]['page']
        if page not in D.faces or not D.open_page(page) or D.lang(page) != lang:
            continue
        out.append((D.group(page), D.fold(page), [value(r) for r in p[1:]], p))
    return out


def names_of(paras):
    return sorted({g for g, *_ in paras}, key=str)


def core(paras, names, stratum=None):
    pv = [(g, v) for g, _, v, _ in paras]
    out = dict(folio_groups=len(names), paragraphs=len(pv),
               paragraphs_n_ge_3=sum(sum(x is not None for x in v) >= 3 for _, v in pv),
               lag1=ratio(pv, names), alpha=alpha(lag1_pairs(pv), names))
    if stratum:
        out['permutation'] = permutation_p(pv, stratum)
    return out


def agreement(paras_a, paras_b):
    n = eq = 0
    for (_, _, va, _), (_, _, vb, _) in zip(paras_a, paras_b):
        for a, b in zip(va, vb):
            if a is not None and b is not None:
                n += 1; eq += a == b
    return dict(lines=n, same_opening=eq, share=eq / n if n else None)


def study(raw_dir):
    assert platform.python_version() == '3.12.3' and np.__version__ == '2.4.6'
    D = Data(raw_dir)
    res = dict(environment=dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform()),
               sha256={p: sha(ROOT / p) for p in INPUTS}, zl_sha256=D.zl_sha,
               protocol_commit='845831a', strata={})
    zmap = {(r['page'], r['line']): r for r in D.ZL['primary'] if r['kind'][0] == 'P'}
    zalt = {(r['page'], r['line']): r for r in D.ZL['alternative']}
    zl_excluded = sum(1 for r in D.ZL['primary'] if r['kind'] == 'P0' and r['page'] not in D.groups)
    works = {name: corpus(name) for name in CORPORA}
    res['corpora'] = {name: dict(works=len(w), words=sum(map(len, w.values()))) for name, w in works.items()}
    res['zl_p0_lines_on_pages_without_folio_group'] = zl_excluded

    for L in ('A', 'B'):
        S = res['strata'][L] = {}
        H = stratum_paras(D, D.H, h_paragraphs, L, lambda r: opening(r['segs']))
        names = names_of(H)
        pv = [(g, v) for g, _, v, _ in H]

        # ---- 1. primary, effect size, encoding
        S['primary_H'] = core(H, names, L)
        Hc = stratum_paras(D, D.H, h_paragraphs, L, lambda r: opening(r['segs'], 'coalesced'))
        S['coalesced_H'] = core(Hc, names)

        # ---- other transcriptions
        def both(r, layer_opening):
            return layer_opening if opening(r['segs']) is not None else None
        zl_on_h = stratum_paras(D, D.H, h_paragraphs, L, lambda r: both(
            r, opening(zmap[r['page'], r['line']]['segs']) if (r['page'], r['line']) in zmap else None))
        h_on_zl = [(g, f, [a if b is not None else None for a, b in zip(v, vz)], p)
                   for (g, f, v, p), (_, _, vz, _) in zip(H, zl_on_h)]
        S['ZL_on_H_paragraphs'] = dict(layer=core(zl_on_h, names), H_same_lines=core(h_on_zl, names),
                                       agreement=agreement(zl_on_h, h_on_zl))
        zown = stratum_paras(D, D.ZL['primary'], zl_paragraphs, L, lambda r: opening(r['segs']))
        znames = names_of(zown)
        alt_open = lambda r: opening(zalt[r['page'], r['line']]['segs'])
        zown_alt = stratum_paras(D, D.ZL['primary'], zl_paragraphs, L, alt_open)
        doubtful = 0
        for (_, _, v, _), (_, _, va, _) in zip(zown, zown_alt):
            if sum(x is not None for x in v) >= 3:
                doubtful += sum(1 for i in range(len(v) - 1) if v[i] is not None and v[i + 1] is not None
                                and (v[i] != va[i] or v[i + 1] != va[i + 1]))
        S['ZL_own_paragraphs'] = dict(layer=core(zown, znames, 'ZL/' + L),
                                      lag1_pairs_with_a_doubtful_opening=doubtful,
                                      alternative_version=core(zown_alt, znames))
        for code in 'FC':
            lay_ = D.layers[code]
            lv = stratum_paras(D, D.H, h_paragraphs, L, lambda r: both(
                r, opening(lay_[r['page'], r['line'], r['kind']]) if (r['page'], r['line'], r['kind']) in lay_ else None))
            hv = [(g, f, [a if b is not None else None for a, b in zip(v, vl)], p)
                  for (g, f, v, p), (_, _, vl, _) in zip(H, lv)]
            S[code + '_layer'] = dict(layer=core(lv, names), H_same_lines=core(hv, names), agreement=agreement(lv, hv))

        # ---- descriptive structure
        sizes = C.Counter(min(sum(x is not None for x in v), 15) for _, v in pv)
        S['paragraph_sizes_n_capped_15'] = {str(k): sizes[k] for k in sorted(sizes)}
        S['lag_profile'] = lag_profile(pv, names, L)
        S['slot_profile'] = {}
        for what in SLOTS:
            sp = stratum_paras(D, D.H, h_paragraphs, L, lambda r, what=what: slot_value(r['segs'], what))
            S['slot_profile'][what] = ratio([(g, v) for g, _, v, _ in sp], names)
        S['transition_table'] = transition_table(pv)
        S['strata'] = {}
        for label, key in (('hand', 'hand_strict'), ('illustration', 'illustration'), ('quire', 'quire_strict')):
            cells = C.defaultdict(list)
            for item in H:
                cells[D.faces[item[3][0]['page']][key]].append(item)
            for cell, items in sorted(cells.items()):
                nm = names_of(items)
                r1 = ratio([(g, v) for g, _, v, _ in items], nm)
                if r1['pairs'] >= 150 and len(nm) >= 5:
                    S['strata'][f'{label}={cell}'] = core(items, nm)
        other = []
        for kind in ('P1', 'Pb'):
            other += stratum_paras(D, D.H, h_paragraphs, L, lambda r: opening(r['segs']), kind)
        r1 = ratio([(g, v) for g, _, v, _ in other], names_of(other)) if other else None
        S['other_prose_kinds_P1_Pb'] = None if not r1 else dict(pairs=r1['pairs'], observed=r1['observed'], expected=r1['expected'])

        # ---- structure beyond avoidance
        lines = [(g, f, v) for g, f, v, _ in H]
        S['held_out_models'] = held_out(lines, names)
        S['held_out_power'] = power_check(lines, names, L)

        # ---- 2. plain-text layouts on the unsealed P0 lines
        skeleton = [[r['segs'] for r in p] for _, _, _, p in H]
        S['layout'] = dict(lines=sum(map(len, skeleton)),
                           certain_slots=sum(t is not None for p in skeleton for s in p for t in flat(s)))
        bound = S['primary_H']['lag1']['ci95'][1]
        S['plain_text'] = {}
        for name in CORPORA:
            for layout in ('W', 'E', 'WA'):
                rs, slots = [], C.defaultdict(list)
                for rep in range(20):
                    laid = lay(layout, skeleton, word_stream(works[name], f'{name}/{layout}/{L}/{rep}'))
                    lp = [(g, [row['open'] for row in rows[1:]]) for (g, *_), rows in zip(H, laid)]
                    rs.append(ratio_plain(lp))
                    if layout == 'W':
                        for what in SLOTS:
                            vals = [(g, [slot_value([row['toks']], what) for row in rows[1:]]) for (g, *_), rows in zip(H, laid)]
                            slots[what].append(ratio_plain(vals))
                med = float(np.median(rs))
                reading = ('reproduces' if med <= bound else
                           'does not reproduce' if min(rs) > bound and med >= 0.9 else 'partial')
                entry = dict(R_per_replicate=rs, median=med, min=min(rs), max=max(rs), reading=reading)
                if layout == 'W':
                    entry['slot_profile_median'] = {k: float(np.median(v)) for k, v in slots.items()}
                S['plain_text'][f'{name}/{layout}'] = entry
        # positive control: W, French, replicate 0
        stream = word_stream(works['French'], f'French/W/{L}/0')
        laid = lay('W', skeleton, stream)
        as_paras = lambda: [(g, [row['open'] for row in rows[1:]]) for (g, *_), rows in zip(H, laid)]
        before = ratio(as_paras(), names)
        replaced = plant(laid, stream, L)
        after = ratio(as_paras(), names)
        S['positive_control'] = dict(replacements=replaced, before=before, after=after,
                                     passed=bool(after['ci95'][1] < 1 and before['ci95'][0] <= 1 <= before['ci95'][1]))

        # ---- 3. addition, replacement or neither
        S['section3'] = section3(D, L, H, names)

        # ---- 4. openings after a drawing interruption
        seg2 = stratum_paras(D, D.H, h_paragraphs, L, lambda r: opening(r['segs'], 'eva', 1))
        nseg = [[len(r['segs']) for r in p[1:]] for _, _, _, p in seg2]
        same = lambda k, i, j: nseg[k][i] == nseg[k][j]
        sv = [(g, v) for g, _, v, _ in seg2]
        S['section4'] = dict(lag1=ratio(sv, names, pair_ok=same), alpha=alpha(lag1_pairs(sv, same), names))
    return res


def interior_tokens(segs):
    """Certain tokens not in the first two slots or the last slot of the line, and not first or last
    in their segment."""
    out, pos, total = [], 0, sum(map(len, segs))
    for s in segs:
        for i, t in enumerate(s):
            if t is not None and pos >= 2 and pos != total - 1 and 0 < i < len(s) - 1:
                out.append(t)
            pos += 1
    return out


def section3(D, L, H, names):
    ncomp = lambda t: len(B.components(t, 'coalesced'))
    cell = lambda t: (B.components(t, 'coalesced')[0], min(ncomp(t), 8))
    prose = [r for r in D.H if r['kind'][0] == 'P' and r['segs'] and D.open_page(r['page']) and D.lang(r['page']) == L]
    scored = {'line_initial': [], 'second_slot': []}
    interior = []
    for f in sorted({ff for _, ff, _, _ in H}):
        vocab = C.Counter(t for r in prose if D.fold(r['page']) != f for t in interior_tokens(r['segs']))
        known = lambda s: vocab[s] >= 2
        for g, ff, _, p in H:
            if ff != f:
                continue
            for r in p[1:]:
                fl = flat(r['segs'])
                for name, k in (('line_initial', 0), ('second_slot', 1)):
                    if len(fl) > k and fl[k] is not None and ncomp(fl[k]) >= 3:
                        scored[name].append((g, cell(fl[k]), deletion_measures(fl[k], known)))
                for t in interior_tokens(r['segs']):
                    if ncomp(t) >= 3:
                        interior.append((g, cell(t), deletion_measures(t, known)))
    out = {}
    for name, sc in scored.items():
        c = matched_contrasts(sc, interior, names)
        out[name] = dict(contrasts=c, **section3_reading(c))
    # per-glyph table for line-initial tokens, matched on length within the first component
    table = {}
    by = C.defaultdict(list)
    for g, c, m in scored['line_initial']:
        by[c[0]].append((g, c, m))
    for comp, sc in sorted(by.items()):
        if len(sc) >= 30:
            c = matched_contrasts(sc, [x for x in interior if x[1][0] == comp], names)
            table[comp] = dict(line_initial_tokens=len(sc), **{k: {kk: c[k][kk] for kk in ('scored_mean', 'matched_interior_mean', 'contrast')}
                                                               for k in ('K_whole', 'K_del1', 'D1', 'D2')})
    out['per_first_component'] = table
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw-dir', type=Path, required=True, help='directory holding ZL3b-n.txt, outside the repository')
    ap.add_argument('output', type=Path, help='new JSON output path')
    a = ap.parse_args()
    result = study(a.raw_dir)
    with a.output.open('x') as out:
        json.dump(result, out, indent=1, sort_keys=True, allow_nan=False)
        out.write('\n')


if __name__ == '__main__':
    main()
