#!/usr/bin/env python3
"""Study T (checkpoint 36): where H and the Zandbergen-Landini transliteration disagree on prose,
and whether the Study 3 targets move under ZL. Implements research/transliteration/PROTOCOL.md.
Writes research/transliteration/results.json (counts and statistics only, no text). Flo's Lobster

  uv run python -B research/transliteration/run.py --raw-dir ~/.cache/voynich-transliterations"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
import argparse, collections as C, csv, hashlib, importlib.util, json, platform, re
import numpy as np


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


AS = _load('analyze_structure', 'research/analyze_structure.py')   # the parser that produced the H records
SC = _load('sim_score', 'research/simulation/score.py')            # Study 3 scoring, unchanged
FETCH = _load('zl_fetch', 'research/transliteration/fetch.py')
B = SC.B
SEED = 32061408
LETTER = re.compile(r'[a-z]\Z')
NAMED = ['a|o', 'r|s', 'o|y', 'a|y', 'k|t', 'c|s', 'c|e', 'e|h']
LOCUS = re.compile(r'^<(f[^.>]+)\.(\d+[a-z]?),([@+*=&~]?)([^>]+)>\s*(.*)')


# ------------------------------------------------------------------ parsing

def convert(body, version):
    """ZL markup -> H conventions (PROTOCOL 'Parsing ZL', steps 1-4). version: primary | alternative."""
    body = re.sub(r'<![^>]*>', '', body).replace('<%>', '').replace('<$>', '')
    pick = (lambda o: o[0]) if version == 'primary' else (lambda o: o[1] if len(o) > 1 else o[0])
    body = re.sub(r'\[([^\]]*)\]', lambda m: pick(m[1].split(':')), body)
    body = re.sub(r'\{([^}]*)\}', lambda m: m[1] if re.fullmatch('[a-z]+', m[1]) else '?', body)
    return re.sub(r'@\d+;?', '?', body)


def zl_records(path, version):
    out = []
    for line in path.read_text().splitlines():
        m = LOCUS.match(line)
        if m:
            page, num, mark, kind, body = m.groups()
            out.append(dict(page=page, line=num, marker=mark, kind=kind, raw=body,
                            segments=AS.clean(convert(body, version), 'split')))
    return out


def h_records():
    return [json.loads(l) for l in (ROOT / 'research/results/H_records.jsonl').open()]


def skeletons(records):
    """As battery.skeletons('eva'), from any record list."""
    faces = {r['page']: r for r in csv.DictReader((ROOT / 'research/metadata_audit/faces.csv').open())}
    groups = B.page_groups()
    lines, excluded = [], 0
    for r in records:
        if r['kind'][0] != 'P':
            continue
        segs = [[None if w is None else B.components(w, 'eva') for w in s] for s in r['segments'] if s]
        if not segs:
            continue
        if r['page'] not in groups or r['page'] not in faces:
            excluded += 1; continue
        g, f = groups[r['page']]
        lines.append(dict(page=r['page'], group=g, fold=f, marker=r['marker'],
                          language=faces[r['page']]['currier_language_strict'], segments=segs))
    sk = {'A': [l for l in lines if l['language'] == 'A'], 'B': [l for l in lines if l['language'] == 'B']}
    return sk, excluded


# ------------------------------------------------------------------ alignment

def align(a, b):
    """Minimum edit distance, unit costs; ties: match/substitution, deletion from a, insertion."""
    n, m = len(a), len(b)
    D = [list(range(m + 1))] + [[i] + [0] * m for i in range(1, n + 1)]
    for i in range(1, n + 1):
        ai, row, prev = a[i - 1], D[i], D[i - 1]
        for j in range(1, m + 1):
            row[j] = min(prev[j - 1] + (ai != b[j - 1]), prev[j] + 1, row[j - 1] + 1)
    i, j, out = n, m, []
    while i or j:
        if i and j and D[i][j] == D[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            out.append((a[i - 1], b[j - 1])); i -= 1; j -= 1
        elif i and D[i][j] == D[i - 1][j] + 1:
            out.append((a[i - 1], None)); i -= 1
        else:
            out.append((None, b[j - 1])); j -= 1
    return D[n][m], out[::-1]


def as_tokens(segments):
    return [['?' if t is None else t for t in s] for s in segments]


def as_string(segments):
    return '#'.join('.'.join(s) for s in as_tokens(segments))


def pair(x, y):
    return '|'.join(sorted((x, y)))


def spearman(x, y):
    def ranks(v):
        v = np.asarray(v, float); order = v.argsort(kind='mergesort'); r = np.empty(len(v))
        r[order] = np.arange(len(v))
        for val in np.unique(v):
            r[v == val] = r[v == val].mean()
        return r
    rx, ry = ranks(x), ranks(y)
    return float(np.corrcoef(rx, ry)[0, 1])


def disagreement(hrec, zrec, language):
    H = {(r['page'], r['line']): r for r in hrec if r['kind'][0] == 'P'}
    Z = {(r['page'], r['line']): r for r in zrec if r['kind'][0] == 'P'}
    loci = sorted(set(H) & set(Z), key=lambda k: (H[k]['source_line']))
    T = {s: dict(loci=0, identical=0, misaligned=0, h_glyphs=0, match=0, sub=C.Counter(), dele=C.Counter(), ins=C.Counter(),
                 hcount=C.Counter(), space_both=0, space_h_only=0, space_zl_only=0, h_tokens=0, tokens_same=0)
         for s in ('all', 'A', 'B')}
    for k in loci:
        strata = ['all'] + ([language[k[0]]] if language.get(k[0]) in ('A', 'B') else [])
        a, b = as_string(H[k]['segments']), as_string(Z[k]['segments'])
        d, al = align(a, b)
        bad = d > 0.5 * max(len(a), len(b), 1)
        ta = [t for s in as_tokens(H[k]['segments']) for t in s]
        tb = [t for s in as_tokens(Z[k]['segments']) for t in s]
        tal = None if bad else align(ta, tb)[1]
        for s in strata:
            t = T[s]; t['loci'] += 1; t['identical'] += a == b
            if bad:
                t['misaligned'] += 1; continue
            for x, y in al:
                xl, yl = x is not None and LETTER.match(x), y is not None and LETTER.match(y)
                if xl:
                    t['h_glyphs'] += 1; t['hcount'][x] += 1
                    if y == x: t['match'] += 1
                    elif yl: t['sub'][pair(x, y)] += 1
                    else: t['dele'][x] += 1
                elif yl:
                    t['ins'][y] += 1
                if x == '.' and y == '.': t['space_both'] += 1
                elif x == '.': t['space_h_only'] += 1
                elif y == '.': t['space_zl_only'] += 1
            for x, y in tal:
                if x is not None and x != '?':
                    t['h_tokens'] += 1; t['tokens_same'] += x == y
    out = {}
    for s, t in T.items():
        n = t['h_glyphs']; hc = t['hcount']
        rate = lambda p: 1000 * t['sub'][p] / max(1, sum(hc[g] for g in p.split('|')))
        out[s] = dict(loci=t['loci'], identical_lines=t['identical'], misaligned=t['misaligned'], aligned_h_glyphs=n,
                      matches=t['match'], substitutions=sum(t['sub'].values()), deletions=sum(t['dele'].values()),
                      insertions=sum(t['ins'].values()),
                      per_1000_h_glyphs=dict(agree=1000 * t['match'] / n, substitution=1000 * sum(t['sub'].values()) / n,
                                             deletion=1000 * sum(t['dele'].values()) / n, insertion=1000 * sum(t['ins'].values()) / n),
                      top_substitutions=[dict(pair=p, count=c, per_1000=rate(p)) for p, c in
                                         sorted(t['sub'].items(), key=lambda kv: (-kv[1], kv[0]))[:30]],
                      named=dict({p: dict(count=t['sub'][p], per_1000=rate(p)) for p in NAMED},
                                 i_indels=t['dele']['i'] + t['ins']['i'], n_indels=t['dele']['n'] + t['ins']['n'],
                                 e_indels=t['dele']['e'] + t['ins']['e']),
                      deletions_by_glyph=dict(sorted(t['dele'].items())), insertions_by_glyph=dict(sorted(t['ins'].items())),
                      spaces=dict(both=t['space_both'], h_only=t['space_h_only'], zl_only=t['space_zl_only']),
                      token_agreement=t['tokens_same'] / t['h_tokens'], h_certain_tokens=t['h_tokens'])
    return out, {s: T[s]['sub'] for s in T}


def zl_alternatives(zrec, language):
    out = {s: C.Counter() for s in ('all', 'A', 'B')}
    tokens = {s: 0 for s in out}
    for r in zrec:
        if r['kind'][0] != 'P':
            continue
        body = re.sub(r'<![^>]*>', '', r['raw'])
        strata = ['all'] + ([language[r['page']]] if language.get(r['page']) in ('A', 'B') else [])
        for opts in re.findall(r'\[([^\]]*)\]', body):
            key = '|'.join(sorted(set(opts.split(':'))))
            for s in strata:
                out[s][key] += 1
        n = sum('[' in tok for tok in re.split(r'[.,#]|<->|-', body))
        for s in strata:
            tokens[s] += n
    return out, tokens


# ------------------------------------------------------------------ targets

def targets(sk):
    return {s: dict(heldout={k: v for k, v in SC.heldout(sk[s], SEED % 2 ** 31).items()},
                    fit=SC.fit(sk[s]), lines=SC.line_lengths(sk[s]),
                    certain_tokens=B.certain_count(sk[s]), lines_n=len(sk[s])) for s in 'AB'}


def compare(base, other, hw):
    out = {}
    for s in 'AB':
        out[s] = {}
        for c in SC.COMPONENTS:
            a, b, w = base[s]['heldout'][c], other[s]['heldout'][c], hw[s][c]
            st = 'no interval' if w == 0 else ('robust' if abs(b - a) <= w else 'sensitive')
            out[s][c] = dict(base=a, other=b, difference=b - a, halfwidth=w, status=st)
        out[s]['fit'] = {f: dict(base=base[s]['fit'][f], other=other[s]['fit'][f], difference=other[s]['fit'][f] - base[s]['fit'][f])
                         for f in SC.FIT}
    return out


def compute(raw_dir):
    path = raw_dir / FETCH.NAME
    assert hashlib.sha256(path.read_bytes()).hexdigest() == FETCH.SHA256
    faces = {r['page']: r['currier_language_strict'] for r in csv.DictReader((ROOT / 'research/metadata_audit/faces.csv').open())}
    hrec = h_records()
    zp, za = zl_records(path, 'primary'), zl_records(path, 'alternative')
    sk_h = B.skeletons('eva'); sk_zp, ex_p = skeletons(zp); sk_za, ex_a = skeletons(za)
    study3 = json.loads((ROOT / 'research/simulation/results.json').read_text())
    hw = study3['halfwidths']
    t_h, t_zp, t_za = targets(sk_h), targets(sk_zp), targets(sk_za)
    for s in 'AB':
        assert t_h[s]['heldout'] == study3['targets'][s]['heldout'] and t_h[s]['fit'] == study3['targets'][s]['fit'], s
    dis, subs = disagreement(hrec, zp, faces)
    alts, alt_tokens = zl_alternatives(zp, faces)
    single = lambda k: re.fullmatch('[a-z]\\|[a-z]', k) is not None
    keys = sorted({k for k in alts['all'] if single(k)} | {k for k in subs['all'] if single(k)})
    rho = spearman([alts['all'][k] for k in keys], [subs['all'][k] for k in keys])
    zl_prose = sum(r['kind'][0] == 'P' for r in zp)
    return dict(
        authorship="Flo's Lobster", study='Study T / checkpoint 36',
        protocol_sha256=hashlib.sha256((HERE / 'PROTOCOL.md').read_bytes()).hexdigest(),
        zl=dict(file=FETCH.NAME, sha256=FETCH.SHA256, prose_lines=zl_prose, excluded_no_folio_group=dict(primary=ex_p, alternative=ex_a)),
        environment=dict(python=platform.python_version(), numpy=np.__version__),
        part1=dict(disagreement=dis,
                   zl_alternatives=dict(by_pair={s: dict(sorted(v.items(), key=lambda kv: (-kv[1], kv[0]))) for s, v in alts.items()},
                                        tokens_with_alternative=alt_tokens,
                                        spearman_alternatives_vs_substitutions=dict(rho=rho, pairs=len(keys)))),
        part2=dict(targets=dict(H=t_h, ZL_primary=t_zp, ZL_alternative=t_za),
                   ZL_primary_vs_H=compare(t_h, t_zp, hw), ZL_alternative_vs_primary=compare(t_zp, t_za, hw)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw-dir', type=Path, required=True)
    res = compute(ap.parse_args().raw_dir.expanduser().resolve())
    (HERE / 'results.json').write_text(json.dumps(res, sort_keys=True, indent=1) + '\n')
    for s in 'AB':
        print(s, {c: v['status'] for c, v in res['part2']['ZL_primary_vs_H'][s].items() if c != 'fit'})


if __name__ == '__main__':
    main()
