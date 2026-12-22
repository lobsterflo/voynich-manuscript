"""Solver ladder, development prototype (not frozen). Flo's Lobster.

Synthetic ciphers only: no manuscript text, no sealed or V2 material.
Rung 1 monoalphabetic, rung 2 homophonic (word spaces kept), rung 3 verbose
homophonic (one token per 1- or 2-letter unit, plaintext word boundaries hidden).
Solver: simulated annealing over cipher-type -> plaintext-unit keys, scored by
an interpolated order-5 character language model trained on disjoint texts.
Accuracy: token-aligned character accuracy against the generating plaintext.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import time
from collections import Counter
from pathlib import Path
from random import Random

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
FRENCH = ROOT / 'research/old_french/analysis'
LETTERS = 'abcdefghijklmnopqrstuvwxyz'
L2I = {c: i for i, c in enumerate(LETTERS)}
SPACE = (-1,)  # word-space token for rungs 1-2


# ---------------------------------------------------------------- texts

def french_texts():
    """BFM texts of the 14th and 15th centuries in prose, as lists of a-z words."""
    audit = json.loads((FRENCH / 'corpus_audit.json').read_text())
    words = json.loads(gzip.decompress((FRENCH / 'corpus_words.json.gz').read_bytes()))
    out = {}
    for f in audit['files']:
        m = f['metadata']
        if f.get('excluded_unsupported_words') or m.get('siècle') not in ('14', '15') or m.get('forme') != 'prose':
            continue
        ws = [''.join(c for c in w if c in L2I) for w in words[f['id']]]
        out[f['id']] = [w for w in ws if w]
    return out


def split_texts(ids, salt):
    """Deterministic three-way split by hash: language-model training, development, evaluation."""
    def h(i):
        return int(hashlib.sha256(f'{salt}:{i}'.encode()).hexdigest(), 16) % 10
    return ([i for i in ids if h(i) < 6], [i for i in ids if h(i) in (6, 7)], [i for i in ids if h(i) >= 8])


# ---------------------------------------------------------------- language model

class CharLM:
    """Interpolated absolute discounting (D=0.75), orders 1..5, dense log2 table over V symbols."""

    def __init__(self, seqs, V, order=5, D=0.75):
        self.V, self.order = V, order
        s = np.concatenate(seqs).astype(np.int64)
        prev = None
        for k in range(1, order + 1):
            n = len(s) - k + 1
            idx = np.zeros(n, dtype=np.int64)
            for j in range(k):
                idx = idx * V + s[j:j + n]
            counts = np.bincount(idx, minlength=V ** k).astype(np.float64).reshape(V ** (k - 1), V)
            if k == 1:
                p = (counts + 1.0) / (counts.sum() + V)
            else:
                ctx = counts.sum(1, keepdims=True)
                nplus = (counts > 0).sum(1, keepdims=True)
                lower = prev[np.arange(V ** (k - 1)) % (V ** (k - 2))] if k > 2 else np.broadcast_to(prev, counts.shape)
                with np.errstate(invalid='ignore', divide='ignore'):
                    p = np.where(ctx > 0, (np.maximum(counts - D, 0) + D * nplus * lower) / np.where(ctx > 0, ctx, 1), lower)
            prev = p
        self.table = np.log2(prev.reshape(-1)).astype(np.float32)
        self.pow = (V ** np.arange(order - 1, -1, -1)).astype(np.int64)

    def score(self, s):
        n = len(s) - self.order + 1
        if n <= 0:
            return 0.0
        idx = np.zeros(n, dtype=np.int64)
        for j in range(self.order):
            idx = idx * self.V + s[j:j + n]
        return float(self.table[idx].sum())


# ---------------------------------------------------------------- ciphers

def glyph_codewords(n, rng, alphabet=20):
    """n distinct synthetic glyph strings of length 3-6 from a slot grammar (prefix, core, suffix)."""
    pre = [(a,) for a in range(0, 5)] + [()]
    core = [(a, b) for a in range(5, 14) for b in range(5, 14)]
    suf = [(a,) for a in range(14, alphabet)] + [(a, b) for a in range(14, alphabet) for b in range(14, 17)]
    seen = set()
    while len(seen) < n:
        seen.add(rng.choice(pre) + rng.choice(core) + rng.choice(suf))
    out = sorted(seen)
    rng.shuffle(out)
    return out


def bigram_units(train_words, k=30):
    c = Counter(w[i:i + 2] for w in train_words for i in range(len(w) - 1))
    return [b for b, _ in c.most_common(k)]


def make_cipher(rung, words, seed, units=None, h=6, p=0.3, eps=0.0, symbols=60):
    """Return (tokens, truth): tokens is a list of cipher tokens (tuples), with SPACE as a word space
    for rungs 1-2; truth[i] is the plaintext string token i encodes ('' for spaces)."""
    rng = Random(seed)
    toks, truth = [], []
    if rung in (1, 2):
        freq = Counter(c for w in words for c in w)
        if rung == 1:
            perm = list(range(26)); rng.shuffle(perm)
            homo = {c: [(perm[i],)] for i, c in enumerate(LETTERS)}
        else:
            # homophones proportional to frequency, at least one per letter, `symbols` in total
            total = sum(freq.values())
            alloc = {c: max(1, round(symbols * freq[c] / total)) for c in LETTERS}
            ids = list(range(sum(alloc.values()))); rng.shuffle(ids)
            homo, k = {}, 0
            for c in LETTERS:
                homo[c] = [(ids[k + j],) for j in range(alloc[c])]; k += alloc[c]
        for wi, w in enumerate(words):
            if wi:
                toks.append(SPACE); truth.append('')
            for c in w:
                toks.append(rng.choice(homo[c])); truth.append(c)
        n_sym = 26 if rung == 1 else sum(len(v) for v in homo.values())
        if eps:
            for i, t in enumerate(toks):
                if t != SPACE and rng.random() < eps:
                    toks[i] = (rng.randrange(n_sym),)
        return toks, truth
    # rung 3: verbose homophonic, units are letters plus bigram units, h codewords per unit
    allunits = list(LETTERS) + list(units)
    code = glyph_codewords(len(allunits) * h, rng)
    homo = {u: code[i * h:(i + 1) * h] for i, u in enumerate(allunits)}
    bset = set(units)
    for w in words:
        i = 0
        while i < len(w):
            if i + 1 < len(w) and w[i:i + 2] in bset and rng.random() < p:
                u = w[i:i + 2]; i += 2
            else:
                u = w[i]; i += 1
            toks.append(rng.choice(homo[u])); truth.append(u)
    if eps:  # glyph substitutions within tokens, then space errors (merge or split)
        noisy, nt = [], []
        for t, u in zip(toks, truth):
            t = tuple(g if rng.random() >= eps else rng.randrange(20) for g in t)
            noisy.append(t); nt.append(u)
        toks, truth = [], []
        i = 0
        while i < len(noisy):
            r = rng.random()
            if r < eps / 2 and i + 1 < len(noisy):
                toks.append(noisy[i] + noisy[i + 1]); truth.append(nt[i] + nt[i + 1]); i += 2
            elif r < eps and len(noisy[i]) > 1:
                cut = rng.randrange(1, len(noisy[i]))
                toks += [noisy[i][:cut], noisy[i][cut:]]; truth += [nt[i], '']; i += 1
            else:
                toks.append(noisy[i]); truth.append(nt[i]); i += 1
    return toks, truth


# ---------------------------------------------------------------- solver

class Emission:
    """log2 P(cipher types | decoded symbols) with maximum-likelihood emission probabilities:
    sum over symbols x of [sum_{t->x} n_t log n_t - n_x log n_x]. Penalises keys that send many
    distinct cipher types to one symbol."""

    def __init__(self, key, counts, V, types):
        self.n = np.asarray(counts, dtype=np.float64)
        self.nlogn = np.where(self.n > 0, self.n * np.log2(np.maximum(self.n, 1)), 0.0)
        self.nx = np.zeros(V); self.sx = np.zeros(V)
        for t in types:
            self.nx[key[t]] += self.n[t]; self.sx[key[t]] += self.nlogn[t]

    @staticmethod
    def _term(s, n):
        return s - (n * np.log2(n) if n > 0 else 0.0)

    def total(self):
        return float(sum(self._term(s, n) for s, n in zip(self.sx, self.nx)))

    def delta(self, t, old, new):
        c, cl = self.n[t], self.nlogn[t]
        before = self._term(self.sx[old], self.nx[old]) + self._term(self.sx[new], self.nx[new])
        after = self._term(self.sx[old] - cl, self.nx[old] - c) + self._term(self.sx[new] + cl, self.nx[new] + c)
        return after - before

    def move(self, t, old, new):
        c, cl = self.n[t], self.nlogn[t]
        self.nx[old] -= c; self.sx[old] -= cl; self.nx[new] += c; self.sx[new] += cl


class FastSolver:
    """Annealing with exact incremental scoring. Every cipher token decodes to exactly one symbol of
    the language model's alphabet (letters plus space for rungs 1-2; letter or bigram units for
    rung 3), so changing one type's symbol only changes the windows that contain its occurrences."""

    def __init__(self, lm, tokens, n_symbols, prior, fixed=None):
        self.lm, self.order, self.V = lm, lm.order, lm.V
        self.types = sorted(set(tokens))
        tix = {t: i for i, t in enumerate(self.types)}
        self.c = np.array([tix[t] for t in tokens], dtype=np.int64)
        self.n_symbols = n_symbols
        self.fixed = {tix[t]: s for t, s in (fixed or {}).items() if t in tix}
        self.prior = np.asarray(prior, dtype=np.float64) / np.sum(prior)
        self.counts = np.bincount(self.c, minlength=len(self.types))
        n, k = len(self.c), self.order
        offs = np.arange(k)
        self.windows = []
        for ty in range(len(self.types)):
            pos = np.nonzero(self.c == ty)[0]
            starts = np.unique((pos[:, None] - offs).ravel())
            starts = starts[(starts >= 0) & (starts <= n - k)]
            self.windows.append(starts[:, None] + offs)
        self.pow = lm.pow

    def initial(self):
        order_t = np.argsort(-self.counts, kind='stable')
        order_u = np.argsort(-self.prior, kind='stable')
        key = np.zeros(len(self.types), dtype=np.int64)
        cum = np.cumsum(self.prior[order_u]) * self.counts.sum()
        acc = 0
        for t in order_t:
            j = int(np.searchsorted(cum, acc + self.counts[t] / 2))
            key[t] = order_u[min(j, len(order_u) - 1)]
            acc += self.counts[t]
        for t, s in self.fixed.items():
            key[t] = s
        return key

    def anneal(self, rng, iters, start=None, t_ratio=1e-3, t_scale=0.5, emission=True):
        key = self.initial() if start is None else start.copy()
        d = key[self.c]
        cur = self.lm.score(d)
        table, pw = self.lm.table, self.pow
        movable = np.array([t for t in range(len(self.types)) if t not in self.fixed and len(self.windows[t])])
        cdf = np.cumsum(self.prior)
        em = Emission(key, self.counts, self.V, [t for t in range(len(self.types)) if t not in self.fixed]) if emission else None
        # temperature from the median size of random moves, on the same joint objective the search uses
        probe = []
        for _ in range(200):
            t = int(movable[rng.randrange(len(movable))]); W = self.windows[t]
            new = int(np.searchsorted(cdf, rng.random()))
            old_s = table[d[W] @ pw].sum(); pos = self.c == t
            d[pos] = new; new_s = table[d[W] @ pw].sum(); d[pos] = key[t]
            dj = float(new_s - old_s) + (em.delta(t, int(key[t]), new) if em else 0.0)
            probe.append(abs(dj))
        t0 = max(1e-6, t_scale * float(np.median(probe)))
        self.t0 = t0
        occ = [np.nonzero(self.c == t)[0] for t in range(len(self.types))]
        if em:
            cur += em.total()
        best, best_key = cur, key.copy()
        for it in range(iters):
            T = t0 * t_ratio ** (it / max(1, iters - 1))
            t = int(movable[rng.randrange(len(movable))])
            new = int(np.searchsorted(cdf, rng.random()))
            old = int(key[t])
            if new == old:
                continue
            W = self.windows[t]; o = occ[t]
            before = table[d[W] @ pw].sum()
            d[o] = new
            delta = float(table[d[W] @ pw].sum() - before)
            if em:
                delta += em.delta(t, old, new)
            if delta >= 0 or rng.random() < np.exp(delta / T):
                key[t] = new; cur += delta
                if em:
                    em.move(t, old, new)
                if cur > best:
                    best, best_key = cur, key.copy()
            else:
                d[o] = old
        return best_key, best


