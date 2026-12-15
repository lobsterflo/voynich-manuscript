from load import *
sys.path.insert(0, str(ROOT/'research/simulation'))
import generators as G
rng = random.Random(29)
L = load()
def cmi_perm(triples, R=40):
    """I(X;Y|Z) plug-in, and mean under permuting X within Z strata."""
    def cmi(tr):
        by = C.defaultdict(list)
        for x, y, z in tr: by[z].append((x, y))
        n = len(tr); tot = 0.
        for z, pr in by.items():
            c = C.Counter(pr); a = C.Counter(x for x, _ in pr); b = C.Counter(y for _, y in pr); m = len(pr)
            tot += sum(v*math.log2(v*m/(a[x]*b[y])) for (x, y), v in c.items())
        return tot/n
    o = cmi(triples); by = C.defaultdict(list)
    for i, (x, y, z) in enumerate(triples): by[z].append(i)
    nulls = []
    for _ in range(R):
        xs = [t[0] for t in triples]
        for z, ids in by.items():
            vals = [xs[i] for i in ids]; rng.shuffle(vals)
            for i, v in zip(ids, vals): xs[i] = v
        nulls.append(cmi([(xs[i], t[1], t[2]) for i, t in enumerate(triples)]))
    return o, sum(nulls)/R
def parts(t): return t[0], t[1:-1], t[-1]
for lang in 'AB':
    S = [[t for s in l['segments'] for t in s if t] for l in L if l['lang'] == lang]
    S = [ts for ts in S if ts]
    print('=====', lang)
    J = [(a, b) for ts in S for a, b in zip(ts, ts[1:]) if len(a) >= 3 and len(b) >= 3]
    for name, tr in [('I(prev last ; first)', [(a[-1], b[0], 0) for a, b in J]),
                     ('I(prev last ; body)', [(a[-1], b[1:-1], 0) for a, b in J]),
                     ('I(prev last ; body | first)', [(a[-1], b[1:-1], b[0]) for a, b in J]),
                     ('I(prev last ; first | body)', [(a[-1], b[0], b[1:-1]) for a, b in J]),
                     ('I(prev last ; 2nd glyph | first)', [(a[-1], b[1], b[0]) for a, b in J]),
                     ('I(prev last ; first two glyphs)', [(a[-1], b[:2], 0) for a, b in J]),
                     ('I(prev last ; rest after 2 | first two)', [(a[-1], b[2:], b[:2]) for a, b in J]),
                     ('I(prev last two ; first two glyphs)', [(a[-2:], b[:2], 0) for a, b in J]),
                     ('I(prev last ; last)', [(a[-1], b[-1], 0) for a, b in J]),
                     ('I(prev body ; body | prev last, first)', [(a[1:-1], b[1:-1], (a[-1], b[0])) for a, b in J])]:
        o, nl = cmi_perm(tr, 20)
        print('  %-42s plug-in %.3f  perm-null %.3f  excess %.3f' % (name, o, nl, o-nl))
    # within-token total correlation among (first, body, last), bias-corrected by permuting parts across tokens
    toks = [t for ts in S for t in ts if len(t) >= 3]
    def tc(tk):
        P = [parts(t) for t in tk]
        return ent(C.Counter(p[0] for p in P)) + ent(C.Counter(p[1] for p in P)) + ent(C.Counter(p[2] for p in P)) - ent(C.Counter(P)), ent(C.Counter(P)), [ent(C.Counter(p[i] for p in P)) for i in range(3)]
    o, h, hs = tc(toks)
    nulls = []
    for _ in range(10):
        f = [t[0] for t in toks]; b = [t[1:-1] for t in toks]; l = [t[-1] for t in toks]; rng.shuffle(f); rng.shuffle(l)
        nulls.append(tc([x+y+z for x, y, z in zip(f, b, l)])[0])
    print('  Voynich tokens>=3: H(token) %.2f; H(first) %.2f H(body) %.2f H(last) %.2f; total correlation %.2f (independent-parts null %.2f)' % (h, *hs, o, sum(nulls)/10))
    n = len(toks)
    for language in ['French', 'Latin']:
        w = [x for x in G.plaintext(language, 0, n*2) if len(x) >= 3][:n]
        o, h, hs = tc(w); nulls = []
        for _ in range(10):
            f = [t[0] for t in w]; b = [t[1:-1] for t in w]; l = [t[-1] for t in w]; rng.shuffle(f); rng.shuffle(l)
            nulls.append(tc([x+y+z for x, y, z in zip(f, b, l)])[0])
        print('  %s words>=3 (n=%d): H(word) %.2f; H(first) %.2f H(body) %.2f H(last) %.2f; total correlation %.2f (null %.2f)' % (language, len(w), h, *hs, o, sum(nulls)/10))
