#!/usr/bin/env python3
"""Read-only validator for Study 3 (checkpoint 32). Writes nothing tracked.

  uv run python -B research/simulation/validate.py --work DIR

Flo's Lobster"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/signature')); sys.path.insert(0, str(HERE))
import argparse, collections as C, gzip, hashlib, json, math
import run as RUN   # first: research/signature has its own run.py
import battery as B
import generators as G
import score as SC
import report as REP


def close(a, b, path='', rel=1e-12):
    if isinstance(a, dict):
        assert a.keys() == b.keys(), path
        for k in a:
            close(a[k], b[k], f'{path}/{k}', rel)
    elif isinstance(a, list):
        assert len(a) == len(b), path
        for i, (x, y) in enumerate(zip(a, b)):
            close(x, y, f'{path}[{i}]', rel)
    elif isinstance(a, float) or isinstance(b, float):
        assert math.isclose(a, b, rel_tol=rel, abs_tol=1e-15), (path, a, b)
    else:
        assert a == b, (path, a, b)


def fixtures():
    sk = B.skeletons('eva')['B'][:300]
    fit = G.Fit(B.skeletons('eva')['B'])
    words = G.plaintext('French', 0, 40000)
    n = 0
    for fam in ['C1', 'C2a', 'C2c', 'C2b', 'C3', 'C4']:
        for K in (['K1', 'K2'] if fam != 'C4' else ['K1']):
            for p in ([0, 0.3] if fam != 'C4' else [0]):
                st = dict(p=p, h=6, K=K, eps=0) if fam != 'C4' else dict(h=4, eps=0)
                lines, log = G.generate(fam, st, sk, fit, words, G.seed_of('validate', fam, K, p))
                cb, T = log['codebook'], log['T']
                consumed = []
                for l, recs in zip(lines, log['lines']):
                    toks = [t for t in l['segments'][0] if t is not None]
                    assert len(toks) == len(recs)
                    by_word = C.OrderedDict()
                    prev_letter, word_first_prev = None, {}
                    for i, (tok, (wi, u, enc, rot)) in enumerate(zip(toks, recs)):
                        assert cb.decode(tok) == enc and G.rotate(u, rot) == enc          # round trip
                        if wi not in word_first_prev:
                            word_first_prev[wi] = toks[i - 1][-1] if i else None
                        pg = word_first_prev[wi]
                        if fam == 'C2b':
                            assert rot == (log['R'][pg] if pg is not None else 0)
                        if K == 'K1':
                            if fam == 'C2a':
                                assert tok == cb.core(enc, (T[pg] if pg is not None else 0) % 6)
                            if fam == 'C2c':
                                assert tok == cb.core(enc, (T[toks[i - 1][-1]] if i else 0) % 6)
                            if fam == 'C3':
                                assert tok == cb.core(enc, ((ord(prev_letter) - 97) if prev_letter else 0) % 6)
                        prev_letter = u[-1]
                        by_word.setdefault(wi, []).append(u)
                    consumed += [''.join(us) for us in by_word.values()]   # lines hold whole words only
                assert consumed == words[:len(consumed)]
                n += 1
    lines, log = G.generate('C5', dict(eps=0), sk, fit, words, G.seed_of('validate', 'C5'))
    stream = ''.join(g for l in lines for t in l['segments'][0] if t is not None for g in t)
    ref = ''.join(g for w in words for ch in w for g in log['codebook'].core(ch, 0))
    assert ref.startswith(stream) and all(len([t for t in l['segments'][0] if t is not None]) == G.capacity(s)
                                          for l, s in zip(lines, sk))
    for fam, st in [('N1', dict(c=.6, k=2, overlay=True)), ('N2', dict(lam=.5, overlay=False)), ('N3', dict(s=3, H=20, overlay=True))]:
        lines, _ = G.generate(fam, st, sk, fit, None, G.seed_of('validate', fam))
        assert all(len([t for t in l['segments'][0] if t is not None]) == G.capacity(s) for l, s in zip(lines, sk))
    return f'fixtures: {n} cipher round trips with rule checks and word-aligned layout; C5 stream; nonsemantic capacities'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--work', type=Path, required=True)
    args = ap.parse_args()
    checks = [fixtures()]
    res = json.loads((HERE / 'results.json').read_text())
    assert res['protocol_sha256'] == hashlib.sha256((HERE / 'PROTOCOL.md').read_bytes()).hexdigest()
    s2 = json.loads((ROOT / 'research/signature/results.json').read_text())['voynich']['eva']
    t = json.loads((ROOT / 'research/letter_stream/results.json').read_text())
    for s in 'AB':
        h = res['targets'][s]['heldout']
        assert h['H1_edge'] == s2[s]['held_out']['edge_gain'] and h['H3_start'] == s2[s]['held_out']['lines']['all']['line_start_jsd']
        assert h['H3_end'] == s2[s]['held_out']['lines']['all']['line_end_jsd']
        assert h['H11_fwd'] == t['T1']['eva'][s]['r_fwd'] and h['H11_bwd'] == t['T1']['eva'][s]['r_bwd']
        assert h['H12_both'] == t['T2'][s]['Voynich eva']['both']['fraction_removed']
        assert h['H12_left'] == t['T2'][s]['Voynich eva']['left']['fraction_removed']
    checks.append('protocol hash; Voynich targets H1, H3, H11, H12 equal the earlier studies exactly')
    runs = [json.loads(l) for l in gzip.decompress((HERE / 'runs.json.gz').read_bytes()).decode().splitlines()]
    assert len(runs) == len(RUN.jobs()) and {r['key'] for r in runs} == {RUN.key(j) for j in RUN.jobs()}
    groups = C.defaultdict(list)
    for r in runs:
        if r['replicate'] < RUN.REPLICATES:
            groups[f"{RUN.config_id(r['family'], r['settings'])}|{r['language']}|{r['stratum']}"].append(r)
    W = REP.halfwidths()
    for k, v in res['configs'].items():
        sm = REP.summarise(groups[k], res['targets'][v['stratum']], W[v['stratum']], bool(v['settings'].get('overlay')))
        assert sm['matches'] == v['matches'] and sm['reproduces'] == v['reproduces'], k
    checks.append(f"all {len(runs)} jobs present; match counts and verdicts of {len(res['configs'])} configurations reproduced from the raw runs")
    # interpretation verdicts recomputed from the per-configuration table, written from PROTOCOL.md
    sep = res['calibration1']['accuracy'] > .7
    for s in 'AB':
        ns = [v for v in res['configs'].values() if v['stratum'] == s and v['family'].startswith('N') and v['reproduces']]
        ns_miss = min((v['of'] - v['matches'] for v in ns), default=None)
        for fam in ['C1', 'C2a', 'C2c', 'C2b', 'C3', 'C4', 'C5']:
            cf = [v for v in res['configs'].values() if v['stratum'] == s and v['family'] == fam]
            best = {l: max(v['matches'] for v in cf if v['language'] == l) for l in RUN.LANGS}
            repro = any(v['reproduces'] for v in cf)
            fr, oth = best['French'], max(best[l] for l in RUN.LANGS if l != 'French')
            lose = (repro and oth >= fr) or (ns_miss is not None and ns_miss <= 19 - fr)
            gain = repro and sep and fr >= oth + 2
            want = 'French loses' if lose else 'French gains' if gain else 'no change'
            assert res['interpretation'][f'{fam}|{s}']['verdict'] == want, (fam, s)
    checks.append('interpretation verdicts recomputed independently from the configuration table')
    import supplement_c5_decodability as SUP
    sup = SUP.compute(args.work.resolve())
    assert json.dumps(sup, sort_keys=True, indent=1) + '\n' == SUP.OUT.read_text()
    import supplement_power as POW
    assert json.dumps(POW.compute(), sort_keys=True, indent=1) + '\n' == POW.OUT.read_text()
    checks.append('match-rule power supplement reproduced from runs.json.gz')
    checks.append(f"C5 decodability supplement reproduced ({sup['uniquely_decodable']}/{sup['runs']} codebooks uniquely decodable)")
    RUN.init(str(args.work.resolve()))
    picked = {}
    for r in runs:
        picked.setdefault(r['family'], r)
    for fam, r in sorted(picked.items()):
        job = (r['family'], r['settings'], r['language'], r['stratum'], r['replicate'])
        again = RUN.run_job(job)
        close({k: r[k] for k in ('fit', 'heldout', 'lines', 'seed')}, {k: again[k] for k in ('fit', 'heldout', 'lines', 'seed')})
    checks.append(f'deterministic rerun of one configuration per family ({len(picked)}) matches at 1e-12')
    print(json.dumps(dict(passed=True, checks=checks), indent=2))


if __name__ == '__main__':
    main()
