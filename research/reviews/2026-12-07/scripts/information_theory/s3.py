from load import *
rng = random.Random(11)
L = load()
def strat(lang):
    out = []
    for l in L:
        if l['lang'] != lang: continue
        toks = [t for s in l['segments'] for t in s if t]
        if toks: out.append((l['page'], toks, l['marker']))
    return out
def mi(pairs):
    c = C.Counter(pairs); a = C.Counter(x for x, _ in pairs); b = C.Counter(y for _, y in pairs); n = len(pairs)
    return sum(v/n*math.log2(v*n/(a[x]*b[y])) for (x, y), v in c.items())
for lang in 'AB':
    S = strat(lang)
    print('=====', lang)
    # (a) adjacent identical pairs by type
    cnt = C.Counter(t for _, ts, _ in S for t in ts)
    top = [t for t, _ in cnt.most_common(30)]
    def ident(S, excl):
        return sum(1 for _, ts, _ in S for a, b in zip(ts, ts[1:]) if a == b and a not in excl)
    def shuf(S):
        out = []
        for p, ts, m in S:
            ts = ts[:]; rng.shuffle(ts); out.append((p, ts, m))
        return out
    for k in (0, 10, 30, 100):
        excl = set(t for t, _ in cnt.most_common(k))
        o = ident(S, excl); e = sum(ident(shuf(S), excl) for _ in range(40))/40
        print('  adjacent identical, excluding top-%d types: obs %d  shuffle %.1f  ratio %.2f' % (k, o, e, o/e if e else float('nan')))
    pairs = C.Counter(a for _, ts, _ in S for a, b in zip(ts, ts[1:]) if a == b)
    print('  identical-pair types:', pairs.most_common(12), 'distinct', len(pairs))
    # (b) vertical coupling at line edges
    bypage = C.defaultdict(list)
    for p, ts, m in S: bypage[p].append(ts)
    def edge_pairs(bp, f):
        return [(f(a), f(b)) for ls in bp.values() for a, b in zip(ls, ls[1:])]
    for name, f in [('line-initial first glyph', lambda ts: ts[0][0]), ('line-final last glyph', lambda ts: ts[-1][-1]),
                    ('line-initial token 2nd glyph', lambda ts: ts[0][1:2]), ('line length parity', lambda ts: len(ts) % 2)]:
        o = mi(edge_pairs(bypage, f)); nulls = []
        for _ in range(200):
            bp = {p: rng.sample(ls, len(ls)) for p, ls in bypage.items()}
            nulls.append(mi(edge_pairs(bp, f)))
        nulls.sort()
        print('  vertical MI %-30s obs %.4f  page-line-shuffle mean %.4f  95th %.4f' % (name, o, sum(nulls)/200, nulls[190]))
    # (c) strip tests
    interior = C.Counter(t for _, ts, _ in S for t in ts[1:-1])
    allc = cnt
    def strip_rate(tokens, cut):
        ok = n = 0
        for t in tokens:
            if len(t) < 3: continue
            n += 1; ok += interior[cut(t)] >= 2
        return ok/n, n
    first = [ts[0] for _, ts, _ in S if len(ts) >= 3]; last = [ts[-1] for _, ts, _ in S if len(ts) >= 3]
    inter = [t for _, ts, _ in S for t in ts[1:-1]]
    print('  self attested>=2 interior types: initial %.3f interior %.3f final %.3f' % tuple(sum(interior[t] >= (3 if grp is inter else 2) for t in grp)/len(grp) for grp in (first, inter, last)))
    print('  strip-first-glyph gives interior type(>=2): line-initial %.3f (n=%d)  interior %.3f (n=%d)' % (strip_rate(first, lambda t: t[1:]) + strip_rate(inter, lambda t: t[1:])))
    print('  strip-last-glyph gives interior type(>=2):  line-final %.3f (n=%d)  interior %.3f (n=%d)' % (strip_rate(last, lambda t: t[:-1]) + strip_rate(inter, lambda t: t[:-1])))
    # by first glyph for line-initial
    fg = C.Counter(t[0] for t in first); ig = C.Counter(t[0] for t in inter)
    print('  first-glyph share initial vs interior:', ' '.join('%s %.2f/%.2f' % (g, fg[g]/len(first), ig[g]/len(inter)) for g, _ in fg.most_common(10)))
    lg = C.Counter(t[-1] for t in last); il = C.Counter(t[-1] for t in inter)
    print('  last-glyph share final vs interior:', ' '.join('%s %.2f/%.2f' % (g, lg[g]/len(last), il[g]/len(inter)) for g, _ in lg.most_common(10)))
    print('  mean length: initial %.2f second %.2f interior %.2f final %.2f' % (sum(map(len, first))/len(first),
          sum(len(ts[1]) for _, ts, _ in S if len(ts) >= 3)/len(first), sum(map(len, inter))/len(inter), sum(map(len, last))/len(last)))
    # (e) repeated ordered pairs with class-preserving null (swap tokens with same first+last glyph within page)
    def rep(S, d=1):
        c = C.Counter()
        for _, ts, _ in S:
            for i in range(len(ts)-d):
                if ts[i] != ts[i+d]: c[(ts[i], ts[i+d])] += 1
        return sum(v for v in c.values() if v >= 2)
    def class_shuffle(S):
        pools = C.defaultdict(list)
        for p, ts, _ in S:
            for t in ts: pools[(p, t[0], t[-1])].append(t)
        for k in pools: rng.shuffle(pools[k])
        return [(p, [pools[(p, t[0], t[-1])].pop() for t in ts], m) for p, ts, m in S]
    def page_shuffle(S):
        pools = C.defaultdict(list)
        for p, ts, _ in S: pools[p] += ts
        for k in pools: rng.shuffle(pools[k])
        return [(p, [pools[p].pop() for t in ts], m) for p, ts, m in S]
    o = rep(S); e1 = sum(rep(shuf(S)) for _ in range(10))/10; e2 = sum(rep(class_shuffle(S)) for _ in range(10))/10; e3 = sum(rep(page_shuffle(S)) for _ in range(10))/10
    print('  lag-1 repeated pairs: obs %d  line-shuffle %.0f (%.2f)  page-shuffle %.0f (%.2f)  page-shuffle keeping first+last glyph %.0f (%.2f)' % (o, e1, o/e1, e3, o/e3, e2, o/e2))
