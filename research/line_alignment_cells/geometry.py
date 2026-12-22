"""Issue #9 two-cell study, stage 1: geometry and power gate. Flo's Lobster. See PROTOCOL.md.

Geometry only: no opening glyphs are compared and no matches are counted. Which lines *have* an
opening (a certain first word) is used, as in checkpoint 37; their identities are not. Page files
of held-out folio groups are never opened (checked via research/program/v2.py first).

  .venv/bin/python -I -B research/line_alignment_cells/geometry.py > out.json
"""
import csv
import hashlib
import importlib.util
import json
import math
import platform
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
STACK, ABSTAIN = 1.0, 2.0          # |delta| <= 1 g stacked; 1 < |delta| <= 2 abstain; > 2 unstacked
LR = 10.0                          # likelihood-ratio threshold
POWER = 0.80                       # gate: share of simulated runs reaching LR for the true value
SIMS, SIM_SEED = 20000, 20261220
BINS = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, math.inf]
# PR #45 (research/targets_v2/results.json, checkpoint37_v2, branch research/targets-v2 @ d6728ae):
# margin lag-1 on V2 development groups, H.
T45 = {'A': dict(R=0.4625909896425369, pairs=786, expected=112.41031746031746, observed=52,
                 ci95=(0.35334510645070827, 0.5940505144995323)),
       'B': dict(R=0.6691174523205414, pairs=976, expected=162.9011463114303, observed=109,
                 ci95=(0.548379411468269, 0.7979858178818302))}
MODELS = {'all_block_visual': (True, False), 'line_start_sequence': (False, True),
          'margin_only_visual': (False, False), 'looser_or_combined': (True, True)}  # (restarts, under nothing)
INPUTS = ['research/line_alignment_cells/PROTOCOL.md', 'research/line_alignment_cells/geometry.py',
          'research/line_alignment/count.py', 'research/line_alignment/sources/voynichese_data.zip',
          'research/line_openings/run.py', 'research/line_openings/results.json', 'research/program/v2.py',
          'research/results/H_records.jsonl', 'research/metadata_audit/faces.csv']


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def deff(L):
    t = T45[L]
    se_boot = math.log(t['ci95'][1] / t['ci95'][0]) / 3.92
    se_binom = math.sqrt((1 - t['observed'] / t['pairs']) / t['observed'])
    return dict(se_boot=se_boot, se_binom=se_binom, raw=(se_boot / se_binom) ** 2,
                deff=max(1.0, (se_boot / se_binom) ** 2))


def histogram(values):
    h = np.histogram(np.asarray(values, float), bins=BINS)[0] if values else np.zeros(len(BINS) - 1, int)
    return {f'{lo}-{hi}': int(c) for lo, hi, c in zip(BINS, BINS[1:], h)}


