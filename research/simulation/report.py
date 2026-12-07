#!/usr/bin/env python3
"""Study 3 aggregation: applies the frozen match rule, calibrations and interpretation rules of
research/simulation/PROTOCOL.md to the runs checkpoint. Writes research/simulation/results.json
and runs.json.gz (sorted, deterministic). Flo's Lobster

  uv run python -B research/simulation/report.py --work DIR"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import argparse, collections as C, gzip, hashlib, json, math
import numpy as np
import run as RUN   # before score: score puts research/signature (which has its own run.py) first on sys.path
from score import COMPONENTS, FIT

OVERLAY_EXCLUDED = {'H3_start', 'H3_end'}


def halfwidths():
    j = lambda p: json.loads((ROOT / p).read_text())
    s2 = j('research/signature/results.json')['voynich']['eva']
    d1 = j('research/diagnostics/results.json')['D1']['eva']
    med = j('research/line_state/supplement_mediation.json')['results']['eva']
    ls = j('research/line_state/results.json')
    t = j('research/letter_stream/results.json')
    hw = lambda ci: (ci[1] - ci[0]) / 2
    out = {}
    for s in 'AB':
        w = {k: 0. for k in COMPONENTS}
        w['H1_edge'] = hw(s2[s]['held_out_ci95']['edge_gain'])
        w['H4_repeat'] = hw(s2[s]['held_out_ci95']['adjacent_repeat_ratio'])
        w['H4_near'] = hw(s2[s]['held_out_ci95']['near_repeat_ratio'])
        w['H5_crossline'] = hw(d1[s]['cross_line']['real_minus_null_ci95'])
        w['H8_memory'] = hw(med[s]['first_body_last|k2_first']['excess_ci95'])
        w['H9_cohesion'] = hw(ls['M2']['eva'][s]['neighbour']['excess_ci95'])
        for d in '1234':
            w[f'H10_d{d}'] = hw(ls['M3']['eva'][s][d]['similarity_ratio_ci95'])
        w['H11_fwd'] = hw(t['T1']['eva'][s]['r_fwd_ci95'])
        w['H11_bwd'] = hw(t['T1']['eva'][s]['r_bwd_ci95'])
        w['H12_both'] = hw(t['T2'][s]['Voynich eva']['both']['fraction_removed_ci95'])
        out[s] = w
    return out


def summarise(recs, target, w, overlay):
    comps = [c for c in COMPONENTS if not (overlay and c in OVERLAY_EXCLUDED)]
    res, n_match, zsum = {}, 0, 0.
    for c in comps:
        vals = [r['heldout'][c] for r in recs if r['heldout'][c] is not None]
        t = target['heldout'][c]
        if len(vals) < 5 or t is None:
            res[c] = dict(n=len(vals), match=False, z=None); zsum += 10; continue
        lo, hi, m, sd = min(vals), max(vals), float(np.mean(vals)), float(np.std(vals, ddof=1))
        ok = lo - w[c] <= t <= hi + w[c]
        z = (t - m) / sd if sd > 0 else (0. if t == m else math.copysign(99., t - m))
        res[c] = dict(n=len(vals), min=lo, max=hi, mean=m, sd=sd, match=ok, z=z)
        n_match += ok; zsum += min(abs(z), 10)
    fit = {}
    for f in FIT:
        vals = [r['fit'][f] for r in recs]
        fit[f] = dict(min=min(vals), max=max(vals), mean=float(np.mean(vals)), voynich=target['fit'][f],
                      within=min(vals) <= target['fit'][f] <= max(vals))
    fit_ok = fit['type_token']['within'] and fit['hapax_share']['within']
    need = 15 if overlay else 17
    return dict(components=res, matches=n_match, of=len(comps), z_abs_sum=zsum, fit=fit, fit_ok=fit_ok,
                reproduces=bool(n_match >= need and fit_ok),
                line_length_mean=float(np.mean([r['lines']['mean'] for r in recs])))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--work', type=Path, required=True)
    args = ap.parse_args()
    work = args.work.resolve()
    runs = sorted((json.loads(l) for l in (work / 'runs.jsonl').open()), key=lambda r: r['key'])
    keys = [r['key'] for r in runs]
    assert len(keys) == len(set(keys)) == len(RUN.jobs()), (len(keys), len(set(keys)), len(RUN.jobs()))
    targets = json.loads((work / 'targets.json').read_text())
    W = halfwidths()
    groups = C.defaultdict(list)
    for r in runs:
        if r['replicate'] < RUN.REPLICATES:
            groups[(RUN.config_id(r['family'], r['settings']), r['family'], r['language'], r['stratum'])].append(r)
    configs = {}
    for (cid, fam, lang, s), recs in sorted(groups.items(), key=lambda kv: tuple(map(str, kv[0]))):
        assert len(recs) == RUN.REPLICATES
        ov = bool(recs[0]['settings'].get('overlay'))
        configs[f'{cid}|{lang}|{s}'] = dict(family=fam, settings=recs[0]['settings'], language=lang, stratum=s,
                                            **summarise(recs, targets[s], W[s], ov))
    # best grid point per family x language x stratum
    best, grid_size = {}, C.Counter()
    for k, v in configs.items():
        g = (v['family'], v['language'], v['stratum'])
        grid_size[g] += 1
        cur = best.get(g)
        if cur is None or (v['matches'] / v['of'], -v['z_abs_sum']) > (configs[cur]['matches'] / configs[cur]['of'], -configs[cur]['z_abs_sum']):
            best[g] = k
    best_table = {f'{f}|{l}|{s}': dict(config=k, matches=configs[k]['matches'], of=configs[k]['of'],
                                        reproduces=configs[k]['reproduces'], fit_ok=configs[k]['fit_ok'], grid_points=grid_size[(f, l, s)],
                                        failing=[c for c, x in configs[k]['components'].items() if not x['match']])
                  for (f, l, s), k in sorted(best.items(), key=lambda kv: tuple(map(str, kv[0])))}
    # calibration 1: French vs Latin, C1 p=0.3 h=6 K1 eps=0, stratum B
    cid = RUN.config_id('C1', dict(p=0.3, h=6, K='K1', eps=0))
    vecs, labels = [], []
    for lang in ('French', 'Latin'):
        for r in groups[(cid, 'C1', lang, 'B')]:
            vecs.append([r['heldout'][c] if r['heldout'][c] is not None else np.nan for c in COMPONENTS]); labels.append(lang)
    X = np.array(vecs, float)
    X = np.where(np.isnan(X), np.nanmean(X, axis=0), X)
    sd = X.std(axis=0); sd[sd == 0] = 1
    Z = (X - X.mean(axis=0)) / sd
    correct = 0
    for i in range(len(Z)):
        cents = {lab: Z[[j for j in range(len(Z)) if j != i and labels[j] == lab]].mean(axis=0) for lab in ('French', 'Latin')}
        pred = min(cents, key=lambda lab: float(((Z[i] - cents[lab]) ** 2).sum()))
        correct += pred == labels[i]
    cal1 = dict(config=cid, accuracy=correct / len(Z), n=len(Z), languages_separable=correct / len(Z) > .7)
    # calibration 2: known-settings recovery for French C2a, stratum B
    true_cid = RUN.config_id('C2a', dict(p=0.3, h=2, K='K1', eps=0))
    pseudo = next(r for r in runs if r['key'] == f'{true_cid}|French|B|0')
    zero = {c: 0. for c in COMPONENTS}
    ranking = []
    for fam, st in RUN.grid():
        if fam != 'C2a':
            continue
        c = RUN.config_id(fam, st)
        recs = [r for r in runs if r['family'] == 'C2a' and RUN.config_id('C2a', r['settings']) == c
                and r['language'] == 'French' and r['stratum'] == 'B' and 1 <= r['replicate'] <= 10]
        assert len(recs) == 10
        sm = summarise(recs, dict(heldout=pseudo['heldout'], fit=pseudo['fit']), zero, False)
        ranking.append((c, sm['matches'], sm['z_abs_sum']))
    ranking.sort(key=lambda x: (-x[1], x[2]))
    cal2 = dict(true_config=true_cid, ranking=[dict(config=c, matches=m, z_abs_sum=z) for c, m, z in ranking],
                recovered=ranking[0][0] == true_cid)
    # interpretation rules
    interp = {}
    for s in 'AB':
        nonsem = [v for k, v in best_table.items() if v and k.split('|')[0].startswith('N') and k.endswith(f'|{s}')]
        for fam in ['C1', 'C2a', 'C2c', 'C2b', 'C3', 'C4', 'C5']:
            rows = {l: best_table[f'{fam}|{l}|{s}'] for l in RUN.LANGS}
            fam_repro = any(r['reproduces'] for r in rows.values())
            fr = rows['French']['matches']
            others = max(rows[l]['matches'] for l in RUN.LANGS if l != 'French')
            # Nonsemantic runs with the overlay are scored out of 17, cipher runs out of 19. The protocol's
            # reproduction thresholds (17/19, 15/17) equate them by missed components, so compare misses.
            nonsem_misses = min((n['of'] - n['matches'] for n in nonsem if n['reproduces']), default=None)
            fr_misses = rows['French']['of'] - fr
            gain = fam_repro and cal1['languages_separable'] and fr >= others + 2
            lose = (fam_repro and others >= fr) or (nonsem_misses is not None and nonsem_misses <= fr_misses)
            verdict = 'French loses' if lose else 'French gains' if gain else 'no change'
            interp[f'{fam}|{s}'] = dict(family_reproduces=fam_repro, french_best=fr, best_comparator=others,
                                        nonsemantic_best_misses=nonsem_misses, gain_condition=gain, lose_condition=lose,
                                        verdict=verdict)
    env = json.loads((work / 'environment.json').read_text()) if (work / 'environment.json').exists() else None
    out = dict(authorship="Flo's Lobster", study='Study 3 / checkpoint 32', protocol_sha256=hashlib.sha256((HERE / 'PROTOCOL.md').read_bytes()).hexdigest(),
               runs=len(runs), environment=env, targets=targets, halfwidths=W, calibration1=cal1, calibration2=cal2,
               best=best_table, interpretation=interp, configs=configs)
    (HERE / 'results.json').write_text(json.dumps(out, sort_keys=True, indent=1) + '\n')
    raw = ''.join(json.dumps({k: v for k, v in r.items() if k != 'seconds'}, sort_keys=True) + '\n' for r in runs).encode()
    with (HERE / 'runs.json.gz').open('wb') as f:
        with gzip.GzipFile(fileobj=f, mode='wb', mtime=0, filename='') as z:
            z.write(raw)
    print(json.dumps(dict(calibration1=cal1, calibration2={k: cal2[k] for k in ('true_config', 'recovered')},
                          ranking_top3=cal2['ranking'][:3]), indent=1))


if __name__ == '__main__':
    main()
