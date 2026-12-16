#!/usr/bin/env python3
"""Line-openings addendum (log checkpoint 39): Study 3's generated texts scored with the main
study's code. Implements ADDENDUM_PROTOCOL.md, frozen at 9e25a17. Aggregates only.

  PYTHONDONTWRITEBYTECODE=1 uv run python -B research/line_openings/addendum.py \
      --raw-dir ~/.cache/voynich-transliterations /tmp/line-openings-addendum.json
  ... --validate research/line_openings/addendum_results.json [--rerun /tmp/fresh.json]

Flo's Lobster"""
import sys
sys.dont_write_bytecode = True
import argparse, collections as C, gzip, json, platform
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R

ROOT = R.ROOT
B = R.B
REPLICATES = range(10)
INPUTS = [
    'research/line_openings/ADDENDUM_PROTOCOL.md', 'research/line_openings/addendum.py',
    'research/line_openings/run.py', 'research/line_openings/results.json',
    'research/simulation/results.json', 'research/simulation/runs.json.gz',
    'research/simulation/run.py', 'research/simulation/generators.py', 'research/simulation/score.py',
    'research/results/H_records.jsonl', 'research/metadata_audit/faces.csv',
    'research/signature/battery.py', 'research/program/seal.py',
]


def study3():
    sys.path.insert(0, str(ROOT / 'research/signature'))
    sys.path.insert(0, str(ROOT / 'research/simulation'))
    import generators as G, score as SC
    RUN = R._load('study3_run', 'research/simulation/run.py')
    return G, SC, RUN


class Frame:
    """The unsealed P0 paragraphs of one Currier language, with the position of each of their lines
    in the Study 3 skeleton and the H-layer masks."""

    def __init__(self, D, L):
        prose = [r for r in D.H if r['kind'][0] == 'P' and r['segs'] and D.lang(r['page']) == L]
        self.index = {id(r): i for i, r in enumerate(prose)}
        self.n_lines = len(prose)
        self.paras = R.stratum_paras(D, D.H, R.h_paragraphs, L, lambda r: R.opening(r['segs']))
        self.names = R.names_of(self.paras)

    def values(self, lines, what=None):
        """One (group, vals) per paragraph from a generated text. A generated quantity counts only
        where the H line has the same quantity."""
        out = []
        for g, _, _, recs in self.paras:
            vals = []
            for r in recs[1:]:
                gen = [lines[self.index[id(r)]]['segments'][0]]
                if what is None:
                    h, v = R.opening(r['segs']), R.opening(gen)
                else:
                    h, v = R.slot_value(r['segs'], what), R.slot_value(gen, what)
                vals.append(v if h is not None else None)
            out.append((g, vals))
        return out


def text_stats(frame, lines):
    pv = frame.values(lines)
    r1 = R.ratio(pv, frame.names)
    return dict(pairs=r1['pairs'], observed=r1['observed'], expected=r1['expected'], R=r1['R'],
                alpha=R.alpha(R.lag1_pairs(pv))['alpha'], alpha_pairs=len(R.lag1_pairs(pv)),
                slots={w: R.ratio_plain(frame.values(lines, w)) for w in R.SLOTS}), pv


def pooled_table(tables):
    O, E = C.Counter(), C.Counter()
    for pv in tables:
        t = R.transition_table(pv, min_expected=0.0)
        for c in t['diagonal']:
            O[c['glyph'], c['glyph']] += c['observed']; E[c['glyph'], c['glyph']] += c['expected']
        for c in t['off_diagonal']:
            O[c['above'], c['below']] += c['observed']; E[c['above'], c['below']] += c['expected']
    glyph = lambda g: g if isinstance(g, str) else ''.join(g)
    diag = [dict(glyph=glyph(g), observed=O[g, g], expected=E[g, g]) for g in sorted({a for a, b in E if a == b})]
    off = [dict(above=glyph(a), below=glyph(b), observed=O[a, b], expected=E[a, b])
           for (a, b) in sorted(E) if a != b and E[a, b] >= 50]
    return dict(diagonal=diag, off_diagonal=off)


