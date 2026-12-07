#!/usr/bin/env python3
"""Round 1 direct tests D1-D4 (checkpoint 38), implementing PROTOCOL.md in this directory.
Unsealed folios only; H basic EVA primary, H coalesced and ZL 3b as sensitivities. Writes
results.json (component names, counts and statistics only). Flo's Lobster

  uv run python -B research/program/rounds/01/direct_tests/run.py --raw-dir ~/.cache/voynich-transliterations"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / 'research/signature'))
import argparse, collections as C, hashlib, importlib.util, itertools, json, math, platform, random
import numpy as np
import battery as B


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


S = _load('line_state_run', 'research/line_state/run.py')
T = _load('study_t_run', 'research/transliteration/run.py')
SEAL = _load('program_seal', 'research/program/seal.py')
SEED, REPS, BOOTS = 38061408, 19, 2000
MAIN_ROWS = {'A': 150, 'B': 300}


# ------------------------------------------------------------------ text helpers

def unsealed(sk, sealed):
    return {s: [l for l in sk[s] if not SEAL.is_sealed(l['group'], sealed)] for s in 'AB'}


def roles(line):
    """(position of line-initial slot, position of line-final slot) as (segment, index), or None."""
    segs = [i for i, s in enumerate(line['segments']) if s]
    if not segs:
        return None, None
    a, b = segs[0], segs[-1]
    return (a, 0) if line['segments'][a][0] is not None else None, \
           (b, len(line['segments'][b]) - 1) if line['segments'][b][-1] is not None else None


def junctions(text):
    return [(l['fold'], l['group'], a, b) for l in text for s in l['segments'] for a, b in zip(s, s[1:])
            if a is not None and b is not None]


def shuffled(text, rng):
    out = []
    for l in text:
        segs = []
        for s in l['segments']:
            vals = [t for t in s if t is not None]
            rng.shuffle(vals)
            it = iter(vals)
            segs.append([None if t is None else next(it) for t in s])
        out.append(dict(l, segments=segs))
    return out


def role_tokens(text):
    """Line-final, line-initial and interior certain tokens, with fold."""
    fin, ini, inner = [], [], []
    for l in text:
        i0, i1 = roles(l)
        for si, s in enumerate(l['segments']):
            for ti, t in enumerate(s):
                if t is None:
                    continue
                if (si, ti) == i0:
                    ini.append((l['fold'], t))
                if (si, ti) == i1:
                    fin.append((l['fold'], t))
                if (si, ti) not in (i0, i1):
                    inner.append((l['fold'], l['group'], t))
    return fin, ini, inner


def jsd(p, q):
    m = (p + q) / 2
    with np.errstate(divide='ignore', invalid='ignore'):
        a = np.where(p > 0, p * np.log2(p / m), 0.).sum(-1)
        b = np.where(q > 0, q * np.log2(q / m), 0.).sum(-1)
    return 0.5 * a + 0.5 * b


def ci(x):
    return [float(v) for v in np.quantile(np.asarray(x, float), [.025, .975], method='inverted_cdf')]


# ------------------------------------------------------------------ D1

def table(junc):
    N = C.defaultdict(C.Counter)
    for _, _, a, b in junc:
        N[a[-1]][b[0]] += 1
    return N


def marginal(N):
    m = C.Counter()
    for row in N.values():
        m.update(row)
    n = sum(m.values())
    return {f: c / n for f, c in m.items()}


def d1a(N, P, rows, cols5):
    shares, weights, avoid = [], [], 0
    for j in rows:
        n = sum(N[j].values())
        pj = {f: N[j][f] / n for f in P}
        r = {f: pj[f] / P[f] for f in P}
        E = sum(pj[f] - P[f] for f in P if r[f] > 1)
        shares.append(sum(pj[f] - P[f] for f in P if r[f] >= 2) / E if E > 0 else 0.)
        weights.append(n)
        avoid += any(r[f] <= 0.2 for f in cols5)
    return dict(mean_share_on_r_ge_2=float(np.average(shares, weights=weights)) if rows else None,
                rows_with_avoided_cell=avoid, main_rows=len(rows))


def lifts(N, P, rows, cols):
    out = {}
    for j in rows:
        n = sum(N[j].values())
        for f in cols:
            out[(j, f)] = (N[j][f] / n) / P[f]
    return out


def d1b_search(W, w, rng=None):
    """Best cyclic-shift fit over all cyclic orders (first column fixed). W: rows x K, rows sum to 1."""
    K = W.shape[1]
    if rng is not None:
        W = np.array([row[rng.permutation(K)] for row in W])
    orders = np.array([[0] + list(p) for p in itertools.permutations(range(1, K))])   # O x K
    R = W[:, orders].transpose(1, 0, 2)                                               # O x n x K
    sh = np.stack([np.roll(R, -s, axis=2) for s in range(K)], axis=2)                 # O x n x K(shift) x K
    q = R[:, int(np.argmax(w)), :]                                                    # O x K
    wn = w / w.sum()
    for _ in range(5):
        d = jsd(sh, q[:, None, None, :])                                              # O x n x K
        best = d.argmin(axis=2)
        aligned = np.take_along_axis(sh, best[:, :, None, None], axis=2)[:, :, 0, :]   # O x n x K
        q = (aligned * wn[None, :, None]).sum(axis=1)
    d = jsd(sh, q[:, None, None, :]).min(axis=2)
    fit = (d * wn[None, :]).sum(axis=1)
    o = int(np.argmin(fit))
    return float(fit[o]), q[o]


def d1b(N, rows, K, P, line_initial, seed):
    top = sorted(P, key=lambda f: (-P[f], f))[:K]
    W = np.array([[N[j][f] for f in top] for j in rows], float)
    w = W.sum(axis=1)
    keep = w > 0
    W, w = W[keep] / w[keep, None], w[keep]
    real, q = d1b_search(W, w)
    rng = np.random.Generator(np.random.PCG64(seed))
    null = [d1b_search(W, w, rng)[0] for _ in range(200)]
    li = np.array([line_initial.get(f, 0) for f in top], float)
    li = li / li.sum() if li.sum() else li
    li_jsd = float(min(jsd(np.roll(li, -s), q) for s in range(K))) if li.sum() else None
    row_jsd = [float(min(jsd(np.roll(W[i], -s), q) for s in range(K))) for i in range(len(W))]
    return dict(columns=top, rows=int(len(W)), best_fit=real, null_p05=float(np.quantile(null, .05, method='inverted_cdf')),
                null_median=float(np.median(null)), beats_null=bool(real < np.quantile(null, .05, method='inverted_cdf')),
                line_initial_jsd=li_jsd, row_jsd_median=float(np.median(row_jsd)))


def top_cells(N, P, rows):
    out = {}
    for j in rows:
        n = sum(N[j].values())
        ex = {f: N[j][f] / n - P[f] for f in P}
        E = sum(v for v in ex.values() if v > 0)
        f = max(ex, key=lambda k: (ex[k], k))
        out[j] = (f, ex[f] / E if E > 0 else 0., n)
    return out


def row_excess(text, junc, stratum, rows):
    """Shuffle-corrected KL per row with folio-group bootstrap intervals."""
    groups = sorted({g for _, g, _, _ in junc}, key=str)
    gi = {g: i for i, g in enumerate(groups)}
    J = sorted({a[-1] for _, _, a, _ in junc}); F = sorted({b[0] for _, _, _, b in junc})
    ji, fi = {j: i for i, j in enumerate(J)}, {f: i for i, f in enumerate(F)}
    real = np.zeros((len(groups), len(J), len(F)))
    for _, g, a, b in junc:
        real[gi[g], ji[a[-1]], fi[b[0]]] += 1
    shuf = np.zeros_like(real)
    for r in range(REPS):
        for _, g, a, b in junctions(shuffled(text, random.Random(SEED + 1000 * (stratum == 'B') + r))):
            if a[-1] in ji and b[0] in fi:
                shuf[gi[g], ji[a[-1]], fi[b[0]]] += 1 / REPS

    def kl(Tab):   # ... x J x F -> ... x J
        with np.errstate(divide='ignore', invalid='ignore'):
            p = Tab / Tab.sum(-1, keepdims=True)
            m = Tab.sum(-2, keepdims=True) / Tab.sum((-2, -1), keepdims=True)
            return np.where(Tab > 0, p * np.log2(p / m), 0.).sum(-1)

    point = kl(real.sum(0)) - kl(shuf.sum(0))
    idx = np.random.Generator(np.random.PCG64(SEED + 7)).integers(len(groups), size=(BOOTS, len(groups)))
    cnt = np.zeros((BOOTS, len(groups)))
    for b in range(BOOTS):
        np.add.at(cnt[b], idx[b], 1)
    boot = kl(np.tensordot(cnt, real, axes=1)) - kl(np.tensordot(cnt, shuf, axes=1))      # BOOTS x J
    lo, hi = np.quantile(boot, [.025, .975], axis=0, method='inverted_cdf')
    n = real.sum((0, 2))
    return {j: dict(events=int(n[ji[j]]), excess_kl=float(point[ji[j]]), ci95=[float(lo[ji[j]]), float(hi[ji[j]])],
                    flat=bool(lo[ji[j]] <= 0 <= hi[ji[j]])) for j in J if n[ji[j]] >= 100 or j in rows}


# ------------------------------------------------------------------ D2

def windows(text):
    out = []
    for l in text:
        for s in l['segments']:
            for i in range(2, len(s)):
                w = s[i - 2:i + 1]
                if all(t is not None for t in w):
                    out.append((l['fold'], l['group'], w[0][-1], w[1][0], w[1][-1], w[2][0]))
    return out


def excess(ev, use, seed):
    if not ev:
        return None, {}, {}
    real, per = S.m1_gain(ev, use)
    nulls, per_null = [], C.Counter()
    for r in range(REPS):
        g, pn = S.m1_gain(S.conditional_permute(ev, random.Random(seed + r)), use)
        nulls.append(g)
        for gg, v in pn.items():
            per_null[gg] += v[1] / REPS
    return real - float(np.mean(nulls)), per, per_null


def d2(text, neutral, seed):
    ev = windows(text)
    evN, evR = [e for e in ev if e[4] in neutral], [e for e in ev if e[4] not in neutral]
    out = dict(events_neutral=len(evN), events_linking=len(evR))
    groups = sorted({e[1] for e in ev}, key=str)
    draws = np.random.Generator(np.random.PCG64(seed)).integers(len(groups), size=(BOOTS, len(groups)))
    for name, use in (('last_t-2', 2), ('first_t-1', 3)):
        xN, pN, nN = excess(evN, use, seed + 10)
        xR, pR, nR = excess(evR, use, seed + 40)
        diffs = []
        for row in draws:
            gs = [groups[i] for i in row]
            def ex(per, pn):
                n = sum(per.get(g, (0, 0))[0] for g in gs)
                return sum(per.get(g, (0, 0.))[1] - pn.get(g, 0.) for g in gs) / n if n else 0.
            diffs.append(ex(pN, nN) - ex(pR, nR))
        out[name] = dict(excess_after_neutral=xN, excess_after_linking=xR, difference=(xN - xR) if xN is not None else None,
                         difference_ci95=ci(diffs))
    return out


# ------------------------------------------------------------------ D3, D4

def collapsed(t):
    out = []
    for c in t:
        if out and c == out[-1] and c in ('e', 'i'):
            continue
        out.append(c)
    return len(out)


def d3(text):
    per = C.defaultdict(lambda: np.zeros(6))   # final n, sum, sum_collapsed; inner n, sum, sum_collapsed
    for l in text:
        if sum(t is not None for s in l['segments'] for t in s) < 4:
            continue
        i0, i1 = roles(l)
        for si, s in enumerate(l['segments']):
            for ti, t in enumerate(s):
                if t is None or (si, ti) == i0:
                    continue
                k = 0 if (si, ti) == i1 else 3
                per[l['group']][k:k + 3] += (1, len(t), collapsed(t))
    groups = sorted(per, key=str)
    M = np.array([per[g] for g in groups])

    def stat(v):
        return (v[1] / v[0] - v[4] / v[3], v[2] / v[0] - v[5] / v[3])
    point = stat(M.sum(0))
    idx = np.random.Generator(np.random.PCG64(SEED + 3)).integers(len(groups), size=(BOOTS, len(groups)))
    boots = np.array([stat(M[row].sum(0)) for row in idx])
    tot = M.sum(0)
    return dict(lines_tokens=dict(final=int(tot[0]), interior=int(tot[3])), mean_final=float(tot[1] / tot[0]),
                mean_interior=float(tot[4] / tot[3]), difference=float(point[0]), difference_ci95=ci(boots[:, 0]),
                difference_collapsed=float(point[1]), difference_collapsed_ci95=ci(boots[:, 1]))


def d4(text):
    fin, ini, inner = role_tokens(text)
    inv = sorted({c for l in text for s in l['segments'] for t in s if t for c in (t[0], t[-1])})
    scores = {}
    for f in range(5):
        cF = C.Counter(t[-1] for fo, t in fin if fo != f); cIl = C.Counter(t[-1] for fo, _, t in inner if fo != f)
        cI = C.Counter(t[0] for fo, t in ini if fo != f); cIf = C.Counter(t[0] for fo, _, t in inner if fo != f)
        p = lambda c, x: (c[x] + .5) / (sum(c.values()) + .5 * len(inv))
        scores[f] = ({j: math.log(p(cF, j) / p(cIl, j)) for j in inv}, {x: math.log(p(cI, x) / p(cIf, x)) for x in inv})

    def stats(junc):
        acc = C.defaultdict(lambda: np.zeros(6))
        for fo, g, a, b in junc:
            x, y = scores[fo][0][a[-1]], scores[fo][1][b[0]]
            acc[g] += (1, x, y, x * x, y * y, x * y)
        return acc

    def corr(v):
        n, sx, sy, sxx, syy, sxy = v
        return (sxy / n - sx * sy / n ** 2) / math.sqrt((sxx / n - (sx / n) ** 2) * (syy / n - (sy / n) ** 2))
    real = stats(junctions(text))
    shuf = [stats(junctions(shuffled(text, random.Random(SEED + 5000 + r)))) for r in range(REPS)]
    groups = sorted(real, key=str)
    point = corr(sum(real.values())) - float(np.mean([corr(sum(s.values())) for s in shuf]))
    idx = np.random.Generator(np.random.PCG64(SEED + 4)).integers(len(groups), size=(BOOTS, len(groups)))
    R = np.array([real[g] for g in groups]); Sh = [np.array([s.get(g, np.zeros(6)) for g in groups]) for s in shuf]
    boots = [corr(R[row].sum(0)) - float(np.mean([corr(x[row].sum(0)) for x in Sh])) for row in idx]
    return dict(corrected_correlation=point, ci95=ci(boots))


# ------------------------------------------------------------------ main computation

def analyse(text, s):
    junc = junctions(text)
    N = table(junc); P = marginal(N)
    rows = sorted(j for j in N if sum(N[j].values()) >= MAIN_ROWS[s])
    cols = sorted(f for f in P if P[f] >= .02); cols5 = [f for f in cols if P[f] >= .05]
    fin, ini, inner = role_tokens(text)
    li = C.Counter(t[0] for _, t in ini)
    rx = row_excess(text, junc, s, rows)
    flat_main = sorted(j for j in rows if rx[j]['flat'])
    assessed = {j: v['events'] for j, v in rx.items() if v['events'] >= 100}
    flat_assessed = [j for j, v in rx.items() if v['events'] >= 100 and v['flat']]
    cF = C.Counter(t[-1] for _, t in fin); cIl = C.Counter(t[-1] for _, _, t in inner)
    nF, nI = sum(cF.values()), sum(cIl.values())
    likeness = {j: (cF[j] / nF) / (cIl[j] / nI) for j in cIl if cIl[j] > 0}
    neutral_rank = sorted(rows, key=lambda j: (-likeness.get(j, 0), j))
    out = dict(junction_events=len(junc), main_rows=rows, main_columns=cols,
               d1a=d1a(N, P, rows, cols5), lifts={f'{j}>{f}': v for (j, f), v in lifts(N, P, rows, cols).items()},
               d1b={str(K): d1b(N, rows, K, P, li, SEED + 100 * K + (s == 'B')) for K in (6, 7)},
               d1c={j: dict(top=f, share=sh, events=n) for j, (f, sh, n) in top_cells(N, P, rows).items()},
               d1d=dict(rows=rx, flat_main_rows=flat_main,
                        flat_rows_by_linefinal_rank={j: neutral_rank.index(j) + 1 for j in flat_main}),
               neutral_rank=neutral_rank[:5],
               d2={str(k): d2(text, set(neutral_rank[:k]), SEED + 200 + 10 * k + (s == 'B')) for k in (1, 2, 3)},
               d3=d3(text))
    d4r = d4(text)
    d4r['zero_coupling_share'] = sum(assessed[j] for j in flat_assessed) / len(junc)
    d4r['unassessed_share'] = 1 - sum(assessed.values()) / len(junc)
    out['d4'] = d4r
    return out


def verdicts(res):
    out = {}
    for layer, r in res.items():
        A, Bs = r['A'], r['B']
        a = Bs['d1a']
        cl1 = a['mean_share_on_r_ge_2'] > 0.5
        cl2 = a['rows_with_avoided_cell'] < a['main_rows'] / 2
        both = sorted(set(A['main_rows']) & set(Bs['main_rows']))
        lowA = [k for k, v in A['lifts'].items() if v <= 0.2 and k.split('>')[0] in both and k in Bs['lifts']]
        cl3 = (sum(Bs['lifts'][k] <= 0.5 for k in lowA) < 2 * len(lowA) / 3) if lowA else None
        same = sum(A['d1c'][j]['top'] == Bs['d1c'][j]['top'] for j in both)
        w = [Bs['d1c'][j]['events'] for j in Bs['main_rows']]
        share = float(np.average([Bs['d1c'][j]['share'] for j in Bs['main_rows']], weights=w))
        out[layer] = {
            'I1-2 (D1a)': dict(killed=bool(cl1 or cl2 or bool(cl3)), clause1=cl1, clause2=cl2, clause3=cl3, a_low_cells=len(lowA)),
            'I4-2 (D1b, K=7)': dict(killed=not Bs['d1b']['7']['beats_null']),
            'I2-1 (D1b, K=6)': dict(killed=not Bs['d1b']['6']['beats_null']),
            'I4-1 (D1c)': dict(killed=bool(share < 0.7 or (both and same < 2 * len(both) / 3)), mean_top_share=share,
                               same_top_in_A_and_B=f'{same}/{len(both)}'),
            'K1-1 (D2)': dict(killed=bool(Bs['d2']['2']['last_t-2']['difference'] is None or Bs['d2']['2']['last_t-2']['difference'] <= 0
                                          or Bs['d2']['2']['last_t-2']['difference_ci95'][0] <= 0)),
            'K2-1 cut rule (D3)': dict(removed=bool(Bs['d3']['difference'] >= 0)),
            'K1-2 family (D4)': dict(killed=bool(Bs['d4']['corrected_correlation'] <= 0 or Bs['d4']['zero_coupling_share'] < 0.15)),
        }
    return out


def compute(raw_dir):
    sealed = SEAL.sealed_groups()
    zl, _ = T.skeletons(T.zl_records(raw_dir / T.FETCH.NAME, 'primary'))
    full = {'H': B.skeletons('eva'), 'H_coalesced': B.skeletons('coalesced'), 'ZL': zl}
    layers = {k: unsealed(v, sealed) for k, v in full.items()}
    res = {k: {s: analyse(v[s], s) for s in 'AB'} for k, v in layers.items()}
    kept = {k: {s: dict(lines=len(v[s]), removed_sealed=len(full[k][s]) - len(v[s]),
                        tokens=B.certain_count(v[s])) for s in 'AB'} for k, v in layers.items()}
    return dict(authorship="Flo's Lobster", study='Round 1 direct tests / checkpoint 38',
                protocol_sha256=hashlib.sha256((HERE / 'PROTOCOL.md').read_bytes()).hexdigest(),
                sealed_sha256=SEAL.SHA256, environment=dict(python=platform.python_version(), numpy=np.__version__),
                data=kept, results=res, verdicts=verdicts(res))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw-dir', type=Path, required=True)
    res = compute(ap.parse_args().raw_dir.expanduser().resolve())
    (HERE / 'results.json').write_text(json.dumps(res, sort_keys=True, indent=1) + '\n')
    print(json.dumps(res['verdicts'], indent=1))


if __name__ == '__main__':
    main()
