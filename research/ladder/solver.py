"""Solver ladder, evaluation version: the development prototype generalised to any alphabet.
Flo's Lobster. See DESIGN.md (development) and PROTOCOL.md (evaluation).

Changes from prototype.py, which stays as the record of the development runs:
- every function takes the language's alphabet instead of a-z;
- rung 2 can drop word spaces;
- the verbose solver's padding unit is the language's most frequent letter, not 'e';
- solve() bundles the pipelines used in development (rung 3: merge_rare, letters-only annealing,
  then the verbose solver; rungs 1-2: annealing with the space symbol fixed);
- merge_rare prefers same-length candidates, as documented (the prototype tried shorter types first;
  22 December review of #44).
The objective and search are otherwise unchanged.
"""
from collections import Counter
from random import Random

import numpy as np

SPACE = (-1,)


class CharLM:
    """Interpolated absolute discounting (D=0.75), orders 1..order, dense log2 table over V symbols.

    Built in place to bound memory (about V**order * 8 bytes at peak, 0.6 GB for V = 37): counts come
    from a weighted bincount (float64 directly), the lower-order distribution is broadcast instead of
    copied, and rows are rescaled in place. The values are identical to the development prototype's,
    which computed the same expression with full-size temporaries."""

    def __init__(self, seqs, V, order=5, D=0.75):
        self.V, self.order = V, order
        s = np.concatenate(seqs).astype(np.int64)
        prev = None
        for k in range(1, order + 1):
            n = len(s) - k + 1
            idx = np.zeros(n, dtype=np.int64)
            for j in range(k):
                idx = idx * V + s[j:j + n]
            counts = np.bincount(idx, weights=np.ones(n), minlength=V ** k).reshape(V ** (k - 1), V)
            del idx
            if k == 1:
                p = (counts + 1.0) / (counts.sum() + V)
            else:
                ctx = counts.sum(1, keepdims=True)
                nplus = (counts > 0).sum(1, keepdims=True)
                np.subtract(counts, D, out=counts)
                np.maximum(counts, 0, out=counts)
                R = V ** (k - 2)                  # lower[i] = prev[i % R]: broadcast over the first symbol
                c3 = counts.reshape(V, R, V)
                n3 = nplus.reshape(V, R, 1)
                for a in range(V):
                    c3[a] += D * n3[a] * prev
                np.divide(counts, np.where(ctx > 0, ctx, 1), out=counts)
                empty = np.nonzero(ctx[:, 0] == 0)[0]
                counts[empty] = prev[empty % R]
                p = counts
            prev = p
        np.log2(prev, out=prev)
        self.table = prev.reshape(-1).astype(np.float32)
        del prev
        self.pow = (V ** np.arange(order - 1, -1, -1)).astype(np.int64)

    def score(self, s):
        n = len(s) - self.order + 1
        if n <= 0:
            return 0.0
        idx = np.zeros(n, dtype=np.int64)
        for j in range(self.order):
            idx = idx * self.V + s[j:j + n]
        return float(self.table[idx].sum())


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


def bigram_units(words, k=30):
    c = Counter(w[i:i + 2] for w in words for i in range(len(w) - 1))
    return [b for b, _ in sorted(c.items(), key=lambda x: (-x[1], x[0]))[:k]]


def segment(words, bset, p, rng):
    out = []
    for w in words:
        i = 0
        while i < len(w):
            if i + 1 < len(w) and w[i:i + 2] in bset and rng.random() < p:
                out.append(w[i:i + 2]); i += 2
            else:
                out.append(w[i]); i += 1
    return out


def make_cipher(rung, words, seed, alphabet, freq=None, units=None, h=6, p=0.3, eps=0.0, symbols=60, spaces=True):
    """Return (tokens, truth). Rungs 1-2: one token per letter, SPACE between words if spaces.
    Rung 3: verbose homophonic over alphabet + units, h codewords per unit, no word spaces.
    eps: rungs 1-2 replace a symbol with a random one and drop or insert spaces; rung 3 substitutes
    glyphs inside tokens, then merges or splits tokens."""
    rng = Random(seed)
    toks, truth = [], []
    A = list(alphabet)
    if rung in (1, 2):
        if rung == 1:
            perm = list(range(len(A))); rng.shuffle(perm)
            homo = {c: [(perm[i],)] for i, c in enumerate(A)}
        else:
            total = sum(freq[c] for c in A)
            alloc = {c: max(1, round(symbols * freq[c] / total)) for c in A}
            ids = list(range(sum(alloc.values()))); rng.shuffle(ids)
            homo, k = {}, 0
            for c in A:
                homo[c] = [(ids[k + j],) for j in range(alloc[c])]; k += alloc[c]
        n_sym = sum(len(v) for v in homo.values())
        for wi, w in enumerate(words):
            if wi and spaces:
                toks.append(SPACE); truth.append('')
            for c in w:
                toks.append(rng.choice(homo[c])); truth.append(c)
        if eps:
            out_t, out_u = [], []
            for t, u in zip(toks, truth):
                if t == SPACE:
                    if rng.random() < eps:        # space lost
                        continue
                    out_t.append(t); out_u.append(u)
                    continue
                if rng.random() < eps:
                    t = (rng.randrange(n_sym),)
                out_t.append(t); out_u.append(u)
                if spaces and rng.random() < eps / 5:  # spurious space
                    out_t.append(SPACE); out_u.append('')
            toks, truth = out_t, out_u
        return toks, truth
    allunits = A + list(units)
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
    if eps:
        noisy, nt = [], []
        for t, u in zip(toks, truth):
            noisy.append(tuple(g if rng.random() >= eps else rng.randrange(20) for g in t)); nt.append(u)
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


