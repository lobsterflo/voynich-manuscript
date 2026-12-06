#!/usr/bin/env python3
"""Study 1 (checkpoint 24): checkpoint 21 edge statistic by Currier language, plus French
letter-level brackets. Aggregate output only; never emits tokens or text. Flo's Lobster."""
import sys
sys.dont_write_bytecode = True
import argparse, csv, gzip, hashlib, importlib.util, json, pickle, platform, re
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / 'research/old_french/analysis'
SEED = 24061408
VOYNICH_REPS, FRENCH_REPS, BOOTS = 19, 5, 2000
CP21 = ROOT / 'research/old_french/edge_calibration/run.py'
INPUTS = ['research/old_french/analysis/resume_state/voynich_segments.pkl.gz',
          'research/old_french/analysis/corpus_words.json.gz',
          'research/old_french/analysis/corpus_audit.json',
          'research/metadata_audit/faces.csv',
          'research/old_french/edge_calibration/run.py',
          'research/old_french/edge_calibration/results.json',
          'research/edge_language_controls/run.py',
          'research/word_order_test.py',
          'research/currier_edge/PROTOCOL.md']

spec = importlib.util.spec_from_file_location('cp21', CP21)
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)  # checkpoint 21 code, unchanged; module constants set below
R.SEED, R.BOOTS = SEED, BOOTS


def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def dump(p, x):
    Path(p).write_text(json.dumps(x, sort_keys=True, indent=2, ensure_ascii=False) + '\n')


def ci(x):
    return np.quantile(np.asarray(x), [.025, .975], method='inverted_cdf').tolist()


# ---------------------------------------------------------------- data

def voynich_rows(mode):
    rows, _ = pickle.loads(gzip.decompress((OLD / 'resume_state/voynich_segments.pkl.gz').read_bytes()))
    faces = {r['page']: r for r in csv.DictReader((ROOT / 'research/metadata_audit/faces.csv').open())}
    out = []
    for r in rows:
        if r['family'] != 'P':
            continue
        f = faces[r['page']]
        words = [None if w is None else tuple(w) if mode == 'eva' else tuple(re.findall('ch|sh|.', ''.join(w)))
                 for w in r['words']]
        # id = page, so held-out tables can be summed per page; unit = folio group, as checkpoint 21.
        out.append(dict(id=r['page'], group=r['group'], unit=r['group'], fold=r['fold'],
                        metadata=dict(language=f['currier_language_strict'], illustration=f['illustration']),
                        words=words))
    return out


def french_rows():
    sets, omitted = R.loadsets()
    return sets['BFM'], omitted


def letters(rows):
    """L1: each normalised letter becomes a token; word spaces removed; text resets kept."""
    return [dict(r, words=[c for w in r['words'] for c in w]) for r in rows]


def initial_mask(row):
    return np.array([i == 0 for w in row['words'] for i in range(len(w))], dtype=bool)


# ---------------------------------------------------------------- analyses

def strip(res):
    res = dict(res)
    res.pop('per_text_or_folio', None)
    res.pop('bootstrap', None)  # replaced by the joint bootstrap below
    return res


def analyse(rows, reps):
    R.REPS = reps
    res, _ = R.analyse(rows)
    groups = {g: dict(tokens=v['tokens'], gain_sum=v['gain_sum'], refit_sum=v['refit_sum'])
              for g, v in res['per_family_or_folio'].items()}
    return strip(res), groups


def pooled_by_page(rows):
    """V1: checkpoint 21 pooled models, unchanged; held-out gain per page."""
    rs, K = R.prepare(rows)
    ts = R.tables(rs, K)
    models, folds = R.fit(ts, K)
    return R.score(ts, models, K), folds


