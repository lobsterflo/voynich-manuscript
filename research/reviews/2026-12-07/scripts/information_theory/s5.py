from load import *
rng = random.Random(17)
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
    seqs = [[ts[0][0] for ts in p[1:]] for _, p in paras if len(p) >= 3]
    glyphs = [g for g, _ in C.Counter(g for s in seqs for g in s).most_common(8)]
    tr = C.Counter((a, b) for s in seqs for a, b in zip(s, s[1:])); ua = C.Counter(a for s in seqs for a in s[:-1]); ub = C.Counter(b for s in seqs for b in s[1:]); n = sum(tr.values())
    print('  obs/exp transition table (rows: line k initial glyph, cols: line k+1), counts>=; n=%d' % n)
    print('      ' + ' '.join('%5s' % g for g in glyphs))
    for a in glyphs:
        print('   %s  ' % a + ' '.join('%5.2f' % (tr[(a, b)]*n/(ua[a]*ub[b])) for b in glyphs) + '   n=%d' % ua[a])
    for d in (1, 2, 3, 4, 5, 6):
        obs = [(s[i], s[i+d]) for s in seqs for i in range(len(s)-d)]
        o = sum(a == b for a, b in obs)/len(obs); nulls = []
        for _ in range(200):
            sh = [rng.sample(s, len(s)) for s in seqs]
            pr = [(s[i], s[i+d]) for s in sh for i in range(len(s)-d)]
            nulls.append(sum(a == b for a, b in pr)/len(pr))
        nulls.sort()
        print('  lag %d same-initial-glyph rate obs %.4f  null %.4f [%.4f, %.4f]  n=%d' % (d, o, sum(nulls)/200, nulls[5], nulls[194], len(obs)))
    # same for second position token first glyph, and for stripped initial (2nd glyph of first token), and whole first token
    for name, f in [('2nd token first glyph', lambda ts: ts[1][0] if len(ts) > 1 else None), ('line-initial token 2nd glyph', lambda ts: ts[0][1:2] or None),
                    ('line-initial whole token', lambda ts: ts[0]), ('line-final whole token', lambda ts: ts[-1]), ('line-final last glyph', lambda ts: ts[-1][-1]),
                    ('token at position 4 first glyph', lambda ts: ts[3][0] if len(ts) > 5 else None)]:
        sq = [[f(ts) for ts in p[1:]] for _, p in paras if len(p) >= 3]
        def rate(sq):
            pr = [(a, b) for s in sq for a, b in zip(s, s[1:]) if a is not None and b is not None]
            return sum(a == b for a, b in pr)/len(pr)
        o = rate(sq); nulls = sorted(rate([rng.sample(s, len(s)) for s in sq]) for _ in range(200))
        print('  consecutive lines same %-30s obs %.4f null %.4f [%.4f, %.4f]' % (name, o, sum(nulls)/200, nulls[5], nulls[194]))
    # prefix vs following glyph dependence: line-initial vs interior
    def mi(pairs):
        c = C.Counter(pairs); a = C.Counter(x for x, _ in pairs); b = C.Counter(y for _, y in pairs); n = len(pairs)
        return sum(v/n*math.log2(v*n/(a[x]*b[y])) for (x, y), v in c.items())
    ini = [(ts[0][0], ts[0][1]) for _, p in paras for ts in p[1:] if len(ts[0]) >= 2]
    inter = [(t[0], t[1]) for _, p in paras for ts in p for t in ts[1:] if len(t) >= 2]
    sub = [rng.sample(inter, len(ini)) for _ in range(20)]
    print('  MI(first glyph; second glyph): line-initial %.3f (n=%d)   interior subsampled to same n %.3f' % (mi(ini), len(ini), sum(mi(s) for s in sub)/20))