def saved_runs():
    out = {}
    for line in gzip.decompress((ROOT / 'research/simulation/runs.json.gz').read_bytes()).decode().splitlines():
        rec = json.loads(line)
        out[rec['key']] = rec
    return out


def texts(G, SC, RUN, sk, fit, runs, best):
    """Yield (cell, config, replicate, lines) for every best configuration, regenerated and checked."""
    grid = {RUN.config_id(f, s): (f, s) for f, s in RUN.grid()}
    for cell in sorted(best):
        config = best[cell]['config']
        cid, lang, stratum = config.split('|')
        fam, st = grid[cid]
        lang = None if lang == 'None' else lang
        for r in REPLICATES:
            words = G.plaintext(lang, r, 40000) if lang else None
            seed = G.seed_of(RUN.SEED, cid, lang, stratum, r)
            lines, _ = G.generate(fam, st, sk[stratum], fit[stratum], words, seed)
            rec = runs[f'{config}|{r}']
            assert rec['seed'] == seed and SC.fit(lines) == rec['fit'] and SC.line_lengths(lines) == rec['lines'], \
                f'regenerated text differs from the saved run: {config}|{r}'
            yield cell, config, stratum, r, lines


def study(raw_dir):
    assert platform.python_version() == '3.12.3' and np.__version__ == '2.4.6'
    D = R.Data(raw_dir)
    G, SC, RUN = study3()
    sk = B.skeletons('eva')
    fit = {s: G.Fit(sk[s]) for s in 'AB'}
    main = json.loads((HERE / 'results.json').read_text())
    best = json.loads((ROOT / 'research/simulation/results.json').read_text())['best']
    frames = {L: Frame(D, L) for L in 'AB'}
    for L in 'AB':
        assert frames[L].n_lines == len(sk[L]), 'H prose lines do not match the Study 3 skeleton'
    bound = {L: main['strata'][L]['primary_H']['lag1']['ci95'][1] for L in 'AB'}
    res = dict(environment=dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform()),
               sha256={p: R.sha(ROOT / p) for p in INPUTS}, protocol_commit='9e25a17',
               manuscript={L: dict(R=main['strata'][L]['primary_H']['lag1']['R'], upper_bound=bound[L],
                                   pairs=main['strata'][L]['primary_H']['lag1']['pairs']) for L in 'AB'},
               texts_regenerated_and_checked=0, cells={})
    per_cell = C.defaultdict(list)
    for cell, config, stratum, r, lines in texts(G, SC, RUN, sk, fit, saved_runs(), best):
        stats, pv = text_stats(frames[stratum], lines)
        per_cell[cell].append((config, stratum, r, stats, pv))
        res['texts_regenerated_and_checked'] += 1
    for cell, items in sorted(per_cell.items()):
        config, stratum = items[0][0], items[0][1]
        rs = [it[3]['R'] for it in items]
        med = float(np.median(rs))
        reading = ('reproduces' if med <= bound[stratum] else
                   'does not reproduce' if min(rs) > bound[stratum] and med >= 0.9 else 'partial')
        res['cells'][cell] = dict(
            config=config, stratum=stratum, replicates=[dict(replicate=it[2], **it[3]) for it in items],
            R_median=med, R_min=min(rs), R_max=max(rs), alpha_median=float(np.median([it[3]['alpha'] for it in items])),
            at_or_below_manuscript_bound=sum(x <= bound[stratum] for x in rs), reading=reading,
            slot_medians={w: float(np.median([it[3]['slots'][w] for it in items])) for w in R.SLOTS},
            transition_table_pooled=pooled_table([it[4] for it in items]))
    fam = C.defaultdict(list)
    for cell, c in res['cells'].items():
        fam[cell.split('|')[0]].append((c['R_median'], cell))
    res['families'] = {f: dict(lowest_median_R=min(v)[0], cell=min(v)[1], highest_median_R=max(v)[0],
                               readings=dict(C.Counter(res['cells'][c]['reading'] for _, c in v)))
                       for f, v in sorted(fam.items())}
    res['readings'] = dict(C.Counter(c['reading'] for c in res['cells'].values()))
    return res