def size_matched(rows_b, rows_a, reps):
    """V4: B refit with training folio groups chosen in SHA256(group) order up to A's training size."""
    rs, K = R.prepare(rows_b)
    ts = R.tables(rs, K)
    a_tokens = {f: sum(sum(1 for w in r['words'] if w is not None) for r in rows_a if r['fold'] != f) for f in range(5)}
    group_tokens = {}
    for z in ts.values():
        group_tokens[z['group']] = group_tokens.get(z['group'], 0) + int(z['table'].sum())
    group_fold = {z['group']: z['fold'] for z in ts.values()}
    selection, info = {}, []
    for f in range(5):
        chosen, n = [], 0
        for g in sorted((g for g in group_tokens if group_fold[g] != f), key=lambda g: hashlib.sha256(g.encode()).hexdigest()):
            if n >= a_tokens[f]:
                break
            chosen.append(g)
            n += group_tokens[g]
        selection[f] = set(chosen)
        info.append(dict(fold=f, a_train_tokens=a_tokens[f], b_train_tokens=n, b_train_groups=len(chosen),
                         b_available_groups=sum(group_fold[g] != f for g in group_tokens)))

    def fit_sel(tables):
        zero = np.zeros((K + 1, K), dtype=np.int64)
        return [R.model(sum((z['table'] for z in tables.values() if z['group'] in selection[f]), zero), K) for f in range(5)]

    real = R.score(ts, fit_sel(ts), K)
    refit = {k: 0. for k in real}
    controls = []
    for rep in range(reps):
        sh = R.tables(rs, K, SEED + rep)
        sc = R.score(sh, fit_sel(sh), K)
        controls.append(R.summary(list(sc.values())))
        for k, z in sc.items():
            assert z['tokens'] == real[k]['tokens']
            refit[k] += z['gain_sum'] / reps
    groups = {}
    for k, z in real.items():
        g = groups.setdefault(z['group'], dict(tokens=0, gain_sum=0., refit_sum=0.))
        g['tokens'] += z['tokens']; g['gain_sum'] += z['gain_sum']; g['refit_sum'] += refit[k]
    obs = R.summary(list(real.values()))
    return dict(observed=obs, real_minus_refit=obs['gain'] - np.mean([c['gain'] for c in controls]),
                training=info, controls=dict(refit=controls)), groups


def joint_bootstrap(arms, pairs, seed):
    """Resample folio groups independently within each arm; report each arm and each (b, a) difference."""
    rng = np.random.Generator(np.random.PCG64(seed))
    names = sorted(arms)
    vals = {n: list(arms[n].values()) for n in names}
    draws = {n: dict(gain=[], minus_refit=[]) for n in names}
    for _ in range(BOOTS):
        for n in names:
            zs = [vals[n][j] for j in rng.integers(len(vals[n]), size=len(vals[n]))]
            t = sum(z['tokens'] for z in zs)
            draws[n]['gain'].append(sum(z['gain_sum'] for z in zs) / t)
            if 'refit_sum' in zs[0]:
                draws[n]['minus_refit'].append(sum(z['gain_sum'] - z['refit_sum'] for z in zs) / t)
    out = {n: dict(clusters=len(vals[n]), gain_ci95=ci(d['gain']),
                   real_minus_refit_ci95=ci(d['minus_refit']) if d['minus_refit'] else None) for n, d in draws.items()}
    for b, a in pairs:
        out[f'{b} - {a}'] = dict(gain_ci95=ci(np.array(draws[b]['gain']) - np.array(draws[a]['gain'])))
    return out


def voynich(mode):
    rows = voynich_rows(mode)
    lang = lambda L: [r for r in rows if r['metadata']['language'] == L]
    herb = lambda L: [r for r in lang(L) if r['metadata']['illustration'] == 'H']
    out = {}

    # V1: stratified pooled, reconciled against checkpoint 21 per folio group.
    real, folds = pooled_by_page(rows)
    cp21 = json.loads((ROOT / 'research/old_french/edge_calibration/results.json').read_text())['results'][mode]['per_text_or_folio']
    per_group = {}
    for z in real.values():
        per_group[z['group']] = per_group.get(z['group'], 0.) + z['gain_sum']
    assert set(per_group) == set(cp21)
    assert all(abs(per_group[g] - cp21[g]['gain_sum']) < 1e-9 for g in cp21), 'V1 does not reproduce checkpoint 21'
    page_meta = {r['id']: r['metadata'] for r in rows}
    cells, arms = {}, {}
    for page, z in real.items():
        m = page_meta[page]
        for key in [m['language'], f"{m['illustration']} / {m['language']}"]:
            c = cells.setdefault(key, dict(tokens=0, adjacencies=0, gain_sum=0., pages=0, groups=set()))
            c['tokens'] += z['tokens']; c['adjacencies'] += z['adjacencies']; c['gain_sum'] += z['gain_sum']
            c['pages'] += 1; c['groups'].add(z['group'])
        if m['language'] in ('A', 'B'):
            g = arms.setdefault('V1 ' + m['language'], {}).setdefault(z['group'], dict(tokens=0, gain_sum=0.))
            g['tokens'] += z['tokens']; g['gain_sum'] += z['gain_sum']
    out['V1_stratified_pooled'] = dict(
        reconciled_with_checkpoint21=True,
        cells={k: dict(tokens=c['tokens'], adjacencies=c['adjacencies'], pages=c['pages'], groups=len(c['groups']),
                       gain=c['gain_sum'] / c['tokens']) for k, c in sorted(cells.items())})

    # V2–V4: within-language refits with checkpoint 21 controls.
    for name, subset in [('V2 A', lang('A')), ('V2 B', lang('B')), ('V3 A', herb('A')), ('V3 B', herb('B'))]:
        out[name], arms[name] = analyse(subset, VOYNICH_REPS)
    out['V4 B'], arms['V4 B'] = size_matched(lang('B'), lang('A'), VOYNICH_REPS)
    out['bootstrap'] = joint_bootstrap(arms, [('V1 B', 'V1 A'), ('V2 B', 'V2 A'), ('V3 B', 'V3 A'), ('V4 B', 'V2 A')], SEED)
    return out


