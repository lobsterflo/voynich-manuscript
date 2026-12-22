"""Read-only checks of geometry.json and results.json. Flo's Lobster. See PROTOCOL.md."""
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
V2_SHA = 'c792a796455c18c33f74de8dc703b595ecc264f2f90cb2a7d59748310c4b9508'


def hashes(r):
    for rel, h in r['sha256'].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == h, f'hash changed: {rel}'
    assert r['v2_sha256'] == V2_SHA


def reading(x, lr):
    return 'avoidance' if x >= math.log(lr) else ('none' if x <= -math.log(lr) else 'unresolved')


def check_geometry(g):
    hashes(g)
    assert g['matches_computed'] is False and g['stage'] == 'geometry'
    s = g['settings']
    for L in 'AB':
        c, p = g['counts'][L]['restart'], g['counts'][L]['primary']
        assert c['eligible'] == sum(c[k] for k in ('unplaced', 'order_abstain', 'vertical_abstain', 'band_abstain',
                                                   'stacked', 'unstacked'))
        assert p['eligible'] == sum(p[k] for k in ('unplaced', 'vertical_abstain', 'under_nothing', 'control',
                                                   'shifted_not_under'))
        assert g['cells']['restart'][L]['pairs'] == c['stacked']
        assert g['cells']['under'][L]['pairs'] == p['under_nothing']
        assert g['cells']['control'][L]['pairs'] == p['control']
        h = g['histograms'][L]
        assert sum(h['restart_abs_delta'].values()) == c['band_abstain'] + c['stacked'] + c['unstacked']
        assert sum(h['under_gap'].values()) == p['under_nothing']
        d = g['design_effect'][L]
        assert math.isclose(d['raw'], (d['se_boot'] / d['se_binom']) ** 2) and d['deff'] == max(1.0, d['raw'])
    for cell, v in g['gate'].items():
        assert v['passes'] == (v['p_correct_if_avoidance'] >= s['power'] and v['p_correct_if_none'] >= s['power'])
    assert g['scored_cells'] == [c for c in ('restart', 'under') if g['gate'][c]['passes']] + ['control']
    for row in g['confusion_matrix'].values():
        assert math.isclose(sum(row.values()), 1.0, abs_tol=1e-9)


def check_results(r, g):
    hashes(r)
    assert r['sha256']['research/line_alignment_cells/geometry.json'] == hashlib.sha256(
        (HERE / 'geometry.json').read_bytes()).hexdigest()
    assert r['scored_cells'] == g['scored_cells'] and 'under' not in r['results']
    lr = g['settings']['lr']
    for cell in r['scored_cells']:
        x = r['results'][cell]
        tot = 0.0
        for L in 'AB':
            s = x['strata'][L]
            assert s['pairs'] == g['cells'][cell][L]['pairs']
            assert math.isclose(s['R'], s['observed'] / s['expected'])
            assert math.isclose(s['log_lr'], s['log_lr_raw'] / g['design_effect'][L]['deff'])
            lo, hi = s['ci95']
            assert lo <= hi
            tot += s['log_lr']
        assert math.isclose(x['combined_log_lr'], tot) and x['reading'] == reading(tot, lr)
        z = x['zl_sensitivity']
        assert math.isclose(z['combined_log_lr'], sum(z['strata'][L]['log_lr'] for L in 'AB'))
        assert z['reading'] == reading(z['combined_log_lr'], lr)
        p = x['pooled']
        assert p['observed'] == sum(x['strata'][L]['observed'] for L in 'AB')
        assert math.isclose(p['R'], p['observed'] / p['expected'])
    assert r['control_passed'] == (r['results']['control']['reading'] == 'avoidance')
    rest = r['results']['restart']['reading']
    expect = {'none': 'restarts show no avoidance', 'avoidance': 'restarts show avoidance',
              'unresolved': 'restarts unresolved'}[rest]
    assert (expect in r['model_reading']) if r['control_passed'] else r['model_reading'].startswith('control failed')
    for kind in ('band', 'unstacked'):
        for L in 'AB':
            s = r['results']['restart_secondary'][kind][L]
            k = 'band_abstain' if kind == 'band' else 'unstacked'
            assert s['pairs'] == g['counts'][L]['restart'][k]


def main():
    g = json.loads((HERE / 'geometry.json').read_text())
    r = json.loads((HERE / 'results.json').read_text())
    check_geometry(g)
    check_results(r, g)
    print('line_alignment_cells: hashes, counts, gate and readings verified')


if __name__ == '__main__':
    if sys.version_info[:3] != (3, 12, 3):
        raise SystemExit('Locked interpreter required')
    main()