class VerboseSolver:
    """Rung 3: each token decodes to a unit of one or two letters; text has no word spaces.
    Objective = character language-model log-probability of the decoded letters + the log-probability
    of the segmentation under the family's rule (a listed bigram is one unit with probability p).
    Exact incremental scoring: changing one type only changes the terms of tokens j-1..j+4 around
    each of its occurrences j. Four fixed padding tokens precede the text and one follows it."""

    def __init__(self, lm, tokens, units, bset, p, prior, pad_unit='e'):
        assert lm.order == 5
        self.lm, self.units = lm, units
        self.types = sorted(set(tokens))
        tix = {t: i for i, t in enumerate(self.types)}
        self.T = len(self.types)
        pad = self.T  # padding type, fixed
        self.c = np.array([pad] * 4 + [tix[t] for t in tokens] + [pad], dtype=np.int64)
        self.N = len(tokens)
        U = len(units)
        self.uc = np.full((U, 2), -1, dtype=np.int64)
        for i, u in enumerate(units):
            for j, ch in enumerate(u):
                self.uc[i, j] = L2I[ch]
        self.ulen = (self.uc >= 0).sum(1)
        self.seg1 = np.zeros((26, 27))  # [first letter of single unit, first letter of next unit (26 = none)]
        for b in bset:
            self.seg1[L2I[b[0]], L2I[b[1]]] = np.log2(1 - p)
        self.lp_big = np.log2(p)
        self.pad_unit = units.index(pad_unit)
        self.prior = np.asarray(prior, dtype=np.float64) / np.sum(prior)
        self.counts = np.bincount(self.c[4:-1], minlength=self.T)
        self.occ, self.aff = [], []
        lo, hi = 4, 4 + self.N - 1
        for ty in range(self.T):
            o = np.nonzero(self.c == ty)[0]
            m = np.unique((o[:, None] + np.arange(-1, 5)).ravel())
            self.occ.append(o)
            self.aff.append(m[(m >= lo) & (m <= hi)])
        self.pw = lm.pow

    def f(self, uu, m):
        """Score terms of tokens m (padded indices) given the current unit array uu."""
        ch = self.uc[uu[m[:, None] + np.arange(-4, 1)]].reshape(len(m), 10)
        valid = ch >= 0
        order = np.argsort(~valid, axis=1, kind='stable')
        comp = np.take_along_axis(ch, order, axis=1)
        L = valid.sum(1)
        tab = self.lm.table
        last = np.take_along_axis(comp, (L[:, None] - 5 + np.arange(5)), axis=1) @ self.pw
        lp = tab[last].astype(np.float64)
        two = self.ulen[uu[m]] == 2
        if two.any():
            prev = np.take_along_axis(comp[two], (L[two][:, None] - 6 + np.arange(5)), axis=1) @ self.pw
            lp[two] += tab[prev]
        nxt = self.uc[uu[m + 1], 0]
        first = self.uc[uu[m], 0]
        seg = np.where(two, self.lp_big, self.seg1[first, np.where(nxt >= 0, nxt, 26)])
        return lp + seg

    def total(self, key):
        uu = self.unit_array(key)
        return float(self.f(uu, np.arange(4, 4 + self.N)).sum())

    def unit_array(self, key):
        k = np.append(key, self.pad_unit)
        return k[self.c]

    def initial(self):
        order_t = np.argsort(-self.counts, kind='stable')
        order_u = np.argsort(-self.prior, kind='stable')
        key = np.zeros(self.T, dtype=np.int64)
        cum = np.cumsum(self.prior[order_u]) * self.counts.sum()
        acc = 0
        for t in order_t:
            j = int(np.searchsorted(cum, acc + self.counts[t] / 2))
            key[t] = order_u[min(j, len(order_u) - 1)]
            acc += self.counts[t]
        return key

    def anneal(self, rng, iters, start=None, t_scale=0.5, t_ratio=1e-3, emission=True):
        key = self.initial() if start is None else start.copy()
        uu = self.unit_array(key)
        cur = float(self.f(uu, np.arange(4, 4 + self.N)).sum())
        cdf = np.cumsum(self.prior)
        movable = [t for t in range(self.T) if len(self.aff[t])]
        em = Emission(key, self.counts, len(self.units), range(self.T)) if emission else None
        probe = []  # on the same joint objective the search uses
        for _ in range(200):
            t = movable[rng.randrange(len(movable))]; m = self.aff[t]; o = self.occ[t]
            new = int(np.searchsorted(cdf, rng.random()))
            b = self.f(uu, m).sum(); uu[o] = new; a = self.f(uu, m).sum(); uu[o] = key[t]
            probe.append(abs(float(a - b) + (em.delta(t, int(key[t]), new) if em else 0.0)))
        t0 = max(1e-6, t_scale * float(np.median(probe)))
        self.t0 = t0
        if em:
            cur += em.total()
        best, best_key = cur, key.copy()
        for it in range(iters):
            T = t0 * t_ratio ** (it / max(1, iters - 1))
            t = movable[rng.randrange(len(movable))]
            new = int(np.searchsorted(cdf, rng.random()))
            old = int(key[t])
            if new == old:
                continue
            m = self.aff[t]; o = self.occ[t]
            b = self.f(uu, m).sum()
            uu[o] = new
            delta = float(self.f(uu, m).sum() - b)
            if em:
                delta += em.delta(t, old, new)
            if delta >= 0 or rng.random() < np.exp(delta / T):
                key[t] = new; cur += delta
                if em:
                    em.move(t, old, new)
                if cur > best:
                    best, best_key = cur, key.copy()
            else:
                uu[o] = old
        return best_key, best


