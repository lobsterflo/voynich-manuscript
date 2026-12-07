"""Latent-class ceiling: exchange clustering of units to maximise adjacent class-bigram likelihood (within lines),
held-out gain in bits per junction. Rough scratch version."""
from load import *
import numpy as np
sys.path.insert(0, str(ROOT/'research/simulation'))
import generators as G
L = load()

def vlines(lang):
    out = []
    for l in L:
        if l['lang'] != lang: continue
        toks = [t for s in l['segments'] for t in s if t]
        if toks: out.append((l['folio'], toks))
    return out

def skeleton(lang):
    return [dict(page=l['page'], segments=[[None if w is None else tuple(w) for w in s] for s in l['segments']]) for l in L if l['lang'] == lang]

def folds(lines, k=5):
    fs = sorted(set(f for f, _ in lines)); r = random.Random(3); r.shuffle(fs)
    m = {f: i % k for i, f in enumerate(fs)}
    return [m[f] for f, _ in lines]

def objective(N):
    n = N.sum(); r = N.sum(1, keepdims=True); c = N.sum(0, keepdims=True)
    with np.errstate(divide='ignore', invalid='ignore'):
        t = N*np.log2(N*n/(r*c))
    return np.nansum(t)

def cluster(train, K, sweeps=6, minc=2, seed=0):
    cnt = C.Counter(u for ts in train for u in ts)
    vocab = [u for u, c in cnt.most_common() if c >= minc]
    idx = {u: i for i, u in enumerate(vocab)}; V = len(vocab)
    RARE = K  # extra class for rare/unseen
    cls = np.array([i % K for i in range(V)])
    pairs = C.Counter()
    for ts in train:
        ids = [idx.get(u, -1) for u in ts]
        for a, b in zip(ids, ids[1:]): pairs[(a, b)] += 1
    succ = C.defaultdict(list); pred = C.defaultdict(list)
    for (a, b), v in pairs.items():
        succ[a].append((b, v)); pred[b].append((a, v))
    cl = lambda i: RARE if i < 0 else cls[i]
    N = np.zeros((K+1, K+1))
    for (a, b), v in pairs.items(): N[cl(a), cl(b)] += v
    rng = random.Random(seed)
    for sw in range(sweeps):
        moved = 0; order = list(range(V)); rng.shuffle(order)
        for w in order:
            a = cls[w]
            # remove w
            Rv = np.zeros(K+1); Lv = np.zeros(K+1); self_c = 0
            for b, v in succ[w]:
                if b == w: self_c = v
                else: Rv[cl(b)] += v
            for p, v in pred[w]:
                if p != w: Lv[cl(p)] += v
            N[a, :] -= Rv; N[:, a] -= Lv; N[a, a] -= self_c
            best, bo = a, None
            for b in range(K):
                N[b, :] += Rv; N[:, b] += Lv; N[b, b] += self_c
                o = objective(N)
                if bo is None or o > bo + 1e-9: best, bo = b, o
                N[b, :] -= Rv; N[:, b] -= Lv; N[b, b] -= self_c
            N[best, :] += Rv; N[:, best] += Lv; N[best, best] += self_c
            moved += best != a; cls[w] = best
        if moved < V*0.01: break
    return idx, cls, N

def heldout(lines, fl, K, unit=lambda t: t, sweeps=6):
    tot = n = 0.
    for f in range(5):
        train = [[unit(t) for t in ts] for (_, ts), g in zip(lines, fl) if g != f]
        test = [[unit(t) for t in ts] for (_, ts), g in zip(lines, fl) if g == f]
        idx, cls, N = cluster(train, K, sweeps)
        cl = lambda u: cls[idx[u]] if u in idx else K
        a = 0.5
        P = (N + a)/(N.sum(1, keepdims=True) + a*(K+1))
        # unigram over classes as successors (position>=2 tokens)
        col = N.sum(0) + a; U = col/col.sum()
        for ts in test:
            cs = [cl(u) for u in ts]
            for x, y in zip(cs, cs[1:]):
                tot += math.log2(P[x, y]/U[y]); n += 1
    return tot/n

def shuffled(lines, seed=5):
    r = random.Random(seed); out = []
    for f, ts in lines:
        ts = ts[:]; r.shuffle(ts); out.append((f, ts))
    return out

def gen(family, settings, lang, language):
    sk = skeleton(lang); fit = G.Fit(sk)
    words = G.plaintext(language, 0, 40000)
    lines, _ = G.generate(family, settings, sk, fit, words, 12345)
    folio = [l['folio'] for l in L if l['lang'] == lang]
    return [(fo, [''.join(t) for t in ln['segments'][0] if t is not None]) for fo, ln in zip(folio, lines) if ln['segments'][0] and ln['segments'][0][0] is not None]

def words_layout(lang, language):
    V = vlines(lang); n = sum(len(t) for _, t in V); it = iter(G.plaintext(language, 0, n))
    return [(f, [next(it) for _ in ts]) for f, ts in V]

units = {'token': lambda t: t, 'body': lambda t: t[1:-1] if len(t) >= 3 else '_'+t, 'first+last': lambda t: t[0]+t[-1], 'strip-first': lambda t: t[1:] if len(t) >= 2 else '_'+t}
which = sys.argv[1]
lang = 'B'
if which == 'voynich':
    for lg in 'BA':
        V = vlines(lg); fl = folds(V)
        for un in ['token', 'body', 'strip-first']:
            for K in (10, 30, 60):
                print('Voynich', lg, un, 'K=%d' % K, 'held-out gain %.3f bits/junction' % heldout(V, fl, K, units[un]), flush=True)
        print('Voynich', lg, 'token K=30 within-line shuffled: %.3f' % heldout(shuffled(V), fl, 30), flush=True)
elif which == 'controls':
    for name, fam, st in [('C1 K1 h=6 p=0', 'C1', dict(p=0, h=6, K='K1', eps=0)), ('C1 K2 h=6 p=0', 'C1', dict(p=0, h=6, K='K2', eps=0)),
                          ('C1 K2 h=6 p=0.3', 'C1', dict(p=0.3, h=6, K='K2', eps=0.02)), ('C2a K2 h=6 p=0.3', 'C2a', dict(p=0.3, h=6, K='K2', eps=0.02))]:
        S = gen(fam, st, lang, 'French'); fl = folds(S)
        nt = sum(len(t) for _, t in S); ty = len(set(t for _, ts in S for t in ts))
        for un in ['token', 'body']:
            for K in (30, 60):
                print('French', name, 'tokens', nt, 'types', ty, un, 'K=%d' % K, 'held-out gain %.3f' % heldout(S, fl, K, units[un]), flush=True)
elif which == 'words':
    for language in ['French', 'Latin']:
        S = words_layout(lang, language); fl = folds(S)
        for K in (30, 60):
            print(language, 'words in B layout', 'K=%d' % K, 'held-out gain %.3f' % heldout(S, fl, K), flush=True)
