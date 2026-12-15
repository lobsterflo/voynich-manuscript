from load import *
rng = random.Random(13)
L = load()
print('markers', C.Counter(l['marker'] for l in L))
def mi(pairs):
    c = C.Counter(pairs); a = C.Counter(x for x, _ in pairs); b = C.Counter(y for _, y in pairs); n = len(pairs)
    return sum(v/n*math.log2(v*n/(a[x]*b[y])) for (x, y), v in c.items())
for lang in 'AB':
    print('=====', lang)
    # paragraphs: start at marker != '+'
    paras = []; cur = None; page = None
    for l in L:
        if l['lang'] != lang: continue
        toks = [t for s in l['segments'] for t in s if t]
        if not toks: continue
        if l['marker'] != '+' or l['page'] != page or cur is None:
            cur = []; paras.append((l['page'], cur)); page = l['page']
        cur.append(toks)
    nl = sum(len(p) for _, p in paras)
    print('  paragraphs', len(paras), 'lines', nl, 'lines/para %.1f' % (nl/len(paras)))
    # 1. vertical coupling among continuation lines within paragraph (exclude paragraph first line)
    def pairs_of(paras, f):
        return [(f(a), f(b)) for _, p in paras for a, b in zip(p[1:], p[2:])]
    for name, f in [('initial first glyph', lambda ts: ts[0][0]), ('final last glyph', lambda ts: ts[-1][-1])]:
        obs = pairs_of(paras, f); o = mi(obs); same = sum(a == b for a, b in obs)/len(obs)
        nm, ns = [], []
        for _ in range(300):
            sh = [(pg, p[:1] + rng.sample(p[1:], len(p)-1)) for pg, p in paras]
            pr = pairs_of(sh, f); nm.append(mi(pr)); ns.append(sum(a == b for a, b in pr)/len(pr))
        nm.sort(); ns.sort()
        print('  continuation-line vertical %-20s n=%d MI obs %.4f null %.4f (95th %.4f) | same-glyph rate obs %.4f null %.4f [2.5%% %.4f, 97.5%% %.4f]' % (name, len(obs), o, sum(nm)/300, nm[285], same, sum(ns)/300, ns[7], ns[292]))
    # first glyph by line index in paragraph
    for idx, nm_ in [(0, 'para line 1'), (1, 'line 2'), (2, 'line 3'), (-1, 'last line (para>=4)')]:
        sel = [p[idx] for _, p in paras if len(p) >= 4]
        c = C.Counter(ts[0][0] for ts in sel); n = len(sel)
        print('  %-20s n=%d first glyph: %s' % (nm_, n, ' '.join('%s %.2f' % (g, v/n) for g, v in c.most_common(8))))
    mid = [ts for _, p in paras if len(p) >= 4 for ts in p[1:-1]]; lastl = [p[-1] for _, p in paras if len(p) >= 4]
    print('  tokens per line: para line1 %.1f, middle %.1f, last %.1f' % (sum(len(p[0]) for _, p in paras if len(p) >= 4)/len(lastl), sum(map(len, mid))/len(mid), sum(map(len, lastl))/len(lastl)))
    # 2. does the line-initial glyph predict the line's interior? MI(initial glyph ; interior first glyphs), null: permute initial glyph among continuation lines within paragraph
    cont = [(k, j) for k, (_, p) in enumerate(paras) for j in range(1, len(p)) if len(p[j]) >= 4]
    def stat(assign, feat):
        pr = []
        for (k, j), g in assign.items():
            for t in paras[k][1][j][2:-1]: pr.append((g, feat(t)))
        return mi(pr)
    for fname, feat in [('interior first glyph', lambda t: t[0]), ('interior last glyph', lambda t: t[-1]), ('interior whole token (top types only)', None)]:
        if feat is None:
            cnt = C.Counter(t for _, p in paras for ts in p for t in ts); topset = set(t for t, _ in cnt.most_common(60))
            feat = lambda t: t if t in topset else '*'
        base = {(k, j): paras[k][1][j][0][0] for k, j in cont}
        o = stat(base, feat); nulls = []
        byp = C.defaultdict(list)
        for k, j in cont: byp[k].append(j)
        for _ in range(100):
            a = {}
            for k, js in byp.items():
                gs = [paras[k][1][j][0][0] for j in js]; rng.shuffle(gs)
                for j, g in zip(js, gs): a[(k, j)] = g
            nulls.append(stat(a, feat))
        nulls.sort()
        print('  MI(line-initial glyph ; %s at positions 3..n-1) obs %.4f  null %.4f  95th %.4f' % (fname, o, sum(nulls)/100, nulls[95]))
    # 4. m-substitution at line end
    S = [ts for _, p in paras for ts in p]
    interior = C.Counter(t for ts in S for t in ts[1:-1])
    fin_m = [ts[-1] for ts in S if len(ts) >= 3 and ts[-1].endswith('m') and len(ts[-1]) >= 3]
    print('  line-final -m tokens:', len(fin_m), 'self attested interior>=2: %.3f' % (sum(interior[t] >= 2 for t in fin_m)/len(fin_m)))
    for rep_ in ['r', 'l', 'n', 'in', 'iin', 'y', 's', 'd', '']:
        print('     m->%-4s attested interior>=2: %.3f' % (rep_ or 'Ø', sum(interior[t[:-1]+rep_] >= 2 for t in fin_m)/len(fin_m)), end='')
    print()
    ctrl = [t for ts in S for t in ts[1:-1] if t.endswith('r') and len(t) >= 3]
    print('     control interior -r tokens n=%d: r->l %.3f r->n %.3f r->m %.3f r->y %.3f' % (len(ctrl), *[sum(interior[t[:-1]+x] >= 2 for t in ctrl)/len(ctrl) for x in 'lnmy']))
    print('     top line-final -m tokens:', C.Counter(fin_m).most_common(10))
