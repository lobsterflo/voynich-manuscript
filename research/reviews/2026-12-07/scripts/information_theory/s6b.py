"""Second pass: exchange clustering initialised from glyph-feature classes; held-out gain before and after sweeps."""
import os as _os, sys; sys.argv = [sys.argv[0], 'none'] + sys.argv[1:]
exec(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 's6.py')).read().split("which = sys.argv[1]")[0])
import numpy as np

def cluster_init(train, K, init, sweeps=4, minc=2, seed=0):
    cnt = C.Counter(u for ts in train for u in ts)
    vocab = [u for u, c in cnt.most_common() if c >= minc]
    idx = {u: i for i, u in enumerate(vocab)}; V = len(vocab)
    keys = C.Counter()
    for u in vocab: keys[init(u)] += cnt[u]
    top = {k: i for i, (k, _) in enumerate(keys.most_common(K-1))}
    cls = np.array([top.get(init(u), K-1) for u in vocab])
    RARE = K
    pairs = C.Counter()
    for ts in train:
        ids = [idx.get(u, -1) for u in ts]
        for a, b in zip(ids, ids[1:]): pairs[(a, b)] += 1
    succ = C.defaultdict(list); pred = C.defaultdict(list)
    for (a, b), v in pairs.items():
        succ[a].append((b, v)); pred[b].append((a, v))
    def build():
        N = np.zeros((K+1, K+1))
        for (a, b), v in pairs.items(): N[RARE if a < 0 else cls[a], RARE if b < 0 else cls[b]] += v
        return N
    N = build(); snaps = [(idx, cls.copy(), N.copy())]
    rng = random.Random(seed)
    cl = lambda i: RARE if i < 0 else cls[i]
    for sw in range(sweeps):
        order = list(range(V)); rng.shuffle(order)
        for w in order:
            a = cls[w]
            Rv = np.zeros(K+1); Lv = np.zeros(K+1); self_c = 0
            for b, v in succ[w]:
                if b == w: self_c = v
                else: Rv[cl(b)] += v
            for p, v in pred[w]:
                if p != w: Lv[cl(p)] += v
            N[a, :] -= Rv; N[:, a] -= Lv; N[a, a] -= self_c
            best, bo = a, None
            for b in [a] + [x for x in range(K) if x != a]:
                N[b, :] += Rv; N[:, b] += Lv; N[b, b] += self_c
                o = objective(N)
                if bo is None or o > bo + 1e-6: best, bo = b, o
                N[b, :] -= Rv; N[:, b] -= Lv; N[b, b] -= self_c
            N[best, :] += Rv; N[:, best] += Lv; N[best, best] += self_c
            cls[w] = best
        snaps.append((idx, cls.copy(), N.copy()))
    return snaps

def evaluate(test, idx, cls, N, K, a=1.0):
    P = (N + a)/(N.sum(1, keepdims=True) + a*(K+1)); col = N.sum(0) + a; U = col/col.sum()
    tot = n = 0
    for ts in test:
        cs = [cls[idx[u]] if u in idx else K for u in ts]
        for x, y in zip(cs, cs[1:]): tot += math.log2(P[x, y]/U[y]); n += 1
    return tot, n

def run(lines, name, K, init, sweeps=4):
    fl = folds(lines); acc = [[0., 0] for _ in range(sweeps+1)]
    for f in range(5):
        train = [ts for (_, ts), g in zip(lines, fl) if g != f]; test = [ts for (_, ts), g in zip(lines, fl) if g == f]
        for s, (idx, cls, N) in enumerate(cluster_init(train, K, init, sweeps)):
            t, n = evaluate(test, idx, cls, N, K); acc[s][0] += t; acc[s][1] += n
    print(name, 'K=%d' % K, 'held-out gain by sweep (0 = feature init):', ' '.join('%.3f' % (t/n) for t, n in acc), flush=True)

fl_ = lambda t: (t[0], t[-1])
for lg in 'BA':
    V = vlines(lg)
    run(V, 'Voynich %s init=(first,last)' % lg, 40, fl_)
    run(V, 'Voynich %s init=(first two,last)' % lg, 60, lambda t: (t[:2], t[-1]))
    run(shuffled(V), 'Voynich %s within-line shuffled init=(first,last)' % lg, 40, fl_)
S = gen('C1', dict(p=0, h=6, K='K2', eps=0), 'B', 'French')
run(S, 'French C1 K2 h=6 init=(first,last)', 40, fl_)
W = words_layout('B', 'French')
run(W, 'French words init=(first,last)', 40, fl_)