def french():
    rows, omitted = french_rows()
    out = {}
    # L0: words as tokens; observed only, must reproduce checkpoint 21.
    rs, K = R.prepare(rows)
    ts = R.tables(rs, K)
    models, folds = R.fit(ts, K)
    obs = R.summary(list(R.score(ts, models, K).values()))
    cp21 = json.loads((ROOT / 'research/old_french/edge_calibration/results.json').read_text())['results']['BFM']['observed']
    assert obs['tokens'] == cp21['tokens'] and abs(obs['gain'] - cp21['gain']) < 1e-12, 'L0 does not reproduce checkpoint 21'
    out['L0_words'] = dict(observed=obs, reconciled_with_checkpoint21=True)
    del rs, ts
    # L1: letters as tokens, with checkpoint 21 controls (5 replicates) and family bootstrap.
    lrows = letters(rows)
    R.REPS = FRENCH_REPS
    res, _ = R.analyse(lrows)
    res.pop('per_text_or_folio', None)
    res.pop('per_family_or_folio', None)
    out['L1_letters'] = res
    # L1 split: same pooled out-of-fold models, held-out gain over word-initial vs word-internal targets.
    rs, K = R.prepare(lrows)
    ts = R.tables(rs, K)
    models, _ = R.fit(ts, K)
    split = dict(initial=dict(tokens=0, gain_sum=0.), internal=dict(tokens=0, gain_sum=0.))
    for r, row in zip(rs, rows):
        a, mask = r['a'], initial_mask(row)
        x = np.empty(len(a), dtype=np.int64); x[0:1] = K; x[1:] = a[:-1, 1]; x[r['reset']] = K
        gain = models[r['fold']][x, a[:, 0]]
        for name, m in [('initial', mask), ('internal', ~mask)]:
            split[name]['tokens'] += int(m.sum()); split[name]['gain_sum'] += float(gain[m].sum())
    total = split['initial']['gain_sum'] + split['internal']['gain_sum']
    assert abs(total / res['observed']['tokens'] - res['observed']['gain']) < 1e-9
    out['L1_split'] = {k: dict(tokens=v['tokens'], gain=v['gain_sum'] / v['tokens'],
                               share_of_total_gain=v['gain_sum'] / total) for k, v in split.items()}
    out['excluded_texts'] = omitted
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, default=HERE / 'results.json')
    args = ap.parse_args()
    R.fixture()
    before = {p: sha(ROOT / p) for p in INPUTS}
    out = dict(authorship="Flo's Lobster", date='2026-12-06', study='Study 1 / checkpoint 24',
               protocol_sha256=before['research/currier_edge/PROTOCOL.md'], script_sha256=sha(__file__),
               input_sha256=before, seed=SEED, voynich_reps=VOYNICH_REPS, french_reps=FRENCH_REPS, bootstrap_draws=BOOTS,
               environment=dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform()),
               voynich={}, french=None)
    for mode in ['eva', 'coalesced']:
        out['voynich'][mode] = voynich(mode)
        print(mode, 'complete', flush=True)
    out['french'] = french()
    print('french complete', flush=True)
    assert {p: sha(ROOT / p) for p in INPUTS} == before
    dump(args.output, out)


if __name__ == '__main__':
    main()