# (f) labels
lab = labels()
prose = C.defaultdict(C.Counter)
for l in L:
    for s in l['segments']:
        for t in s:
            if t: prose[l['page']][t] += 1
allprose = C.Counter()
for p in prose: allprose.update(prose[p])
lt = [(l['page'], t, l['kind'], l['ill']) for l in lab for t in l['toks']]
print('labels: tokens', len(lt), 'share of label tokens whose type occurs in prose anywhere: %.3f' % (sum(allprose[t] > 0 for _, t, _, _ in lt)/len(lt)),
      ' share occurring >=5x in prose: %.3f' % (sum(allprose[t] >= 5 for _, t, _, _ in lt)/len(lt)))
ill = {l['page']: l['ill'] for l in L}
same = other = n = 0; exp = 0.
for p, t, k, i in lt:
    if p not in prose: continue
    n += 1; same += prose[p][t] > 0
    npg = sum(prose[p].values())
    # expectation: for other pages of same illustration class, prob that a size-npg sample contains t
    js = [q for q in prose if q != p and ill[q] == i]
    if not js: js = [q for q in prose if q != p]
    exp += sum(1-(1-prose[q][t]/sum(prose[q].values()))**npg for q in js)/len(js)
print('labels on pages with prose: n=%d  type occurs in same-page prose: %.3f  expected from other same-class pages (size-adjusted): %.3f' % (n, same/n, exp/n))
print(C.Counter(k for _, _, k, _ in lt))
