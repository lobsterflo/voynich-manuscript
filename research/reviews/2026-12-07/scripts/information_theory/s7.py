from load import *
rng = random.Random(23)
L = load()
for lang in 'AB':
    print('=====', lang)
    paras = []; cur = None; page = None
    for l in L:
        if l['lang'] != lang: continue
        toks = [t for s in l['segments'] for t in s if t]
        if not toks: continue
        if l['marker'] != '+' or l['page'] != page or cur is None:
            cur = []; paras.append((l['page'], cur)); page = l['page']
        cur.append(toks)
    S = [ts for _, p in paras for ts in p]
    # doubling heterogeneity: per-type observed adjacent identical pairs vs within-line shuffle expectation
    def per_type(S):
        c = C.Counter()
        for ts in S:
            for a, b in zip(ts, ts[1:]):
                if a == b: c[a] += 1
        return c
    obs = per_type(S); R = 300; acc = C.Counter(); sims = []
    for _ in range(R):
        sh = [rng.sample(ts, len(ts)) for ts in S]; c = per_type(sh); sims.append(c); acc.update(c)
    exp = {t: acc[t]/R for t in set(acc) | set(obs)}
    def disp(c):  # Poisson deviance-like dispersion across types with exp>=1
        return sum((c[t]-e)**2/e for t, e in exp.items() if e >= 1.0)
    d0 = disp(obs); ds = sorted(disp(c) for c in sims)
    ntypes = sum(e >= 1 for e in exp.values())
    print('  doubling heterogeneity over %d types with shuffle-expected>=1 pair: chi2-like obs %.1f, shuffle mean %.1f, 95th %.1f, max %.1f' % (ntypes, d0, sum(ds)/R, ds[int(.95*R)], ds[-1]))
    print('  per type obs/exp:', ' '.join('%s %d/%.1f' % (t, obs[t], e) for t, e in sorted(exp.items(), key=lambda kv: -kv[1])[:14]))
    # position-resolved vertical same-glyph rate (first glyph and last glyph), continuation lines within paragraph
    def rate(seqs):
        pr = [(a, b) for s in seqs for a, b in zip(s, s[1:]) if a is not None and b is not None]
        return sum(a == b for a, b in pr)/len(pr), len(pr)
    print('  vertical same-glyph rate obs/null by slot (continuation lines within paragraph; null = line order shuffled within paragraph)')
    for part, g in [('first glyph', lambda t: t[0]), ('last glyph', lambda t: t[-1])]:
        row = []
        for pos in [0, 1, 2, 3, 4, -2, -1]:
            def f(ts):
                if len(ts) < 7: return None
                return g(ts[pos])
            seqs = [[f(ts) for ts in p[1:]] for _, p in paras if len(p) >= 3]
            o, n = rate(seqs); nulls = sorted(rate([rng.sample(s, len(s)) for s in seqs])[0] for _ in range(200))
            row.append('pos %+d: %.3f/%.3f%s' % (pos if pos < 0 else pos+1, o, sum(nulls)/200, '*' if (o < nulls[5] or o > nulls[194]) else ''))
        print('   %-11s %s' % (part, '  '.join(row)))
    # margin stream higher-order structure: repeated 3-grams and 4-grams vs first-order Markov surrogate (fit on the stream, same paragraph lengths)
    seqs = [[ts[0][0] for ts in p[1:]] for _, p in paras if len(p) >= 3]
    tr = C.defaultdict(C.Counter); st = C.Counter()
    for s in seqs:
        st[s[0]] += 1
        for a, b in zip(s, s[1:]): tr[a][b] += 1
    def draw(counter):
        r = rng.random()*sum(counter.values()); t = 0
        for k, v in counter.items():
            t += v
            if r <= t: return k
    def surrogate():
        out = []
        for s in seqs:
            x = [draw(st)]
            while len(x) < len(s): x.append(draw(tr[x[-1]]) if tr[x[-1]] else draw(st))
            out.append(x)
        return out
    def rep_ngrams(sq, n):
        c = C.Counter(tuple(s[i:i+n]) for s in sq for i in range(len(s)-n+1))
        return sum(v for v in c.values() if v >= 2), -sum(v/sum(c.values())*math.log2(v/sum(c.values())) for v in c.values())
    for n in (3, 4, 5):
        o = rep_ngrams(seqs, n); su = [rep_ngrams(surrogate(), n) for _ in range(200)]
        a = sorted(x[0] for x in su); h = sorted(x[1] for x in su)
        print('  margin %d-grams: repeated-instance count obs %d, Markov-1 surrogate %.0f [%d, %d]; block entropy obs %.3f surrogate %.3f [%.3f, %.3f]' % (n, o[0], sum(a)/200, a[5], a[194], o[1], sum(h)/200, h[5], h[194]))
