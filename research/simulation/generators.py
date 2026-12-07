#!/usr/bin/env python3
"""Study 3 (checkpoint 32) generators: codeword layer (K1 closed, K2 compositional), cipher
families C1, C2a, C2b, C2c, C3, C4, C5 and nonsemantic families N1, N2, N3, as frozen in
research/simulation/PROTOCOL.md. Every generator returns a text in the battery's line format.
Cipher generators also return the true plaintext units for round-trip validation.
Flo's Lobster"""
import bisect, collections as C, gzip, hashlib, json, random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
START, END = '<S>', '<E>'
MAXLEN = 15
CAP_WORDS = 30000
CORPORA = {
    'French': ('research/old_french/analysis/corpus_words.json.gz', 'research/old_french/analysis/corpus_audit.json'),
    'Latin': ('research/corpora/latin_alc/words.json.gz', 'research/corpora/latin_alc/audit.json'),
    'German': ('research/corpora/german_ref/words.json.gz', 'research/corpora/german_ref/audit.json'),
    'Occitan': ('research/corpora/occitan_cometa/words.json.gz', 'research/corpora/occitan_cometa/audit.json'),
    'Italian': ('research/corpora/italian_wikisource/words.json.gz', 'research/corpora/italian_wikisource/audit.json'),
}


def seed_of(*parts):
    return int(hashlib.sha256('|'.join(map(str, parts)).encode()).hexdigest()[:16], 16)


def weighted(rng, items, cum):
    return items[bisect.bisect_right(cum, rng.random() * cum[-1])]


def cumulative(weights):
    out, t = [], 0.
    for w in weights:
        t += w; out.append(t)
    return out


# ------------------------------------------------------------------ plaintext

def plaintext(language, replicate, n_words):
    """First n_words of the language's texts in SHA256(f'{replicate}:{id}') order, <= CAP_WORDS per text."""
    words_p, audit_p = CORPORA[language]
    audit = json.loads((ROOT / audit_p).read_text())
    allw = json.loads(gzip.decompress((ROOT / words_p).read_bytes()))
    keep = [f['id'] for f in audit['files'] if not f.get('excluded_unsupported_words')
            and (language != 'French' or f['metadata'].get('siècle') in ('14', '15'))]
    out = []
    for i in sorted(keep, key=lambda i: hashlib.sha256(f'{replicate}:{i}'.encode()).hexdigest()):
        out += allw[i][:CAP_WORDS]
        if len(out) >= n_words:
            break
    assert len(out) >= n_words, (language, replicate, len(out))
    return out[:n_words]


# ------------------------------------------------------------------ fit layer

class GlyphModel:
    """Character trigram with START x2 and END, additive smoothing 0.01."""

    def __init__(self, tokens, alpha=0.01):
        self.alphabet = sorted({c for t in tokens for c in t})
        self.outcomes = self.alphabet + [END]
        self.counts = C.defaultdict(C.Counter)
        for t in tokens:
            s = [START, START] + list(t) + [END]
            for i in range(2, len(s)):
                self.counts[(s[i - 2], s[i - 1])][s[i]] += 1
        self.alpha = alpha
        self.cache = {}

    def cum(self, ctx):
        if ctx not in self.cache:
            c = self.counts.get(ctx, {})
            self.cache[ctx] = cumulative([c.get(o, 0) + self.alpha for o in self.outcomes])
        return self.cache[ctx]

    def sample(self, rng, prefix=()):
        out = list(prefix)
        s = [START, START] + out
        while len(out) < MAXLEN:
            o = weighted(rng, self.outcomes, self.cum((s[-2], s[-1])))
            if o == END:
                if out:
                    break
                continue
            out.append(o); s.append(o)
        return tuple(out)


