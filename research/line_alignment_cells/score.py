"""Issue #9 two-cell study, stage 2: scoring of the cells that passed the gate. Flo's Lobster.
See PROTOCOL.md.

Scores only the cells listed in the committed geometry.json (scored_cells). A cell that failed the
gate is never scored: its opening glyphs are not compared. Page files of held-out folio groups are
never opened (stage 1's build_pairs checks every page via research/program/v2.py).

  .venv/bin/python -I -B research/line_alignment_cells/score.py --raw-dir ~/.cache/voynich-transliterations > out.json
"""
import argparse
import collections
import hashlib
import importlib.util
import json
import math
import platform
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
INPUTS = ['research/line_alignment_cells/PROTOCOL.md', 'research/line_alignment_cells/geometry.py',
          'research/line_alignment_cells/geometry.json', 'research/line_alignment_cells/score.py',
          'research/line_alignment/count.py', 'research/line_alignment/sources/voynichese_data.zip',
          'research/line_openings/run.py', 'research/line_openings/results.json', 'research/program/v2.py',
          'research/results/H_records.jsonl', 'research/metadata_audit/faces.csv', 'research/transliteration/run.py']


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def para_q(vals):
    present = [v for v in vals if v is not None]
    n = len(present)
    if n < 2:
        return None
    return sum(c * (c - 1) for c in collections.Counter(present).values()) / (n * (n - 1))


def score(LO, Gm, G, L, pairs, value, r, deff, with_lr=True):
    """pairs: dicts with para, i (lag-1 index among continuation lines). value(record) -> opening or None."""
    paras = G['paras']
    idx = [k for k, p in enumerate(paras) if G['faces'][p[0]['page']]['currier_language_strict'] == L]
    pos = {k: j for j, k in enumerate(idx)}
    vals = [[value(rec) for rec in paras[k][1:]] for k in idx]
    pv = [(G['groups'][paras[k][0]['page']][0], v) for k, v in zip(idx, vals)]
    names = sorted({g for g, _ in pv}, key=str)
    want = {(pos[x['para']], x['i']) for x in pairs}
    res = LO.ratio(pv, names, pair_ok=lambda k, i, j: (k, i) in want)
    out = dict(pairs=res['pairs'], observed=res['observed'], expected=res['expected'], R=res['R'], ci95=res['ci95'])
    if with_lr:
        ll = 0.0
        for k, i in sorted(want):
            v = vals[k]
            if v[i] is None or v[i + 1] is None or sum(x is not None for x in v) < 3:
                continue
            q = para_q(v)
            ll += math.log(r) if v[i] == v[i + 1] else math.log((1 - r * q) / (1 - q))
        out['log_lr_raw'] = ll
        out['log_lr'] = ll / deff
    return out


