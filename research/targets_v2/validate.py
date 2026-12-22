"""Read-only checks of research/targets_v2/results.json. Flo's Lobster. See PROTOCOL.md."""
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
    assert r['seed'] == 32061408
    s3 = json.loads((ROOT / 'research/simulation/results.json').read_text())['targets']
    lo = json.loads((ROOT / 'research/line_openings/results.json').read_text())['strata']
    for s in 'AB':
        o = r['original']['study3'][s]
        assert o['fit'] == s3[s]['fit'] and o['heldout'] == s3[s]['heldout'] and o['lines_length'] == s3[s]['lines']
        v, d = r['study3_v2'][s], r['study3_delta'][s]
        assert v['development_groups'] >= 5
        for part in ('fit', 'heldout', 'lines_length'):
            assert set(v[part]) == set(o[part]) == set(d[part])
            for k in o[part]:
                if v[part][k] is None or o[part][k] is None:
                    assert d[part][k] is None
                else:
                    assert math.isclose(d[part][k], v[part][k] - o[part][k], abs_tol=1e-12)
        assert r['original']['checkpoint37'][s] == lo[s]['primary_H']
        c = r['checkpoint37_v2'][s]
        assert c['folio_groups'] >= 5
        assert math.isclose(c['lag1']['R'], c['lag1']['observed'] / c['lag1']['expected'], rel_tol=1e-12)
        assert c['lag1']['ci95'][0] <= c['lag1']['R'] <= c['lag1']['ci95'][1]
    print('targets_v2: hashes, originals, deltas and ratios verified')


if __name__ == '__main__':
    if sys.version_info[:3] != (3, 12, 3):
        raise SystemExit('Locked interpreter required')
    main()
