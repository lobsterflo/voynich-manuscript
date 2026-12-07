#!/usr/bin/env python3
"""Study 2c (checkpoint 28): line-carried state tests M1–M4 from research/line_state/PROTOCOL.md.
Aggregate output only; never emits tokens, types or text. Flo's Lobster."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/signature'))
import argparse, collections as C, hashlib, importlib.util, json, math, platform, random
import numpy as np
import battery as B
_spec = importlib.util.spec_from_file_location('diagnostics_run', ROOT / 'research/diagnostics/run.py')
D = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(D)

SEED, REPS, BOOTS = 28061408, 19, 2000
INPUTS = ['research/results/H_records.jsonl', 'research/old_french/analysis/resume_state/voynich_segments.pkl.gz',
          'research/metadata_audit/faces.csv', 'research/signature/battery.py', 'research/diagnostics/run.py',
          'research/line_state/PROTOCOL.md']


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def ci(x):
    return np.quantile(np.asarray(x), [.025, .975], method='inverted_cdf').tolist()


def draws(groups, rng_seed=SEED):
    gs = sorted(groups)
    idx = np.random.Generator(np.random.PCG64(rng_seed)).integers(len(gs), size=(BOOTS, len(gs)))
    return [[gs[j] for j in row] for row in idx]


# ------------------------------------------------------------------ M1

def windows(text, k):
    """(fold, group, last(t[i-k]), first(t[i-k]), last(t[i-1]), first(t[i])) inside segments."""
    out = []
    for l in text:
        for s in l['segments']:
            for i in range(k, len(s)):
                w = s[i - k:i + 1]
                if all(t is not None for t in w):
                    out.append((l['fold'], l['group'], w[0][-1], w[0][0], w[-2][-1], w[-1][0]))
    return out


def m1_gain(ev, use):  # use: 2 -> last(t[i-k]), 3 -> first(t[i-k])
    per = C.defaultdict(lambda: [0, 0.])
    for f in range(5):
        u, c1, c2 = C.Counter(), C.defaultdict(C.Counter), C.defaultdict(C.Counter)
        for e in ev:
            if e[0] != f:
                u[e[5]] += 1; c1[e[4]][e[5]] += 1; c2[(e[use], e[4])][e[5]] += 1
        N, V = sum(u.values()), len(u) + 1
        n1 = {k: sum(v.values()) for k, v in c1.items()}
        n2 = {k: sum(v.values()) for k, v in c2.items()}
        for e in ev:
            if e[0] != f:
                continue
            y = e[5]
            p = (u.get(y, 0) + .1) / (N + .1 * V)
            q1 = (c1[e[4]].get(y, 0) + 20 * p) / (n1[e[4]] + 20) if n1.get(e[4]) else p
            key = (e[use], e[4])
            q2 = (c2[key].get(y, 0) + 20 * q1) / (n2[key] + 20) if n2.get(key) else q1
            per[e[1]][0] += 1; per[e[1]][1] += math.log2(q2 / q1)
    n = sum(v[0] for v in per.values())
    return sum(v[1] for v in per.values()) / n, {g: tuple(v) for g, v in per.items()}


def conditional_permute(ev, rng):
    strata = C.defaultdict(list)
    for i, e in enumerate(ev):
        strata[(e[0], e[4])].append(i)
    out = list(ev)
    for key in sorted(strata):
        ids = strata[key]
        vals = [(ev[i][2], ev[i][3]) for i in ids]
        rng.shuffle(vals)
        for i, (a, b) in zip(ids, vals):
            e = ev[i]; out[i] = (e[0], e[1], a, b, e[4], e[5])
    return out


def m1(text):
    res = {}
    for k in (2, 3):
        ev = windows(text, k)
        for name, use in (('last', 2), ('first', 3)):
            real, per = m1_gain(ev, use)
            nulls, per_null = [], C.Counter()
            for r in range(REPS):
                g, pn = m1_gain(conditional_permute(ev, random.Random(SEED + r)), use)
                nulls.append(g)
                for gg, v in pn.items():
                    per_null[gg] += v[1] / REPS
            diffs = [sum(per[g][1] - per_null[g] for g in pick) / sum(per[g][0] for g in pick) for pick in draws(per)]
            res[f'k{k}_{name}'] = dict(events=len(ev), real=real, null_mean=float(np.mean(nulls)),
                                       excess=real - float(np.mean(nulls)), excess_ci95=ci(diffs))
    lo, hi = res['k2_last']['excess_ci95']
    res['memory_present'] = res['k2_last']['excess'] > 0 and lo > 0
    return res


# ------------------------------------------------------------------ M2

def comp_counter(tokens):
    return C.Counter(c for t in tokens for c in t)


def parts_by_page(text):
    pages = C.defaultdict(list)
    for l in text:
        s = D.flat(l)
        if len(s) < 8:
            continue
        early = [t for t in s[1:4] if t is not None]
        late = [t for t in s[5:len(s) - 1] if t is not None]
        if early and late:
            pages[l['page']].append((l['group'], comp_counter(early), comp_counter(late)))
    return pages


def cohesion(pages):
    per = {'page': C.defaultdict(lambda: [0, 0.]), 'neighbour': C.defaultdict(lambda: [0, 0.])}
    for lines in pages.values():
        if len(lines) < 2:
            continue
        for i, (g, e, t) in enumerate(lines):
            within = B.jsd(e, t)
            others = [B.jsd(e, lines[j][2]) for j in range(len(lines)) if j != i]
            per['page'][g][0] += 1; per['page'][g][1] += float(np.mean(others)) - within
            nb = [B.jsd(e, lines[j][2]) for j in (i - 1, i + 1) if 0 <= j < len(lines)]
            per['neighbour'][g][0] += 1; per['neighbour'][g][1] += float(np.mean(nb)) - within
    return per


def m2(text):
    pages = parts_by_page(text)
    real = cohesion(pages)
    null = {k: C.Counter() for k in real}
    null_means = {k: [] for k in real}
    for r in range(REPS):
        rng = random.Random(SEED + 100 + r)
        perm = {}
        for page in sorted(pages):
            lines = pages[page]
            lates = [x[2] for x in lines]
            rng.shuffle(lates)
            perm[page] = [(g, e, t) for (g, e, _), t in zip(lines, lates)]
        nr = cohesion(perm)
        for k in nr:
            n = sum(v[0] for v in nr[k].values())
            null_means[k].append(sum(v[1] for v in nr[k].values()) / n)
            for g, v in nr[k].items():
                null[k][g] += v[1] / REPS
    out = dict(lines=sum(v[0] for v in real['page'].values()))
    for k in real:
        n = sum(v[0] for v in real[k].values())
        val = sum(v[1] for v in real[k].values()) / n
        diffs = [sum(real[k][g][1] - null[k][g] for g in pick) / sum(real[k][g][0] for g in pick) for pick in draws(real[k])]
        out[k] = dict(cohesion=val, null_mean=float(np.mean(null_means[k])), excess=val - float(np.mean(null_means[k])),
                      excess_ci95=ci(diffs))
    lo, hi = out['neighbour']['excess_ci95']
    out['line_cohesion_present'] = out['neighbour']['excess'] > 0 and lo > 0
    return out


# ------------------------------------------------------------------ M3

def horizontal(text, by_type=False):
    per = {d: C.defaultdict(lambda: [0, 0., 0]) for d in range(1, 6)}
    types = C.Counter()
    for l in text:
        s = D.flat(l)
        for d in per:
            for a, b in zip(s, s[d:]):
                if a is not None and b is not None:
                    z = per[d][l['group']]
                    z[0] += 1; z[1] += D.similarity(a, b); z[2] += a == b
                    if by_type and d == 2 and a == b:
                        types[a] += 1
    return per, types


def m3(text):
    real, real_types = horizontal(text, by_type=True)
    null = {d: C.defaultdict(lambda: [0., 0.]) for d in real}
    null_types = C.Counter()
    for r in range(REPS):
        nr, nt = horizontal(D.shuffle_lines(text, random.Random(SEED + 200 + r)), by_type=True)
        for d in nr:
            for g, v in nr[d].items():
                null[d][g][0] += v[1] / REPS; null[d][g][1] += v[2] / REPS
        for t, n in nt.items():
            null_types[t] += n / REPS
    out = {}
    picks = draws(real[1])
    for d in real:
        R, N = real[d], null[d]
        tot = lambda f: sum(f(g) for g in R)
        sim_ratio = tot(lambda g: R[g][1]) / tot(lambda g: N[g][0])
        id_ratio = tot(lambda g: R[g][2]) / tot(lambda g: N[g][1])
        sr = [sum(R[g][1] for g in p) / sum(N[g][0] for g in p) for p in picks]
        ir = [sum(R[g][2] for g in p) / max(sum(N[g][1] for g in p), 1e-12) for p in picks]
        n = tot(lambda g: R[g][0])
        out[str(d)] = dict(pairs=n, similarity=tot(lambda g: R[g][1]) / n, identity=tot(lambda g: R[g][2]) / n,
                      similarity_ratio=sim_ratio, similarity_ratio_ci95=ci(sr), identity_ratio=id_ratio, identity_ratio_ci95=ci(ir))
    excess = {t: real_types[t] - null_types.get(t, 0.) for t in real_types}
    pos = sorted((v for v in excess.values() if v > 0), reverse=True)
    total = sum(excess.values())
    out['d2_identity_excess_pairs'] = total
    out['d2_top10_share_of_excess'] = (sum(pos[:10]) / total) if total > 0 else None
    out['distance2_peak_confirmed'] = out['2']['identity_ratio_ci95'][0] > 1 and out['2']['identity_ratio_ci95'][0] > out['1']['identity_ratio_ci95'][1]
    return out


# ------------------------------------------------------------------ M4

def run_class(t, ch):
    best = cur = 0
    for c in t:
        cur = cur + 1 if c == ch else 0
        best = max(best, cur)
    return min(best, 4)


def edge_jsd(text, ch):
    ini, fin, mid = C.Counter(), C.Counter(), C.Counter()
    for l in text:
        s = D.flat(l)
        for i, t in enumerate(s):
            if t is None:
                continue
            if i == 0:
                ini[run_class(t, ch)] += 1
            elif i == len(s) - 1:
                fin[run_class(t, ch)] += 1
            else:
                mid[run_class(t, ch)] += 1
    return B.jsd(ini, mid), B.jsd(fin, mid)


def m4(text):
    out = {}
    for ch in 'ie':
        toks = B.tokens(text)
        dist = C.Counter(run_class(t, ch) for t in toks)
        nz = {k: dist[k] for k in range(1, 5)}
        ratios = {f'{k + 1}/{k}': (nz[k + 1] / nz[k] if nz[k] else None) for k in range(1, 4)}
        f = lambda t, ch=ch: run_class(t, ch)
        real, _ = D.gain(D.events(text, 'within'), f, f)
        null = float(np.mean([D.gain(D.events(D.shuffle_segments(text, random.Random(SEED + 300 + r)), 'within'), f, f)[0]
                              for r in range(REPS)]))
        js = edge_jsd(text, ch)
        nj = [edge_jsd(D.shuffle_lines(text, random.Random(SEED + 400 + r)), ch) for r in range(REPS)]
        out[ch] = dict(tokens=len(toks), class_counts={str(k): dist[k] for k in range(5)}, successive_ratios=ratios,
                       prev_dependence=dict(real=real, null_mean=null, excess=real - null),
                       line_start_jsd=dict(real=js[0], null_mean=float(np.mean([x[0] for x in nj])),
                                           excess=js[0] - float(np.mean([x[0] for x in nj]))),
                       line_end_jsd=dict(real=js[1], null_mean=float(np.mean([x[1] for x in nj])),
                                         excess=js[1] - float(np.mean([x[1] for x in nj]))))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, default=HERE / 'results.json')
    args = ap.parse_args()
    before = {p: sha(ROOT / p) for p in INPUTS}
    out = dict(authorship="Flo's Lobster", date='2026-12-07', study='Study 2c / checkpoint 28',
               protocol_sha256=before['research/line_state/PROTOCOL.md'], input_sha256=before, script_sha256=sha(__file__),
               seed=SEED, reps=REPS, bootstrap_draws=BOOTS,
               environment=dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform()),
               M1={}, M2={}, M3={}, M4={})
    for mode in ['eva', 'coalesced']:
        sk = B.skeletons(mode)
        out['M1'][mode] = {s: m1(sk[s]) for s in 'AB'}
        out['M2'][mode] = {s: m2(sk[s]) for s in 'AB'}
        out['M3'][mode] = {s: m3(sk[s]) for s in 'AB'}
        if mode == 'eva':
            out['M4'] = {s: m4(sk[s]) for s in 'AB'}
        print(mode, 'complete', flush=True)
    assert {p: sha(ROOT / p) for p in INPUTS} == before
    args.output.write_text(json.dumps(out, sort_keys=True, indent=2) + '\n')


if __name__ == '__main__':
    main()
