#!/usr/bin/env python3
"""Study 2e (checkpoint 30): P1 page counter, P2 key period, P3 A/B relabelling test, from
research/key_structure/PROTOCOL.md. Aggregate output only. Flo's Lobster."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/signature'))
import argparse, collections as C, csv, hashlib, importlib.util, json, platform, random
import numpy as np
import battery as B


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


D = load('diagnostics_run', 'research/diagnostics/run.py')
LS = load('letter_stream_run', 'research/letter_stream/run.py')

SEED, REPS, BOOTS, MIN_PAGE = 30061408, 19, 2000, 100
INPUTS = ['research/results/H_records.jsonl', 'research/old_french/analysis/resume_state/voynich_segments.pkl.gz',
          'research/metadata_audit/faces.csv', 'research/signature/battery.py', 'research/diagnostics/run.py',
          'research/letter_stream/run.py', 'research/key_structure/PROTOCOL.md']
FACES = {r['page']: r for r in csv.DictReader((ROOT / 'research/metadata_audit/faces.csv').open())}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def ci(x):
    return np.quantile(np.asarray(x), [.025, .975], method='inverted_cdf').tolist()


def boot_rows(n):
    return np.random.Generator(np.random.PCG64(SEED)).integers(n, size=(BOOTS, n))


# ------------------------------------------------------------------ P1

def page_tokens(text):
    order, toks = [], C.defaultdict(list)
    for l in text:
        if l['page'] not in toks:
            order.append(l['page'])
        toks[l['page']] += [t for t in D.flat(l) if t is not None]
    return order, toks


def matched_pairs(order, toks):
    key = lambda p: tuple(FACES[p][k] for k in ('quire', 'currier_language_strict', 'illustration', 'hand_strict'))
    return [(a, b) for a, b in zip(order, order[1:])
            if key(a) == key(b) and len(toks[a]) >= MIN_PAGE and len(toks[b]) >= MIN_PAGE]


def dist(tokens, part):
    return C.Counter(c for t in tokens for c in t) if part == 'all' else C.Counter(t[0] for t in tokens)


def pair_excess(a, b, part, seed):
    real = B.jsd(dist(a, part), dist(b, part))
    pool = a + b
    nulls = []
    for r in range(REPS):
        p = pool[:]
        random.Random(seed + r).shuffle(p)
        nulls.append(B.jsd(dist(p[:len(a)], part), dist(p[len(a):], part)))
    return real - float(np.mean(nulls))


def relabel(tokens, alphabet):
    nxt = {c: alphabet[(i + 1) % len(alphabet)] for i, c in enumerate(alphabet)}
    return [tuple(nxt[c] for c in t) for t in tokens]


def p1(sk):
    order, toks = page_tokens(sk['all'])
    pairs = matched_pairs(order, toks)
    out = {}
    for lang in 'AB':
        ps = [(a, b) for a, b in pairs if FACES[a]['currier_language_strict'] == lang]
        alphabet = sorted({c for p in order if FACES[p]['currier_language_strict'] == lang for t in toks[p] for c in t})
        res = dict(pairs=len(ps))
        for part in ('all', 'initial'):
            ex = [pair_excess(toks[a], toks[b], part, SEED) for a, b in ps]
            rel = [pair_excess(toks[a], relabel(toks[b], alphabet), part, SEED) for a, b in ps]
            rows = boot_rows(len(ps))
            res[part] = dict(mean_excess=float(np.mean(ex)), mean_excess_ci95=ci([np.mean([ex[j] for j in r]) for r in rows]),
                             relabelled_mean_excess=float(np.mean(rel)))
        res['counter_on_glyphs_excluded'] = res['all']['mean_excess_ci95'][1] < .1 * res['all']['relabelled_mean_excess']
        out[lang] = res
    return out


# ------------------------------------------------------------------ P2

def lag_counts(units):
    """units: list of (group, [tokens]) sequences. Returns per lag per group [pairs, first-matches, identities]."""
    per = {d: C.defaultdict(lambda: [0, 0, 0]) for d in range(1, 13)}
    for g, seq in units:
        for d in per:
            for a, b in zip(seq, seq[d:]):
                z = per[d][g]; z[0] += 1; z[1] += a[0] == b[0]; z[2] += a == b
    return per


def units_of(text, variant):
    if variant == 'within_lines':
        return [(l['group'], [t for t in D.flat(l) if t is not None]) for l in text]
    pages = C.OrderedDict()
    for l in text:
        pages.setdefault(l['page'], (l['group'], []))[1].extend(t for t in D.flat(l) if t is not None)
    return list(pages.values())


def shuffled_units(units, seed):
    rng = random.Random(seed)
    out = []
    for g, seq in units:
        s = seq[:]; rng.shuffle(s); out.append((g, s))
    return out


def p2(text):
    out = {}
    for variant in ('within_lines', 'page_stream'):
        units = units_of(text, variant)
        real = lag_counts(units)
        null = {d: C.defaultdict(lambda: [0., 0.]) for d in real}
        for r in range(REPS):
            nr = lag_counts(shuffled_units(units, SEED + 100 + r))
            for d in nr:
                for g, v in nr[d].items():
                    null[d][g][0] += v[1] / REPS; null[d][g][1] += v[2] / REPS
        groups = sorted({g for g, _ in units})
        rows = boot_rows(len(groups))
        res = {}
        for d in real:
            R, N = real[d], null[d]
            if not R:
                continue
            ratio = lambda gs, k, kn: sum(R[g][k] for g in gs if g in R) / max(sum(N[g][kn] for g in gs if g in N), 1e-12)
            fr = [ratio([groups[j] for j in row], 1, 0) for row in rows]
            ir = [ratio([groups[j] for j in row], 2, 1) for row in rows]
            res[str(d)] = dict(pairs=sum(v[0] for v in R.values()), first_match_ratio=ratio(groups, 1, 0), first_match_ratio_ci95=ci(fr),
                               identity_ratio=ratio(groups, 2, 1), identity_ratio_ci95=ci(ir))
        res['lags_with_first_match_excess'] = [int(d) for d, v in res.items() if v['first_match_ratio_ci95'][0] > 1]
        out[variant] = res
    return out


# ------------------------------------------------------------------ P3

def herbal(text):
    return [l for l in text if FACES[l['page']]['illustration'] == 'H']


def subsample_groups(text, n):
    tok = C.Counter()
    for l in text:
        tok[l['group']] += sum(t is not None for t in D.flat(l))
    chosen, total = set(), 0
    for g in sorted(tok, key=lambda g: hashlib.sha256(g.encode()).hexdigest()):
        if total >= n:
            break
        chosen.add(g); total += tok[g]
    return [l for l in text if l['group'] in chosen]


def p3(sk):
    hA, hB = herbal(sk['A']), herbal(sk['B'])
    nB = B.certain_count(hB)
    hA_sub = subsample_groups(hA, nB)
    out = {}
    for name, text in [('herbal_A_full', hA), ('herbal_A_matched', hA_sub), ('herbal_B', hB)]:
        bat = B.battery(text)
        sig = LS.t1(text)
        sp = LS.t2_one(text)
        out[name] = dict(tokens=B.certain_count(text), fit=bat['fit'], held_out={k: v for k, v in bat['held_out'].items() if k != 'lines'},
                         held_out_ci95=bat['held_out_ci95'], r_fwd=sig['r_fwd'], r_fwd_ci95=sig['r_fwd_ci95'],
                         r_bwd=sig['r_bwd'], r_bwd_ci95=sig['r_bwd_ci95'],
                         space_fraction=sp['both']['fraction_removed'], space_fraction_ci95=sp['both']['fraction_removed_ci95'])
    a, b = out['herbal_A_matched'], out['herbal_B']
    lohi = lambda x: x
    differs = {}
    for k in ('edge_gain', 'bigram_gain', 'adjacent_repeat_ratio', 'near_repeat_ratio'):
        (al, ah), (bl, bh) = a['held_out_ci95'][k], b['held_out_ci95'][k]
        differs[k] = ah < bl or bh < al
    for k in ('r_fwd', 'r_bwd', 'space_fraction'):
        (al, ah), (bl, bh) = a[f'{k}_ci95'], b[f'{k}_ci95']
        differs[k] = ah < bl or bh < al
    out['differs_non_overlapping_ci'] = differs
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, default=HERE / 'results.json')
    args = ap.parse_args()
    before = {p: sha(ROOT / p) for p in INPUTS}
    out = dict(authorship="Flo's Lobster", date='2026-12-07', study='Study 2e / checkpoint 30',
               protocol_sha256=before['research/key_structure/PROTOCOL.md'], input_sha256=before, script_sha256=sha(__file__),
               seed=SEED, reps=REPS, bootstrap_draws=BOOTS,
               environment=dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform()),
               P1={}, P2={}, P3=None)
    for mode in ['eva', 'coalesced']:
        sk = B.skeletons(mode)
        out['P1'][mode] = p1(sk)
        out['P2'][mode] = {s: p2(sk[s]) for s in 'AB'}
        if mode == 'eva':
            out['P3'] = p3(sk)
        print(mode, 'complete', flush=True)
    assert {p: sha(ROOT / p) for p in INPUTS} == before
    args.output.write_text(json.dumps(out, sort_keys=True, indent=2) + '\n')


if __name__ == '__main__':
    main()