class Fit:
    """Everything derived from one stratum's Voynich tokens (the fit layer)."""

    def __init__(self, skeleton):
        lines = [[t for s in l['segments'] for t in s] for l in skeleton]
        self.tokens = [t for ln in lines for t in ln if t is not None]
        self.model = GlyphModel(self.tokens)
        self.initial_model = GlyphModel([ln[0] for ln in lines if ln and ln[0] is not None])
        self.final_model = GlyphModel([ln[-1] for ln in lines if len(ln) > 1 and ln[-1] is not None])
        uni = C.Counter(c for t in self.tokens for c in t)
        self.unigram = (sorted(uni), cumulative([uni[c] for c in sorted(uni)]))
        first = C.Counter(t[0] for t in self.tokens)
        self.first_items = sorted(first)
        self.first_cum = cumulative([first[c] for c in self.first_items])
        last = C.Counter(t[-1] for t in self.tokens)
        self.terminal = {g for g, _ in sorted(last.items(), key=lambda kv: (-kv[1], kv[0]))[:5]}
        splits = [(t[0], t[1:-1], t[-1]) for t in self.tokens if len(t) >= 3]
        self.splits = sorted(splits)
        bodies = C.Counter(b for _, b, _ in splits)
        self.body_items = sorted(bodies)
        self.body_cum = cumulative([bodies[b] for b in self.body_items])
        heads, tails = C.defaultdict(C.Counter), C.defaultdict(C.Counter)
        for h, b, t in splits:
            heads[b[0]][h] += 1; tails[b[-1]][t] += 1
        allh, allt = C.Counter(h for h, _, _ in splits), C.Counter(t for _, _, t in splits)
        # Fallback when a body edge glyph has no recorded context (bodies drawn from the glyph model once the
        # empirical bodies are exhausted): the overall head/tail distributions.
        self.head_all = (sorted(allh, key=lambda x: (-allh[x], x)), (sorted(allh), cumulative([allh[x] for x in sorted(allh)])))
        self.tail_all = (sorted(allt), cumulative([allt[x] for x in sorted(allt)]))
        self.head_ranked = {k: sorted(v, key=lambda x: (-v[x], x)) for k, v in heads.items()}
        self.head_dist = {k: (sorted(v), cumulative([v[x] for x in sorted(v)])) for k, v in heads.items()}
        self.tail_dist = {k: (sorted(v), cumulative([v[x] for x in sorted(v)])) for k, v in tails.items()}


class Codebook:
    def __init__(self, kind, h, seed, fit):
        self.kind, self.h, self.seed, self.fit = kind, h, seed, fit
        self.entry, self.used, self.reverse = {}, set(), {}

    def core(self, u, j):
        """K1: the whole codeword; K2: the body. Distinct across the codebook, seeded by (seed, u, j)."""
        key = (u, j)
        if key not in self.entry:
            rng = random.Random(seed_of(self.seed, u, j))
            for attempt in range(10000):
                if self.kind == 'K1' or attempt >= 1000:
                    c = self.fit.model.sample(rng)
                else:
                    c = weighted(rng, self.fit.body_items, self.fit.body_cum)
                if c not in self.used:
                    break
            else:
                raise RuntimeError('codebook exhausted')
            self.entry[key] = c; self.used.add(c); self.reverse[c] = u
        return self.entry[key]

    def emit(self, u, j, rng, head_index=None):
        c = self.core(u, j % self.h)
        if self.kind == 'K1':
            return c
        if head_index is None:
            items, cum = self.fit.head_dist.get(c[0], self.fit.head_all[1])
            head = weighted(rng, items, cum)
        else:
            ranked = self.fit.head_ranked.get(c[0], self.fit.head_all[0])
            head = ranked[head_index % len(ranked)]
        items, cum = self.fit.tail_dist.get(c[-1], self.fit.tail_all)
        return (head,) + c + (weighted(rng, items, cum),)

    def random_entry(self, rng):
        u, j = rng.choice(list(self.entry))
        return self.emit(u, j, rng)

    def decode(self, token):
        return self.reverse[token if self.kind == 'K1' else token[1:-1]]


# ------------------------------------------------------------------ helpers

def capacity(line):
    return sum(t is not None for s in line['segments'] for t in s)


def finish(line, toks):
    return dict(line, segments=[toks if toks else [None]])


def split_units(word, p, rng):
    out, i = [], 0
    while i < len(word):
        if i + 1 < len(word) and rng.random() < p:
            out.append(word[i:i + 2]); i += 2
        else:
            out.append(word[i]); i += 1
    return out


def rotate(u, k):
    return ''.join(chr((ord(c) - 97 + k) % 26 + 97) for c in u)


def glyph_table(fit, seed, values):
    rng = random.Random(seed)
    return {g: rng.randrange(values) for g in fit.model.alphabet}


# ------------------------------------------------------------------ cipher families

def cipher(family, settings, skeleton, fit, words, seed):
    """Families C1, C2a, C2b, C2c, C3 (and C4 via unit='word'). Returns (lines, log)."""
    p, h, eps = settings.get('p', 0), settings['h'], settings['eps']
    kind = settings.get('K', 'K1')
    rng = random.Random(seed)
    cb = Codebook(kind, h, seed_of(seed, 'codebook'), fit)
    T = glyph_table(fit, seed_of(seed, 'T'), 6)
    R = glyph_table(fit, seed_of(seed, 'R'), 26)
    it = iter(words)
    lines, log = [], []
    for l in skeleton:
        cap = capacity(l)
        toks, recs, prev_letter = [], [], None
        word_index = 0
        while len(toks) < cap:
            w = next(it)
            word_index += 1
            units = [w] if family == 'C4' else split_units(w, p, rng)
            prev_glyph = toks[-1][-1] if toks else None
            word_offset = T[prev_glyph] if prev_glyph is not None else 0
            rot = R[prev_glyph] if (family == 'C2b' and prev_glyph is not None) else 0
            if family == 'C2b' and rng.random() < eps:
                rot = rng.randrange(26)
            for u in units:
                enc_u = rotate(u, rot) if family == 'C2b' else u
                head = None
                if family in ('C1', 'C2b', 'C4'):
                    j = rng.randrange(h)
                elif family == 'C2a':
                    j = head = word_offset
                elif family == 'C2c':
                    j = head = T[toks[-1][-1]] if toks else 0
                elif family == 'C3':
                    j = head = (ord(prev_letter) - 97) if prev_letter else 0
                if family in ('C2a', 'C2c', 'C3') and rng.random() < eps:
                    j = head = rng.randrange(26)
                tok = cb.emit(enc_u, j, rng, head)
                if rng.random() < eps:                       # wrong table entry, uniform over the codebook
                    tok = cb.random_entry(rng)
                toks.append(tok)
                recs.append((word_index, u, enc_u, rot))
                prev_letter = u[-1]
        lines.append(finish(l, toks)); log.append(recs)
    return lines, dict(codebook=cb, lines=log, T=T, R=R)