def validate(path, raw_dir, rerun):
    sys.path.insert(0, str(HERE))
    import validate as V
    res = json.loads(Path(path).read_text())
    for p, h in res['sha256'].items():
        assert R.sha(ROOT / p) == h, f'hash changed: {p}'
    D = R.Data(raw_dir)
    G, SC, RUN = study3()
    sk = B.skeletons('eva')
    fit = {s: G.Fit(sk[s]) for s in 'AB'}
    main = json.loads((HERE / 'results.json').read_text())
    best = json.loads((ROOT / 'research/simulation/results.json').read_text())['best']
    frames = {L: Frame(D, L) for L in 'AB'}
    notes = [f"{len(res['sha256'])} input hashes"]
    # the manuscript's own lines in the generated-text format give the primary R
    for L in 'AB':
        fr = frames[L]
        prose = [r for r in D.H if r['kind'][0] == 'P' and r['segs'] and D.lang(r['page']) == L]
        as_generated = [dict(segments=[[B.components(t, 'eva') for t in R.flat(r['segs']) if t is not None] or [None]]) for r in prose]
        s, _ = text_stats(fr, as_generated)
        p = main['strata'][L]['primary_H']['lag1']
        assert (s['observed'], s['pairs']) == (p['observed'], p['pairs']) and abs(s['expected'] - p['expected']) < 1e-9, L
    notes.append('the manuscript in the generated-text format returns the primary counts of results.json')
    # every text: regenerated exactly (asserted inside texts()), pair counts, independent recount
    n = 0
    lookup = {(c, rep['replicate']): rep for c, cell in res['cells'].items() for rep in cell['replicates']}
    for cell, config, stratum, r, lines in texts(G, SC, RUN, sk, fit, saved_runs(), best):
        fr = frames[stratum]
        rep = lookup[cell, r]
        p = main['strata'][stratum]['primary_H']
        assert rep['pairs'] == p['lag1']['pairs'] and rep['alpha_pairs'] == p['alpha']['pairs'], (cell, r)
        gen = lambda rec: (R.opening([lines[fr.index[id(rec)]]['segments'][0]])
                           if R.opening(rec['segs']) is not None else None)
        obs, pairs, exp = V.independent_counts(D, stratum, gen)
        assert (obs, pairs) == (rep['observed'], rep['pairs']) and abs(float(exp) - rep['expected']) < 1e-9, (cell, r)
        n += 1
    assert n == res['texts_regenerated_and_checked'] == 10 * len(res['cells']) == 760
    notes.append(f'{n} texts regenerated exactly; each has the primary pair counts; observed and expected matches recomputed independently')
    import re
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                assert not re.fullmatch(r'f\d+[rv]\d*', str(k)); walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
        elif isinstance(x, str):
            assert not re.fullmatch(r'f\d+[rv]\d*', x)
    walk({k: v for k, v in res.items() if k != 'sha256'})
    notes.append('no per-page or per-group output')
    if rerun:
        fresh = study(raw_dir)
        with Path(rerun).open('x') as out:
            json.dump(fresh, out, indent=1, sort_keys=True, allow_nan=False)
            out.write('\n')
        same = Path(rerun).read_bytes() == Path(path).read_bytes()
        if not same:
            x = json.loads(Path(rerun).read_text())
            x['environment'].pop('platform'); res['environment'].pop('platform')
            V.compare(x, res)
        notes.append('full rerun ' + ('byte-identical' if same else 'equal within 1e-12 relative (another platform)'))
    for note in notes:
        print('ok:', note)
    print('PASS')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw-dir', type=Path, required=True)
    ap.add_argument('--validate', type=Path)
    ap.add_argument('--rerun', type=Path)
    ap.add_argument('output', type=Path, nargs='?')
    a = ap.parse_args()
    if a.validate:
        return validate(a.validate, a.raw_dir, a.rerun)
    result = study(a.raw_dir)
    with a.output.open('x') as out:
        json.dump(result, out, indent=1, sort_keys=True, allow_nan=False)
        out.write('\n')


if __name__ == '__main__':
    main()