class Emission:
    """log2 P(cipher types | decoded symbols), maximum-likelihood emissions (see prototype.py)."""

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
    """Annealing with exact incremental scoring; one symbol per cipher token (prototype.py)."""

    def __init__(self, lm, tokens, prior, fixed=None):
        self.lm, self.order, self.V = lm, lm.order, lm.V
        self.types = sorted(set(tokens))
        tix = {t: i for i, t in enumerate(self.types)}
        self.c = np.array([tix[t] for t in tokens], dtype=np.int64)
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
        probe = []
        for _ in range(200):
            t = int(movable[rng.randrange(len(movable))]); W = self.windows[t]
            new = min(int(np.searchsorted(cdf, rng.random())), self.V - 1)
            old_s = table[d[W] @ pw].sum(); pos = self.c == t
            d[pos] = new; new_s = table[d[W] @ pw].sum(); d[pos] = key[t]
            dj = float(new_s - old_s) + (em.delta(t, int(key[t]), new) if em else 0.0)
            probe.append(abs(dj))
        t0 = max(1e-6, t_scale * float(np.median(probe)))
        occ = [np.nonzero(self.c == t)[0] for t in range(len(self.types))]
        if em:
            cur += em.total()
        best, best_key = cur, key.copy()
        for it in range(iters):
            T = t0 * t_ratio ** (it / max(1, iters - 1))
            t = int(movable[rng.randrange(len(movable))])
            new = min(int(np.searchsorted(cdf, rng.random())), self.V - 1)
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
    """Rung 3 (prototype.py), generalised: units are the alphabet's letters then letter pairs."""

    def __init__(self, lm, tokens, units, alphabet, bset, p, prior, pad_unit):
        assert lm.order == 5
        a2i = {c: i for i, c in enumerate(alphabet)}
        A = len(alphabet)
        self.lm, self.units = lm, units
        self.types = sorted(set(tokens))
        tix = {t: i for i, t in enumerate(self.types)}
        self.T = len(self.types)
        pad = self.T
        self.c = np.array([pad] * 4 + [tix[t] for t in tokens] + [pad], dtype=np.int64)
        self.N = len(tokens)
        U = len(units)
        self.uc = np.full((U, 2), -1, dtype=np.int64)
        for i, u in enumerate(units):
            for j, ch in enumerate(u):
                self.uc[i, j] = a2i[ch]
        self.ulen = (self.uc >= 0).sum(1)
        self.seg1 = np.zeros((A, A + 1))
        for b in bset:
            self.seg1[a2i[b[0]], a2i[b[1]]] = np.log2(1 - p)
        self.A = A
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
        seg = np.where(two, self.lp_big, self.seg1[first, np.where(nxt >= 0, nxt, self.A)])
        return lp + seg

    def unit_array(self, key):
        k = np.append(key, self.pad_unit)
        return k[self.c]

    def anneal(self, rng, iters, start, t_scale=0.05, t_ratio=1e-2, emission=True):
        key = start.copy()
        uu = self.unit_array(key)
        cur = float(self.f(uu, np.arange(4, 4 + self.N)).sum())
        cdf = np.cumsum(self.prior)
        nU = len(self.units)
        movable = [t for t in range(self.T) if len(self.aff[t])]
        em = Emission(key, self.counts, nU, range(self.T)) if emission else None
        probe = []
        for _ in range(200):
            t = movable[rng.randrange(len(movable))]; m = self.aff[t]; o = self.occ[t]
            new = min(int(np.searchsorted(cdf, rng.random())), nU - 1)
            b = self.f(uu, m).sum(); uu[o] = new; a = self.f(uu, m).sum(); uu[o] = key[t]
            probe.append(abs(float(a - b) + (em.delta(t, int(key[t]), new) if em else 0.0)))
        t0 = max(1e-6, t_scale * float(np.median(probe)))
        if em:
            cur += em.total()
        best, best_key = cur, key.copy()
        for it in range(iters):
            T = t0 * t_ratio ** (it / max(1, iters - 1))
            t = movable[rng.randrange(len(movable))]
            new = min(int(np.searchsorted(cdf, rng.random())), nU - 1)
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


def stream_accuracy(decoded, truth, band=200):
    """1 - banded edit distance between the concatenated decoded and true letter streams / true length."""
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