def continuous(settings, skeleton, fit, words, seed):
    """C5: letters -> single K1 codewords, concatenated, split after terminal glyphs, lines filled to capacity."""
    rng = random.Random(seed)
    cb = Codebook('K1', 1, seed_of(seed, 'codebook'), fit)
    eps = settings['eps']

    def tokens():
        buf = []
        for w in words:
            for ch in w:
                c = cb.emit(ch, 0, rng)
                if rng.random() < eps:
                    c = cb.random_entry(rng)
                for g in c:
                    buf.append(g)
                    if g in fit.terminal:
                        yield tuple(buf); buf = []
    it = tokens()
    lines = [finish(l, [next(it) for _ in range(capacity(l))]) for l in skeleton]
    return lines, dict(codebook=cb)


# ------------------------------------------------------------------ nonsemantic families

def edit(tok, rng, fit):
    items, cum = fit.unigram
    t = list(tok)
    op = rng.choice(['sub', 'ins', 'del'] if len(t) > 1 else ['sub', 'ins'])
    i = rng.randrange(len(t) + (op == 'ins'))
    if op == 'sub':
        t[i] = weighted(rng, items, cum)
    elif op == 'ins':
        t.insert(i, weighted(rng, items, cum))
    else:
        del t[i]
    return tuple(t)


def overlay(lines, fit, rng):
    out = []
    for l in lines:
        toks = [t for t in l['segments'][0] if t is not None]
        if toks:
            toks[0] = fit.initial_model.sample(rng)
            if len(toks) > 1:
                toks[-1] = fit.final_model.sample(rng)
        out.append(finish(l, toks))
    return out


def nonsemantic(family, settings, skeleton, fit, seed):
    rng = random.Random(seed)
    lines, page, prev_line, row = [], None, None, 0
    if family == 'N2':
        Q = {}
        for g in fit.model.alphabet:
            w = [rng.gammavariate(.3, 1) for _ in fit.first_items]
            Q[g] = cumulative([x + 1e-12 for x in w])
    if family == 'N3':
        H = settings['H']
        table = [rng.choice(fit.splits) for _ in range(H)]
    for l in skeleton:
        if l['page'] != page:
            page, prev_line = l['page'], None
            if family == 'N3':
                row = rng.randrange(settings['H'])
        toks = []
        for i in range(capacity(l)):
            if family == 'N1':
                c, k = settings['c'], settings['k']
                above = prev_line[i] if prev_line is not None and i < len(prev_line) else None
                inline = toks[-k:]
                if rng.random() < c and (inline or above is not None):
                    src = above if (above is not None and (not inline or rng.random() < .5)) else rng.choice(inline)
                    for _ in range(rng.choices([0, 1, 2], [.5, .35, .15])[0]):
                        src = edit(src, rng, fit)
                    toks.append(src)
                else:
                    toks.append(fit.model.sample(rng))
            elif family == 'N2':
                if toks and rng.random() < settings['lam']:
                    first = weighted(rng, fit.first_items, Q[toks[-1][-1]])
                else:
                    first = weighted(rng, fit.first_items, fit.first_cum)
                toks.append(fit.model.sample(rng, prefix=(first,)))
            elif family == 'N3':
                H = settings['H']
                toks.append((table[row][0],) + table[(row + 1) % H][1] + (table[(row + 2) % H][2],))
                row = (row + settings['s']) % H
        lines.append(finish(l, toks))
        prev_line = toks
    if settings.get('overlay'):
        lines = overlay(lines, fit, rng)
    return lines, {}


def generate(family, settings, skeleton, fit, words, seed):
    """words: the replicate's plaintext word list (None for nonsemantic families)."""
    if family.startswith('N'):
        return nonsemantic(family, settings, skeleton, fit, seed)
    if family == 'C5':
        return continuous(settings, skeleton, fit, words, seed)
    return cipher(family, settings, skeleton, fit, words, seed)