def reading(log_lr, lr):
    return 'avoidance' if log_lr >= math.log(lr) else ('none' if log_lr <= -math.log(lr) else 'unresolved')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw-dir', required=True)
    args = ap.parse_args()
    assert platform.python_version() == '3.12.3' and np.__version__ == '2.4.6', 'locked environment required'
    geo = json.loads((HERE / 'geometry.json').read_text())
    assert geo['sha256']['research/line_alignment_cells/geometry.py'] == hashlib.sha256(
        (HERE / 'geometry.py').read_bytes()).hexdigest(), 'geometry.py changed after stage 1'
    scored = geo['scored_cells']
    assert scored == ['restart', 'control'], scored  # the cells that passed, as committed
    Gm = load('cells_geometry', 'research/line_alignment_cells/geometry.py')
    G = Gm.build_pairs()
    assert G['counts'] == geo['counts'], 'geometry does not reproduce stage 1'
    LO = G['LO']
    T = load('translit', 'research/transliteration/run.py')
    zpath = Path(args.raw_dir).expanduser() / T.FETCH.NAME
    assert hashlib.sha256(zpath.read_bytes()).hexdigest() == T.FETCH.SHA256, 'ZL file does not match the frozen hash'
    zmap = {}
    for r in T.zl_records(zpath, 'primary'):
        if r['kind'][0] == 'P':
            zmap[r['page'], r['line']] = LO.nonempty(r['segments'])
    lr, rr, de = geo['settings']['lr'], geo['settings']['effect_r'], {L: geo['design_effect'][L]['deff'] for L in 'AB'}

    def h_restart(rec):
        return LO.opening(rec['segs'], 'eva', 1)

    def h_primary(rec):
        return LO.opening(rec['segs'])

    def zl_restart(rec):
        z = zmap.get((rec['page'], rec['line']))
        if h_restart(rec) is None or z is None or len(z) != len(rec['segs']):
            return None
        return LO.opening(z, 'eva', 1)

    def zl_primary(rec):
        z = zmap.get((rec['page'], rec['line']))
        if h_primary(rec) is None or z is None:
            return None
        return LO.opening(z)

    cells = {L: G['cells'][L] for L in 'AB'}
    sets = dict(restart=(lambda L: [x for x in cells[L]['restart'] if x['kind'] == 'stacked'], h_restart, zl_restart),
                control=(lambda L: cells[L]['control'], h_primary, zl_primary))
    out = {}
    for cell in scored:
        pick, hv, zv = sets[cell]
        per = {L: score(LO, Gm, G, L, pick(L), hv, rr[L], de[L]) for L in 'AB'}
        assert all(per[L]['pairs'] == geo['cells'][cell][L]['pairs'] for L in 'AB')
        tot = sum(per[L]['log_lr'] for L in 'AB')
        zl = {L: score(LO, Gm, G, L, pick(L), zv, rr[L], de[L]) for L in 'AB'}
        ztot = sum(zl[L]['log_lr'] for L in 'AB')
        out[cell] = dict(strata=per, combined_log_lr=tot, combined_lr=math.exp(tot), reading=reading(tot, lr),
                         pooled=dict(observed=sum(per[L]['observed'] for L in 'AB'),
                                     expected=sum(per[L]['expected'] for L in 'AB')),
                         zl_sensitivity=dict(strata=zl, combined_log_lr=ztot, reading=reading(ztot, lr)))
        p = out[cell]['pooled']; p['R'] = p['observed'] / p['expected']
    # secondary, descriptive: restart pairs in the abstention band and unstacked
    out['restart_secondary'] = {kind: {L: score(LO, Gm, G, L, [x for x in cells[L]['restart'] if x['kind'] == kind],
                                                h_restart, rr[L], de[L], with_lr=False) for L in 'AB'}
                                for kind in ('band', 'unstacked')}
    control_ok = out['control']['reading'] == 'avoidance'
    rows = {('avoidance', 'none'): 'favours the all-block visual rule',
            ('none', 'avoidance'): 'favours the line-start sequence rule',
            ('none', 'none'): 'consistent with the margin-only visual rule',
            ('avoidance', 'avoidance'): 'looser or combined rule; unresolved'}
    rest = out['restart']['reading']
    if not control_ok:
        model_reading = 'control failed: no model reading'
    elif rest == 'none':
        model_reading = ('lines under nothing unscored (gate failed); restarts show no avoidance: disfavours the '
                         'all-block visual rule and the combined rule; line-start sequence vs margin-only visual unresolved')
    elif rest == 'avoidance':
        model_reading = ('lines under nothing unscored (gate failed); restarts show avoidance: disfavours the '
                         'line-start sequence and margin-only visual rules; all-block visual vs combined unresolved')
    else:
        model_reading = 'lines under nothing unscored (gate failed); restarts unresolved: no model reading'
    res = dict(author="Flo's Lobster", stage='scoring', protocol='research/line_alignment_cells/PROTOCOL.md',
               environment=dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform()),
               v2_sha256=G['v2sha'], zl_sha256=T.FETCH.SHA256,
               sha256={p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in INPUTS},
               scored_cells=scored, unscored_cells=['under'], results=out, control_passed=control_ok,
               model_reading=model_reading, reading_table=[dict(restarts=a, under_nothing=b, reading=v)
                                                         for (a, b), v in rows.items()])
    print(json.dumps(res, sort_keys=True, indent=1, allow_nan=False))


if __name__ == '__main__':
    main()
