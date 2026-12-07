#!/usr/bin/env python3
"""Study 3 scoring: the fit set and the 19 held-out components H1-H12 of
research/simulation/PROTOCOL.md, computed with the earlier studies' code (unchanged) and
REPS = 5 null replicates. Applied identically to Voynich skeleton texts and simulated texts.
Flo's Lobster"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/signature'))
import collections as C, importlib.util, random
import numpy as np
import battery as B


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


D = _load('diagnostics_run', 'research/diagnostics/run.py')
S = _load('line_state_run', 'research/line_state/run.py')
LS = _load('letter_stream_run', 'research/letter_stream/run.py')
REPS = 5
COMPONENTS = ['H1_edge', 'H2_order', 'H3_start', 'H3_end', 'H4_repeat', 'H4_near', 'H5_crossline', 'H6_position',
              'H7_into_last', 'H8_memory', 'H9_cohesion', 'H10_d1', 'H10_d2', 'H10_d3', 'H10_d4',
              'H11_fwd', 'H11_bwd', 'H12_both', 'H12_left']
FIT = ['h1', 'h2_within', 'len_mean', 'len_sd', 'type_token', 'hapax_share', 'top10_share', 'top100_share']


def safe(f):
    try:
        v = f()
        return None if v is None or (isinstance(v, float) and v != v) else float(v)
    except (ZeroDivisionError, ValueError, KeyError, IndexError):
        return None


def windows_mediated(text):
    out = []
    for l in text:
        for s in l['segments']:
            for i in range(2, len(s)):
                w = s[i - 2:i + 1]
                if all(t is not None for t in w):
                    out.append((l['fold'], l['group'], w[0][-1], w[0][0], (w[1][0], ''.join(w[1][1:-1]), w[1][-1]), w[2][0]))
    return out


def heldout(text, seed):
    out = {}
    out['H1_edge'] = safe(lambda: B.edge_gain(text)[0])

    def order():
        real = B.bigram_gain(text)[0]
        return real - np.mean([B.bigram_gain(D.shuffle_segments(text, random.Random(seed + r)))[0] for r in range(REPS)])
    out['H2_order'] = safe(order)
    ls = B.line_statistics(text)['all']
    out['H3_start'], out['H3_end'] = safe(lambda: ls['line_start_jsd']), safe(lambda: ls['line_end_jsd'])
    try:
        r, _ = B.repeat_statistics(text, shuffles=REPS, seed=seed + 10)
        out['H4_repeat'], out['H4_near'] = safe(lambda: r['adjacent_repeat_ratio']), safe(lambda: r['near_repeat_ratio'])
    except ZeroDivisionError:
        out['H4_repeat'] = out['H4_near'] = None

    def crossline():
        ev = D.events(text, 'cross_line')
        return D.gain(ev)[0] - np.mean([D.gain(D.permute_prev(ev, random.Random(seed + 100 + r)))[0] for r in range(REPS)])
    out['H5_crossline'] = safe(crossline)

    def position():
        s, _, _ = D.position_jsd(text)
        nulls = [D.position_jsd(D.shuffle_lines(text, random.Random(seed + 300 + r)))[0] for r in range(REPS)]
        return max(s[p] - np.mean([n[p] for n in nulls]) for p in range(2, 7))
    out['H6_position'] = safe(position)

    def into_last():
        ev = D.events(text, 'within')
        sh = [D.events(D.shuffle_segments(text, random.Random(seed + 200 + r)), 'within') for r in range(REPS)]
        best = []
        for a in ('first', 'body', 'last'):
            xf, yf = (lambda t, a=a: D.parts(t)[a]), (lambda t: D.parts(t)['last'])
            best.append(D.gain(ev, xf, yf)[0] - np.mean([D.gain(e, xf, yf)[0] for e in sh]))
        return max(best)
    out['H7_into_last'] = safe(into_last)

    def memory():
        ev = windows_mediated(text)
        real, _ = S.m1_gain(ev, 3)
        return real - np.mean([S.m1_gain(S.conditional_permute(ev, random.Random(seed + 500 + r)), 3)[0] for r in range(REPS)])
    out['H8_memory'] = safe(memory)

    def cohesion():
        pages = S.parts_by_page(text)
        coh = lambda pg: (lambda c: sum(v[1] for v in c['neighbour'].values()) / sum(v[0] for v in c['neighbour'].values()))(S.cohesion(pg))
        nulls = []
        for r in range(REPS):
            rng = random.Random(seed + 600 + r)
            perm = {}
            for page in sorted(pages):
                lates = [x[2] for x in pages[page]]
                rng.shuffle(lates)
                perm[page] = [(g, e, t) for (g, e, _), t in zip(pages[page], lates)]
            nulls.append(coh(perm))
        return coh(pages) - np.mean(nulls)
    out['H9_cohesion'] = safe(cohesion)

    try:
        real, _ = S.horizontal(text)
        nulls = [S.horizontal(D.shuffle_lines(text, random.Random(seed + 700 + r)))[0] for r in range(REPS)]
        for d in range(1, 5):
            obs = sum(v[1] for v in real[d].values())
            exp = np.mean([sum(v[1] for v in n[d].values()) for n in nulls])
            out[f'H10_d{d}'] = safe(lambda: obs / exp)
    except ZeroDivisionError:
        for d in range(1, 5):
            out[f'H10_d{d}'] = None

    def signature():
        ev = D.events(text, 'within')
        gains = LS.event_gains(ev)
        by = C.defaultdict(lambda: C.defaultdict(lambda: [0, 0.]))
        for g, x, y, v in gains:
            z = by[g][(x, y)]; z[0] += 1; z[1] += v
        counts = LS.edge_counts(text)
        alphabet = sorted({c for l in text for s in l['segments'] for t in s if t is not None for c in t})
        return LS.signature(by, counts, sorted(counts), alphabet)
    try:
        f, b, _, _ = signature()
        out['H11_fwd'], out['H11_bwd'] = safe(lambda: f), safe(lambda: b)
    except (ZeroDivisionError, ValueError):
        out['H11_fwd'] = out['H11_bwd'] = None

    ev = LS.boundaries(text)
    for kind, key in (('both', 'H12_both'), ('left', 'H12_left')):
        def frac(kind=kind):
            per = LS.space_model(ev, kind)
            return 1 - sum(v[1] for v in per.values()) / sum(v[2] for v in per.values())
        out[key] = safe(frac)
    assert list(out) == COMPONENTS or set(out) == set(COMPONENTS)
    return {k: out[k] for k in COMPONENTS}


def fit(text):
    f = B.fit_statistics(text)
    return {k: f[k] for k in FIT}


def line_lengths(text):
    n = [sum(t is not None for s in l['segments'] for t in s) for l in text]
    return dict(mean=float(np.mean(n)), sd=float(np.std(n)))