def build_pairs():
    """Placed pairs per cell and language, with geometry only (pair = paragraph index and lag-1 index
    among continuation lines)."""
    C = load('count_gate', 'research/line_alignment/count.py')
    assert hashlib.sha256(C.ARCHIVE.read_bytes()).hexdigest() == C.ARCHIVE_SHA
    V2 = load('v2_filter', 'research/program/v2.py')
    sealed = V2.sealed_groups()
    LO = load('line_openings_run', 'research/line_openings/run.py')
    B = LO.B
    groups = B.page_groups()
    faces = {r['page']: r for r in csv.DictReader((ROOT / 'research/metadata_audit/faces.csv').open())}
    records = [json.loads(l) for l in (ROOT / 'research/results/H_records.jsonl').open()]
    for r in records:
        r['segs'] = LO.nonempty(r['segments'])
    open_page = lambda page: page in groups and page in faces and not V2.is_sealed(groups[page][0], sealed)
    paras = [p for p in LO.h_paragraphs(records, 'P0')
             if open_page(p[0]['page']) and faces[p[0]['page']]['currier_language_strict'] in ('A', 'B')]
    zf = zipfile.ZipFile(C.ARCHIVE)
    names = set(zf.namelist())
    placed, line_boxes = {}, {}
    audit = dict(pages=0, pages_without_file=0, degenerate_boxes=0, h_words=0, aligned_words=0)
    for page in sorted({p[0]['page'] for p in paras}):
        assert open_page(page)  # never open a held-out page's file
        audit['pages'] += 1
        member = f'data/{page}.xml'
        if member not in names:
            audit['pages_without_file'] += 1
            continue
        raw = [dict(x=int(w.get('x')), y=int(w.get('y')), width=int(w.get('width')), height=int(w.get('height')),
                    text=(w.text or '').strip()) for w in ET.fromstring(zf.read(member)).iter('word')]
        audit['degenerate_boxes'] += sum(1 for b in raw if b['width'] <= 0 or b['height'] <= 0)
        boxes = [b for b in raw if b['text'] and b['width'] > 0 and b['height'] > 0]
        h_words, owner = [], []
        for r in (r for r in records if r['page'] == page):
            for s, seg in enumerate(r['segs']):
                for k, w in enumerate(seg):
                    if w is not None:
                        h_words.append(w); owner.append((r, s, k))
        amap = C.align(h_words, boxes)
        audit['h_words'] += len(h_words); audit['aligned_words'] += len(amap)
        for i, (r, s, k) in enumerate(owner):
            if i in amap:
                box = boxes[amap[i]]
                placed[id(r), s, k] = box
                line_boxes.setdefault(id(r), []).append((s, box, h_words[i]))

    def gw(r):
        return float(np.mean([b['width'] / max(1, len(B.components(w, 'eva'))) for _, b, w in line_boxes[id(r)]]))

    cells = {L: dict(restart=[], under=[], control=[]) for L in 'AB'}
    counts = {L: dict(restart=dict(eligible=0, unplaced=0, order_abstain=0, vertical_abstain=0, band_abstain=0,
                                   stacked=0, unstacked=0),
                      primary=dict(eligible=0, unplaced=0, vertical_abstain=0, under_nothing=0, control=0,
                                   shifted_not_under=0)) for L in 'AB'}
    hist = {L: dict(restart_abs_delta=[], under_gap=[]) for L in 'AB'}
    for pi, p in enumerate(paras):
        page = p[0]['page']
        L = faces[page]['currier_language_strict']
        g = groups[page][0]
        cont = p[1:]
        # ---- restarts: checkpoint 37 section 4 pairs
        has2 = [LO.opening(r['segs'], 'eva', 1) is not None for r in cont]
        if sum(has2) >= 3:
            for i in range(len(cont) - 1):
                a, b = cont[i], cont[i + 1]
                if not (has2[i] and has2[i + 1]) or len(a['segs']) != len(b['segs']):
                    continue
                c = counts[L]['restart']; c['eligible'] += 1
                up, low = placed.get((id(a), 1, 0)), placed.get((id(b), 1, 0))
                if up is None or low is None:
                    c['unplaced'] += 1; continue
                ordered = all(box['x'] >= max((bb['x'] + bb['width'] for s, bb, _ in line_boxes[id(r)] if s == 0),
                                               default=-math.inf) for r, box in ((a, up), (b, low)))
                if not ordered:
                    c['order_abstain'] += 1; continue
                if low['y'] <= up['y']:
                    c['vertical_abstain'] += 1; continue
                d = (low['x'] - up['x']) / gw(a)
                hist[L]['restart_abs_delta'].append(abs(d))
                kind = 'stacked' if abs(d) <= STACK else ('band' if abs(d) <= ABSTAIN else 'unstacked')
                c['band_abstain' if kind == 'band' else kind] += 1
                cells[L]['restart'].append(dict(group=g, kind=kind, para=pi, i=i))
        # ---- primary pairs: lines under nothing and control
        has1 = [LO.opening(r['segs']) is not None for r in cont]
        if sum(has1) >= 3:
            for i in range(len(cont) - 1):
                a, b = cont[i], cont[i + 1]
                if not (has1[i] and has1[i + 1]):
                    continue
                c = counts[L]['primary']; c['eligible'] += 1
                up, low = placed.get((id(a), 0, 0)), placed.get((id(b), 0, 0))
                if up is None or low is None:
                    c['unplaced'] += 1; continue
                if low['y'] <= up['y']:
                    c['vertical_abstain'] += 1; continue
                w = gw(a)
                right = max(bb['x'] + bb['width'] for _, bb, _ in line_boxes[id(a)])
                if low['x'] < up['x'] - w or low['x'] > right + w:
                    gap = (up['x'] - low['x']) / w if low['x'] < up['x'] - w else (low['x'] - right) / w
                    c['under_nothing'] += 1
                    hist[L]['under_gap'].append(gap)
                    cells[L]['under'].append(dict(group=g, gap=gap, para=pi, i=i))
                elif abs(low['x'] - up['x']) / w < 1:
                    c['control'] += 1
                    cells[L]['control'].append(dict(group=g, para=pi, i=i))
                else:
                    c['shifted_not_under'] += 1
    hist = {L: {k: histogram(v) for k, v in h.items()} for L, h in hist.items()}
    return dict(cells=cells, counts=counts, hist=hist, audit=audit, v2sha=V2.SHA256, paras=paras, LO=LO,
                faces=faces, groups=groups, records=records)


def cell_pairs(cells, L, cell):
    if cell == 'restart':
        return [x for x in cells[L]['restart'] if x['kind'] == 'stacked']
    return cells[L][cell]


