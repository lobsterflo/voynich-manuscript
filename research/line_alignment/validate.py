"""Read-only checks of research/line_alignment/results.json. Flo's Lobster. See PROTOCOL.md."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def main():
    r = json.loads((HERE / 'results.json').read_text())
    for rel, h in r['sha256'].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == h, f'hash changed: {rel}'
    assert r['v2_sha256'] == 'c792a796455c18c33f74de8dc703b595ecc264f2f90cb2a7d59748310c4b9508'
    ths = [str(t) for t in r['settings']['thresholds']]
    for L in ('A', 'B'):
        s = r['strata'][L]
        assert 0 <= s['usable_pairs'] <= s['eligible_pairs']
        counts = [s['displaced'][t] for t in ths]
        assert all(a >= b for a, b in zip(counts, counts[1:])) and counts[0] <= s['usable_pairs']
        assert s['under_nothing'] <= s['usable_pairs']
    for t in ths:
        assert r['displaced_both'][t] == r['strata']['A']['displaced'][t] + r['strata']['B']['displaced'][t]
    assert r['under_nothing_both'] == r['strata']['A']['under_nothing'] + r['strata']['B']['under_nothing']
    n1 = r['displaced_both']['1.0']
    assert r['gate'] == ('stop' if n1 < 150 else 'marginal' if n1 < 300 else 'proceed')
    a = r['alignment']
    assert a['aligned_words'] <= a['h_words']
    print('line_alignment: hashes, counts and gate verified')


if __name__ == '__main__':
    if sys.version_info[:3] != (3, 12, 3):
        raise SystemExit('Locked interpreter required')
    main()
