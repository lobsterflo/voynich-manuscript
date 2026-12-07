from load import *
sys.path.insert(0, str(ROOT/'research/simulation'))
import generators as G
rng = random.Random(7)
L = load()

def strat(lang):
    out = []
    for l in L:
        if l['lang'] != lang: continue
        toks = [t for s in l['segments'] for t in s if t]
        if toks: out.append((l['page'], toks))
    return out

def french_like(S, language, rep):
    n = sum(len(t) for _, t in S)
    w = G.plaintext(language, rep, n); it = iter(w)
    return [(p, [next(it) for _ in t]) for p, t in S]

def shuffle_in_line(S):
    out = []
    for p, t in S:
        t = t[:]; rng.shuffle(t); out.append((p, t))
    return out

def shuffle_in_page(S):
    by = C.defaultdict(list)
    for p, t in S: by[p] += t
    for p in by: rng.shuffle(by[p])
    it = {p: iter(v) for p, v in by.items()}
    return [(p, [next(it[p]) for _ in t]) for p, t in S]

def shuffle_global(S):
    allt = [x for _, t in S for x in t]; rng.shuffle(allt); it = iter(allt)
    return [(p, [next(it) for _ in t]) for p, t in S]

def cache_decomp(S):
    """Mixture of global(other pages) / page(other lines) / adjacent lines / same line(other tokens). EM on weights."""
    glob = C.Counter(x for _, t in S for x in t); N = sum(glob.values())
    pagec = C.defaultdict(C.Counter)
    for p, t in S: pagec[p].update(t)
    V0 = 1/50000
    rows = []
    for k, (p, t) in enumerate(S):
        lc = C.Counter(t)
        adj = C.Counter()
        if k > 0 and S[k-1][0] == p: adj.update(S[k-1][1])
        if k+1 < len(S) and S[k+1][0] == p: adj.update(S[k+1][1])
        pc = pagec[p]; npage = sum(pc.values())
        # global excluding this page
        Ng = N - npage
        Tg = len(glob)  # approx
        nadj = sum(adj.values())
        for x in t:
            pg = (glob[x] - pc[x] + Tg*V0) / (Ng + Tg)
            # page excluding this line and adjacent lines
            cp = pc[x] - lc[x] - adj[x]; npp = npage - len(t) - nadj
            pp = cp/npp if npp > 0 else 0.
            pa = adj[x]/nadj if nadj else 0.
            pl = (lc[x]-1)/(len(t)-1) if len(t) > 1 else 0.
            rows.append((pg, pp, pa, pl))
    def fit(idx):
        w = [1/len(idx)]*len(idx)
        for _ in range(60):
            acc = [0.]*len(idx); ll = 0.
            for r in rows:
                ps = [w[j]*r[i] for j, i in enumerate(idx)]; s = sum(ps); ll += math.log2(s)
                for j in range(len(idx)): acc[j] += ps[j]/s
            w = [a/len(rows) for a in acc]
        return -ll/len(rows), w
    res = {}
    for name, idx in [('G', [0]), ('G+page', [0, 1]), ('G+page+adj', [0, 1, 2]), ('G+page+adj+line', [0, 1, 2, 3])]:
        res[name] = fit(idx)
    return res

def rep_bigrams(S, d):
    c = C.Counter()
    for _, t in S:
        for i in range(len(t)-d):
            if t[i] != t[i+d]: c[(t[i], t[i+d])] += 1
    return sum(v for v in c.values() if v >= 2)

def rep_unordered(S):
    c = C.Counter()
    for _, t in S:
        u = sorted(set(t))
        for i in range(len(u)):
            for j in range(i+1, len(u)): c[(u[i], u[j])] += 1
    return sum(v for v in c.values() if v >= 2)

def report(name, S):
    print('==', name)
    base = cache_decomp(S)
    prev = None
    for k, (ll, w) in base.items():
        print('   %-18s loss %.3f  %s  w=%s' % (k, ll, '' if prev is None else 'gain %.3f' % (prev-ll), ['%.3f' % x for x in w])); prev = ll
    sp = cache_decomp(shuffle_in_page(S)); sg = cache_decomp(shuffle_global(S))
    print('   page-shuffled: ', ' '.join('%s %.3f' % (k, v[0]) for k, v in sp.items()))
    print('   global-shuffled:', ' '.join('%s %.3f' % (k, v[0]) for k, v in sg.items()))
    for d in range(1, 7):
        o = rep_bigrams(S, d); nl = [rep_bigrams(shuffle_in_line(S), d) for _ in range(10)]
        print('   lag %d repeated ordered pairs: obs %d  line-shuffle %.0f  ratio %.2f' % (d, o, sum(nl)/10, o/(sum(nl)/10)))
    o = rep_unordered(S); nl = [rep_unordered(shuffle_in_page(S)) for _ in range(10)]; ng = [rep_unordered(shuffle_global(S)) for _ in range(5)]
    print('   unordered same-line pairs repeated: obs %d  page-shuffle %.0f ratio %.3f  global-shuffle %.0f ratio %.3f' % (o, sum(nl)/10, o/(sum(nl)/10), sum(ng)/5, o/(sum(ng)/5)))

for lang in 'AB':
    S = strat(lang)
    report('Voynich '+lang, S)
    for language in ['French', 'Latin']:
        report('%s words in %s layout' % (language, lang), french_like(S, language, 0))