def structure(pairs):
    m = {}
    for x in pairs:
        m[x['group']] = m.get(x['group'], 0) + 1
    tot = sum(m.values())
    return dict(pairs=tot, folio_groups=len(m), sum_m2_over_sum_m=(sum(v * v for v in m.values()) / tot) if tot else None)


def chance_rates():
    lo = json.loads((ROOT / 'research/line_openings/results.json').read_text())
    out = {}
    for L in 'AB':
        s4 = lo['strata'][L]['section4']['lag1']
        out[L] = dict(restart=s4['expected'] / s4['pairs'], margin=T45[L]['expected'] / T45[L]['pairs'])
    return out


def simulate(n, q, de, rng):
    """n, q, de: dicts by language for one cell. Returns P(LR >= 10 | R = r) and P(LR <= 1/10 | R = 1)."""
    out = {}
    for truth in ('r', '1'):
        tot = np.zeros(SIMS)
        for L in 'AB':
            ne = int(round(n[L] / de[L]))
            if ne == 0:
                continue
            r = T45[L]['R']
            x = rng.binomial(ne, q[L] * (r if truth == 'r' else 1.0), SIMS)
            tot += x * math.log(r) + (ne - x) * math.log((1 - r * q[L]) / (1 - q[L]))
        out[truth] = float(np.mean(tot >= math.log(LR)) if truth == 'r' else np.mean(tot <= -math.log(LR)))
    return dict(p_correct_if_avoidance=out['r'], p_correct_if_none=out['1'],
                passes=bool(out['r'] >= POWER and out['1'] >= POWER))


def confusion(n, q, de, rng):
    """n[cell][L], q[cell][L]. Rows: true model; columns: assigned model or unresolved."""
    cellnames = ('restart', 'under')
    out = {}
    for true, flags in MODELS.items():
        ll = {m: np.zeros(SIMS) for m in MODELS}
        for ci, cell in enumerate(cellnames):
            for L in 'AB':
                ne = int(round(n[cell][L] / de[L]))
                if ne == 0:
                    continue
                r = T45[L]['R']
                x = rng.binomial(ne, q[cell][L] * (r if flags[ci] else 1.0), SIMS)
                for m, mf in MODELS.items():
                    p = q[cell][L] * (r if mf[ci] else 1.0)
                    ll[m] += x * math.log(p) + (ne - x) * math.log(1 - p)
        stack = np.vstack([ll[m] for m in MODELS])
        order = np.sort(stack, axis=0)
        best = np.argmax(stack, axis=0)
        clear = (order[-1] - order[-2]) >= math.log(LR)
        row = {m: float(np.mean(clear & (best == i))) for i, m in enumerate(MODELS)}
        row['unresolved'] = float(np.mean(~clear))
        out[true] = row
    return out


def main():
    assert platform.python_version() == '3.12.3' and np.__version__ == '2.4.6', 'locked environment required'
    G = build_pairs()
    cells, counts, hist, audit, v2sha = G['cells'], G['counts'], G['hist'], G['audit'], G['v2sha']
    de = {L: deff(L) for L in 'AB'}
    dv = {L: de[L]['deff'] for L in 'AB'}
    rates = chance_rates()
    q = dict(restart={L: rates[L]['restart'] for L in 'AB'}, under={L: rates[L]['margin'] for L in 'AB'},
             control={L: rates[L]['margin'] for L in 'AB'})
    n = {cell: {L: len(cell_pairs(cells, L, cell)) for L in 'AB'} for cell in ('restart', 'under', 'control')}
    rng = np.random.Generator(np.random.PCG64(SIM_SEED))
    gate = {cell: simulate(n[cell], q[cell], dv, rng) for cell in ('restart', 'under', 'control')}
    conf = confusion(n, q, dv, rng)
    struct = {cell: {L: structure(cell_pairs(cells, L, cell)) for L in 'AB'} for cell in ('restart', 'under', 'control')}
    res = dict(author="Flo's Lobster", stage='geometry', matches_computed=False,
               protocol='research/line_alignment_cells/PROTOCOL.md',
               environment=dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform()),
               v2_sha256=v2sha, sha256={p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in INPUTS},
               settings=dict(stack=STACK, abstain=ABSTAIN, lr=LR, power=POWER, sims=SIMS, seed=SIM_SEED,
                             effect_r={L: T45[L]['R'] for L in 'AB'}),
               alignment=audit, counts=counts, histograms=hist, cells=struct,
               chance_rates=rates, design_effect=de, gate=gate, confusion_matrix=conf,
               scored_cells=[c for c in ('restart', 'under') if gate[c]['passes']] + ['control'])
    print(json.dumps(res, sort_keys=True, indent=1, allow_nan=False))


if __name__ == '__main__':
    main()
