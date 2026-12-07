#!/usr/bin/env python3
"""Study 2d (checkpoint 29): T1 boundary signature and T2 space predictability, from
research/letter_stream/PROTOCOL.md. Aggregate output only. Flo's Lobster."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/signature'))
import argparse, collections as C, gzip, hashlib, importlib.util, json, math, platform, random
import numpy as np
import battery as B
_spec = importlib.util.spec_from_file_location('diagnostics_run', ROOT / 'research/diagnostics/run.py')
D = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(D)

SEED, REPS, BOOTS, CAP, MIN_EVENTS = 29061408, 19, 2000, 30000, 30
CORPORA = {
    'French': ('research/old_french/analysis/corpus_words.json.gz', 'research/old_french/analysis/corpus_audit.json'),
    'Latin': ('research/corpora/latin_alc/words.json.gz', 'research/corpora/latin_alc/audit.json'),
    'German': ('research/corpora/german_ref/words.json.gz', 'research/corpora/german_ref/audit.json'),
    'Occitan': ('research/corpora/occitan_cometa/words.json.gz', 'research/corpora/occitan_cometa/audit.json'),
}
INPUTS = ['research/results/H_records.jsonl', 'research/old_french/analysis/resume_state/voynich_segments.pkl.gz',
          'research/metadata_audit/faces.csv', 'research/signature/battery.py', 'research/diagnostics/run.py',
          'research/letter_stream/PROTOCOL.md'] + [p for pair in CORPORA.values() for p in pair]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def ci(x):
    return np.quantile(np.asarray(x), [.025, .975], method='inverted_cdf').tolist()


def picks(groups):
    gs = sorted(groups)
    idx = np.random.Generator(np.random.PCG64(SEED)).integers(len(gs), size=(BOOTS, len(gs)))
    return [[gs[j] for j in row] for row in idx]


def stream(name):
    words_p, audit_p = CORPORA[name]
    audit = json.loads((ROOT / audit_p).read_text())
    words = json.loads(gzip.decompress((ROOT / words_p).read_bytes()))
    files = audit['files']
    keep = [f['id'] for f in files if not f.get('excluded_unsupported_words')
            and (name != 'French' or f['metadata'].get('siècle') in ('14', '15'))]
    for i in sorted(keep, key=lambda i: hashlib.sha256(i.encode()).hexdigest()):
        yield from words[i][:CAP]


# ------------------------------------------------------------------ T1

def event_gains(ev):
    """Per-event held-out gain of the checkpoint 21 model (as research/diagnostics/run.py gain())."""
    out = []
    for f in range(5):
        u, ctx = C.Counter(), C.defaultdict(C.Counter)
        for e in ev:
            if e[0] != f:
                u[e[4][0]] += 1; ctx[e[3][-1]][e[4][0]] += 1
        N, V = sum(u.values()), len(u) + 1
        nctx = {k: sum(v.values()) for k, v in ctx.items()}
        for e in ev:
            if e[0] != f:
                continue
            x, y = e[3][-1], e[4][0]
            p = (u.get(y, 0) + .1) / (N + .1 * V)
            n = nctx.get(x, 0)
            q = (ctx[x].get(y, 0) + 20 * p) / (n + 20) if n else p
            out.append((e[1], x, y, math.log2(q / p)))
    return out


def edge_counts(text):
    """Per group: Counters of line-final last, interior last, line-initial first, interior first components."""
    per = C.defaultdict(lambda: [C.Counter(), C.Counter(), C.Counter(), C.Counter()])
    for l in text:
        s = D.flat(l)
        z = per[l['group']]
        for i, t in enumerate(s):
            if t is None:
                continue
            if i == 0:
                z[2][t[0]] += 1
            if i == len(s) - 1:
                z[0][t[-1]] += 1
            if 0 < i < len(s) - 1:
                z[1][t[-1]] += 1; z[3][t[0]] += 1
    return per


def likeness(edge, inner, alphabet):
    ne, ni, K = sum(edge.values()), sum(inner.values()), len(alphabet)
    return {a: math.log2((edge.get(a, 0) + .5) / (ne + .5 * K)) - math.log2((inner.get(a, 0) + .5) / (ni + .5 * K))
            for a in alphabet}


def wcorr(pairs):
    """pairs: (value_a, value_b, weight)."""
    w = np.array([p[2] for p in pairs], float); a = np.array([p[0] for p in pairs]); b = np.array([p[1] for p in pairs])
    ma, mb = (w * a).sum() / w.sum(), (w * b).sum() / w.sum()
    va, vb = (w * (a - ma) ** 2).sum(), (w * (b - mb) ** 2).sum()
    return float((w * (a - ma) * (b - mb)).sum() / math.sqrt(va * vb)) if va > 0 and vb > 0 else float('nan')


def signature(gains_by_group, counts_by_group, groups, alphabet):
    fwd, bwd = C.defaultdict(lambda: [0, 0.]), C.defaultdict(lambda: [0, 0.])
    cnt = [C.Counter() for _ in range(4)]
    for g in groups:
        for (x, y), (n, s) in gains_by_group.get(g, {}).items():
            fwd[x][0] += n; fwd[x][1] += s; bwd[y][0] += n; bwd[y][1] += s
        for k in range(4):
            cnt[k].update(counts_by_group[g][k])
    f, h = likeness(cnt[0], cnt[1], alphabet), likeness(cnt[2], cnt[3], alphabet)
    r_fwd = wcorr([(f[x], s / n, n) for x, (n, s) in fwd.items() if n >= MIN_EVENTS])
    r_bwd = wcorr([(h[y], s / n, n) for y, (n, s) in bwd.items() if n >= MIN_EVENTS])
    return r_fwd, r_bwd, sum(n >= MIN_EVENTS for n, _ in fwd.values()), sum(n >= MIN_EVENTS for n, _ in bwd.values())


def t1(text):
    ev = D.events(text, 'within')
    gains = event_gains(ev)
    by = C.defaultdict(lambda: C.defaultdict(lambda: [0, 0.]))
    for g, x, y, v in gains:
        z = by[g][(x, y)]; z[0] += 1; z[1] += v
    counts = edge_counts(text)
    alphabet = sorted({c for l in text for s in l['segments'] for t in s if t is not None for c in t})
    groups = sorted(counts)
    r_fwd, r_bwd, nf, nb = signature(by, counts, groups, alphabet)
    boot = [signature(by, counts, p, alphabet) for p in picks(groups)]
    fci, bci = ci([b[0] for b in boot]), ci([b[1] for b in boot])
    return dict(events=len(ev), mean_gain=sum(v for *_, v in gains) / len(gains), r_fwd=r_fwd, r_fwd_ci95=fci,
                r_bwd=r_bwd, r_bwd_ci95=bci, endings_used=nf, starts_used=nb,
                boundary_signature_present=bool(r_fwd < 0 and fci[1] < 0 and r_bwd < 0 and bci[1] < 0))


def word_aligned_letters(skeleton, words):
    it = iter(words)
    out, used, boundary_ok = [], 0, True
    for l in skeleton:
        n = sum(t is not None for s in l['segments'] for t in s)
        letters = []
        while len(letters) < n:
            w = next(it); used += 1
            letters += [(c,) for c in w]
        out.append(dict(l, segments=[letters if letters else [None]]))  # all-uncertain Voynich line: keep as one uncertain slot
    return out, used


def cross_line_vs_within(text):
    res = {}
    cl = D.events(text, 'cross_line')
    real, _ = D.gain(cl)
    null = float(np.mean([D.gain(D.permute_prev(cl, random.Random(SEED + 100 + r)))[0] for r in range(REPS)]))
    res['cross_line'] = dict(events=len(cl), real_minus_null=real - null)
    within = D.events(text, 'within')
    subs = []
    for r in range(REPS):
        sub = D.subsample(within, cl, random.Random(SEED + r))
        subs.append(D.gain(sub)[0] - D.gain(D.permute_prev(sub, random.Random(SEED + 100 + r)))[0])
    res['within_matched'] = dict(real_minus_null=float(np.mean(subs)))
    return res


def french_reference(skeleton):
    text, used = word_aligned_letters(skeleton, stream('French'))
    out = t1(text)
    ls = B.line_statistics(text)['all']
    out.update(words_used=used, letters=B.certain_count(text), line_start_jsd=ls['line_start_jsd'],
               line_end_jsd=ls['line_end_jsd'], **cross_line_vs_within(text))
    return out


# ------------------------------------------------------------------ T2

def boundaries(text):
    ev = []
    for l in text:
        for s in l['segments']:
            run = []
            for t in s + [None]:
                if t is not None:
                    run.append(t); continue
                if len(run) >= 1:
                    glyphs, labels = [], []
                    for k, tok in enumerate(run):
                        for j, c in enumerate(tok):
                            glyphs.append(c)
                            labels.append(1 if (j == len(tok) - 1 and k < len(run) - 1) else 0)
                    g = ['^', '^'] + glyphs + ['$', '$']
                    for j in range(len(glyphs) - 1):
                        J = j + 2
                        ev.append((l['fold'], l['group'], (g[J - 1], g[J]), (g[J + 1], g[J + 2]), labels[j]))
                run = []
    return ev


def space_model(ev, kind):
    key2 = {'both': lambda e: (e[2], e[3]), 'left': lambda e: e[2], 'right': lambda e: e[3]}[kind]
    key1 = {'both': lambda e: (e[2][1], e[3][0]), 'left': lambda e: e[2][1], 'right': lambda e: e[3][0]}[kind]
    per = C.defaultdict(lambda: [0, 0., 0., 0])  # n, model loss, marginal loss, correct
    for f in range(5):
        n0 = s0 = 0
        c1, c2 = C.defaultdict(lambda: [0, 0]), C.defaultdict(lambda: [0, 0])
        for e in ev:
            if e[0] != f:
                n0 += 1; s0 += e[4]
                z = c1[key1(e)]; z[0] += 1; z[1] += e[4]
                z = c2[key2(e)]; z[0] += 1; z[1] += e[4]
        p0 = (s0 + .5) / (n0 + 1)
        for e in ev:
            if e[0] != f:
                continue
            a, b = c1.get(key1(e), (0, 0)), c2.get(key2(e), (0, 0))
            p1 = (a[1] + 5 * p0) / (a[0] + 5)
            p2 = (b[1] + 5 * p1) / (b[0] + 5)
            y = e[4]
            z = per[e[1]]
            z[0] += 1
            z[1] -= math.log2(p2 if y else 1 - p2)
            z[2] -= math.log2(p0 if y else 1 - p0)
            z[3] += (p2 >= .5) == bool(y)
    return per


def t2_one(text):
    ev = boundaries(text)
    out = dict(boundaries=len(ev), space_rate=sum(e[4] for e in ev) / len(ev))
    for kind in ['both', 'left', 'right']:
        per = space_model(ev, kind)
        frac = 1 - sum(v[1] for v in per.values()) / sum(v[2] for v in per.values())
        out[kind] = dict(fraction_removed=frac, accuracy=sum(v[3] for v in per.values()) / sum(v[0] for v in per.values()))
        if kind == 'both':
            out[kind]['fraction_removed_ci95'] = ci([1 - sum(per[g][1] for g in p) / sum(per[g][2] for g in p) for p in picks(per)])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, default=HERE / 'results.json')
    args = ap.parse_args()
    before = {p: sha(ROOT / p) for p in INPUTS}
    out = dict(authorship="Flo's Lobster", date='2026-12-07', study='Study 2d / checkpoint 29',
               protocol_sha256=before['research/letter_stream/PROTOCOL.md'], input_sha256=before, script_sha256=sha(__file__),
               seed=SEED, reps=REPS, bootstrap_draws=BOOTS, words_per_text_cap=CAP,
               environment=dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform()),
               T1={}, T1_french_letter_reference={}, T2={})
    skel = {m: B.skeletons(m) for m in ['eva', 'coalesced']}
    for mode in skel:
        out['T1'][mode] = {s: t1(skel[mode][s]) for s in 'AB'}
    print('T1 complete', flush=True)
    for s in 'AB':
        out['T1_french_letter_reference'][s] = french_reference(skel['eva'][s])
    print('French reference complete', flush=True)
    for s in 'AB':
        sk = skel['eva'][s]
        n = B.certain_count(sk)
        res = {f'Voynich {m}': t2_one(skel[m][s]) for m in skel}
        for name in CORPORA:
            it = stream(name)
            res[name] = t2_one(B.layout((tuple(next(it)) for _ in range(n)), sk))
        v = res['Voynich eva']['both']['fraction_removed']
        res['voynich_eva_exceeds_all_languages'] = all(v > res[name]['both']['fraction_removed'] for name in CORPORA)
        out['T2'][s] = res
    print('T2 complete', flush=True)
    assert {p: sha(ROOT / p) for p in INPUTS} == before
    args.output.write_text(json.dumps(out, sort_keys=True, indent=2) + '\n')


if __name__ == '__main__':
    main()
