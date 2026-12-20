"""Read-only checks of research/zl_lag2/results.json. Flo's Lobster. See PROTOCOL.md."""
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def main():
    r = json.loads((HERE / 'results.json').read_text())
    for rel, h in r['sha256'].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == h, f'hash changed: {rel}'
    assert r['v2_sha256'] == 'c792a796455c18c33f74de8dc703b595ecc264f2f90cb2a7d59748310c4b9508'
    m1 = json.loads((ROOT / 'research/multilingual/results.json').read_text())['panels']
    for t in ('H', 'ZL'):
        for s in 'AB':
            p = r['panels'][t][s]
            assert p['groups'] >= 5 and len(p['lags']) == 5
            for l in p['lags']:
                o, w = l['observed'], l['within']
                assert math.isclose(l['prefix_excess_pp'], 100 * (o['prefix'] - w['prefix']) / o['n'], abs_tol=1e-12)
                assert math.isclose(l['prefix_oe'], o['prefix'] / w['prefix'], rel_tol=1e-12)
                assert math.isclose(l['suffix_excess_pp'], 100 * (o['suffix'] - w['suffix']) / o['n'], abs_tol=1e-12)
            lo, hi = p['lag2_prefix_range']
            assert lo <= hi
            m = p['m2']
            exc = [m['observed_prefix'][k] - m['local_prefix_sum'][k] / 19 for k in range(3)]
            assert math.isclose(m['c2_prefix_pp'], 100 * (exc[1] - (exc[0] + exc[2]) / 2) / m['n'], abs_tol=1e-12)
            if t == 'H':
                assert [l['observed'] for l in p['lags']] == m1[s]['H']['observed']
    d = r['decision']
    hb, zb = r['panels']['H']['B'], r['panels']['ZL']['B']
    assert d['h_lag2_prefix_excess_pp'] == hb['lags'][1]['prefix_excess_pp']
    assert d['zl_lag2_prefix_excess_pp'] == zb['lags'][1]['prefix_excess_pp']
    park = d['zl_lag2_prefix_excess_pp'] < d['h_lag2_prefix_excess_pp'] / 2 or d['zl_range'][0] <= 0 <= d['zl_range'][1]
    assert d['park'] == park
    print('zl_lag2: hashes, arithmetic, loader reproduction and decision verified')


if __name__ == '__main__':
    if sys.version_info[:3] != (3, 12, 3):
        raise SystemExit('Locked interpreter required')
    main()