def merge_rare(tokens, rare_max=2, common_min=5):
    """Relabel each type seen at most rare_max times as a type seen at least common_min times that is
    one glyph edit away, if there is one. A candidate of the same length (one substituted glyph) is
    preferred, because glyph noise substitutes and keeps the length; only when there is none is a
    candidate one glyph shorter or longer used. Within the preferred candidates the most frequent wins,
    ties broken by the type itself. SPACE is never touched.
    Returns (tokens, number of relabelled types, number of types before).
    prototype.py tried shorter types first; it stays unchanged as the development record (#44 review)."""
    cnt = Counter(t for t in tokens if t != SPACE)
    common = sorted((t for t, c in cnt.items() if c >= common_min), key=lambda t: (-cnt[t], t))
    bylen = {}
    for t in common:
        bylen.setdefault(len(t), []).append(t)
    repl = {}
    for t, c in cnt.items():
        if c > rare_max:
            continue
        hit = next((u for u in bylen.get(len(t), []) if lev(t, u) == 1), None)
        if hit is None:
            near = [u for L in (len(t) - 1, len(t) + 1) for u in bylen.get(L, []) if lev(t, u) == 1]
            hit = min(near, key=lambda u: (-cnt[u], u)) if near else None
        if hit is not None:
            repl[t] = hit
    return [repl.get(t, t) for t in tokens], len(repl), len(cnt)


class Model:
    """A language's models and priors, trained on its training words only. The two language models
    are built on first use: rungs 1-2 with spaces need the spaced model, everything else the
    letters-only model."""

    def __init__(self, words, alphabet, k_units=30, p=0.3):
        self.words = words
        self.alphabet = list(alphabet)
        self.a2i = {c: i for i, c in enumerate(self.alphabet)}
        self.letter_freq = Counter(c for w in words for c in w)
        self.units = bigram_units(words, k_units)
        self.p = p
        uf = Counter(segment(words, set(self.units), p, Random(7)))
        self.unit_list = self.alphabet + self.units
        self.unit_prior = [uf[u] + 1 for u in self.unit_list]
        self.pad = max(self.alphabet, key=lambda c: (self.letter_freq[c], c))
        self._letters = self._spaced = None

    @property
    def lm_letters(self):
        if self._letters is None:
            seq = np.array([self.a2i[c] for w in self.words for c in w], dtype=np.int64)
            self._letters = CharLM([seq], len(self.alphabet), order=5)
        return self._letters

    @property
    def lm_spaced(self):
        if self._spaced is None:
            A, out = len(self.alphabet), []
            for w in self.words:
                out.extend(self.a2i[c] for c in w); out.append(A)
            self._spaced = CharLM([np.array(out, dtype=np.int64)], A + 1, order=5)
        return self._spaced


def solve(model, rung, tokens, seed, spaces=True, iters=None):
    """Run the fixed pipeline. Returns (decoded units per token, joint score in bits, prep info).
    At rung 3, merge_rare is applied first, identically for every challenge and decoy. It is not
    used at rungs 1-2: their tokens are single symbols, all one edit apart, and symbol noise there
    produces existing symbols, not new types."""
    A = len(model.alphabet)
    if rung in (1, 2):
        relabelled, types_before = 0, len(set(tokens))
        lm = model.lm_spaced if spaces else model.lm_letters
        prior = [model.letter_freq[c] + 1 for c in model.alphabet] + ([0] if spaces else [])
        fixed = {SPACE: A} if spaces else None
        fs = FastSolver(lm, tokens, prior, fixed=fixed)
        n_it = iters or (300000 if rung == 1 else 2000000)
        best = max((fs.anneal(Random(seed * 10 + r), n_it) for r in range(3)), key=lambda x: x[1])
        sym = model.alphabet + [' ']
        dec = [sym[k].strip() for k in best[0][fs.c]]
        return dec, best[1], dict(relabelled=relabelled, types=len(fs.types), types_before=types_before)
    tokens, relabelled, types_before = merge_rare(tokens)
    fs = FastSolver(model.lm_letters, tokens, [model.letter_freq[c] + 1 for c in model.alphabet])
    n1, n2 = iters or (3000000, 400000)
    st = max((fs.anneal(Random(seed * 10 + r), n1, t_scale=0.1, t_ratio=1e-2) for r in range(3)), key=lambda x: x[1])
    vs = VerboseSolver(model.lm_letters, tokens, model.unit_list, model.alphabet, set(model.units), model.p,
                       model.unit_prior, model.pad)
    key, score = vs.anneal(Random(seed), n2, start=st[0])
    dec = [model.unit_list[k] for k in key[vs.c[4:-1]]]
    return dec, score, dict(relabelled=relabelled, types=vs.T, types_before=types_before)


def token_accuracy(decoded, truth):
    return 1 - sum(lev(a, b) for a, b in zip(decoded, truth)) / max(1, sum(len(x) for x in truth))