def stream_accuracy(decoded, truth, band=200):
    """1 - edit distance between the concatenated decoded and true letter streams / true length.
    Banded dynamic programme (|i - j| <= band + length difference); exact when the optimal
    alignment stays inside the band, which holds for near-aligned streams."""
    a, b = ''.join(decoded), ''.join(truth)
    n, m = len(a), len(b)
    if m == 0:
        return 1.0
    w = band + abs(n - m)
    INF = n + m + 1
    prev = {j: j for j in range(0, min(m, w) + 1)}
    for i in range(1, n + 1):
        cur = {}
        for j in range(max(0, i - w), min(m, i + w) + 1):
            best = prev.get(j, INF) + 1
            if j > 0:
                best = min(best, cur.get(j - 1, INF) + 1, prev.get(j - 1, INF) + (a[i - 1] != b[j - 1]))
            cur[j] = best
        prev = cur
    return 1 - prev.get(m, INF) / m


def lev(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


# ---------------------------------------------------------------- development run

def merge_rare(tokens, rare_max=2, common_min=5):
    """Noise handling, applied identically to every challenge and decoy: relabel each type seen at
    most rare_max times as the most frequent type seen at least common_min times that is one glyph
    edit away, if any. Returns (tokens, number of relabelled types, number of types before)."""
    cnt = Counter(tokens)
    common = sorted((t for t, c in cnt.items() if c >= common_min), key=lambda t: (-cnt[t], t))
    bylen = {}
    for t in common:
        bylen.setdefault(len(t), []).append(t)
    repl = {}
    for t, c in cnt.items():
        if c > rare_max:
            continue
        for L in (len(t) - 1, len(t), len(t) + 1):
            hit = next((u for u in bylen.get(L, []) if lev(t, u) == 1), None)
            if hit is not None:
                repl[t] = hit
                break
    return [repl.get(t, t) for t in tokens], len(repl), len(cnt)


def segment(words, bset, p, rng):
    """Cut words into units with the verbose family's rule: a listed bigram is one unit with
    probability p, otherwise single letters. Word boundaries are not marked."""
    out = []
    for w in words:
        i = 0
        while i < len(w):
            if i + 1 < len(w) and w[i:i + 2] in bset and rng.random() < p:
                out.append(w[i:i + 2]); i += 2
            else:
                out.append(w[i]); i += 1
    return out


def dev2(rung, n_words, seed, iters, eps=0.0, restarts=3, salt='ladder-dev-v0', t_scale=0.5, t_ratio=1e-3):
    texts = french_texts()
    train_ids, dev_ids, _ = split_texts(sorted(texts), salt)
    train_words = [w for i in train_ids for w in texts[i]]
    rng = Random(seed)
    pool = [w for i in dev_ids for w in texts[i]]
    start_w = rng.randrange(len(pool) - n_words)
    words = pool[start_w:start_w + n_words]
    if rung in (1, 2):
        symbols = list(LETTERS) + [' ']
        seqs = []
        for i in train_ids:
            out = []
            for w in texts[i]:
                out.extend(L2I[c] for c in w); out.append(26)
            seqs.append(np.array(out, dtype=np.int64))
        lm = CharLM(seqs, 27, order=5)
        toks, truth = make_cipher(rung, words, seed, eps=eps)
        freq = Counter(c for w in train_words for c in w)
        prior = [freq[c] + 1 for c in LETTERS] + [0]
        fixed = {SPACE: 26}
    else:
        bunits = bigram_units(train_words)
        symbols = list(LETTERS) + bunits
        six = {u: i for i, u in enumerate(symbols)}
        seg = segment(train_words, set(bunits), 0.3, Random(7))
        lm = CharLM([np.array([six[u] for u in seg], dtype=np.int64)], len(symbols), order=4)
        toks, truth = make_cipher(3, words, seed, units=bunits, eps=eps)
        freq = Counter(seg)
        prior = [freq[u] + 1 for u in symbols]
        fixed = None
    fs = FastSolver(lm, toks, len(symbols), prior, fixed=fixed)
    t0 = time.time()
    best = None
    for r in range(restarts):
        key, sc = fs.anneal(Random(seed * 100 + r), iters, t_scale=t_scale, t_ratio=t_ratio)
        if best is None or sc > best[1]:
            best = (key, sc)
    secs = time.time() - t0
    dec = [symbols[k].strip() for k in best[0][fs.c]]
    err = sum(lev(a, b) for a, b in zip(dec, truth))
    acc = 1 - err / sum(len(x) for x in truth)
    # diagnostic: the true key's score
    true_key = fs.initial()
    sym_ix = {s: i for i, s in enumerate(symbols)}
    tix = {ty: i for i, ty in enumerate(fs.types)}
    for tok, u in zip(toks, truth):
        if u in sym_ix:
            true_key[tix[tok]] = sym_ix[u]
    n = len(fs.c)
    return dict(t0=round(fs.t0, 2), t_scale=t_scale, t_ratio=t_ratio, rung=rung, words=n_words, tokens=len(toks), types=len(fs.types), eps=eps, iters=iters,
                restarts=restarts, seconds=round(secs, 1), accuracy=round(acc, 4),
                lm_bits_per_token=round(-lm.score(best[0][fs.c]) / n, 4), true_lm_bits_per_token=round(-lm.score(true_key[fs.c]) / n, 4))


if __name__ == '__main__':
    import sys
    rung, n_words, seed, iters = (int(x) for x in sys.argv[1:5])
    eps = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
    ts = float(sys.argv[6]) if len(sys.argv) > 6 else 0.5
    tr = float(sys.argv[7]) if len(sys.argv) > 7 else 1e-3
    print(json.dumps(dev2(rung, n_words, seed, iters, eps, t_scale=ts, t_ratio=tr)))
