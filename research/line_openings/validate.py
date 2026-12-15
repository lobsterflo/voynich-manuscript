#!/usr/bin/env python3
"""Read-only validator for the line-openings study (PROTOCOL.md, 'Implementation and validation').

  PYTHONDONTWRITEBYTECODE=1 uv run python -B research/line_openings/validate.py \
      --raw-dir ~/.cache/voynich-transliterations research/line_openings/results.json
  ... --fixtures-only          synthetic fixtures and unit checks, no manuscript data
  ... --rerun /tmp/fresh.json  also rerun the whole study to a fresh path and compare

Flo's Lobster"""
import sys
sys.dont_write_bytecode = True
import argparse, collections as C, itertools, json, math, random, re
from fractions import Fraction
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R

B = R.B
SE4 = 4          # "within error": four standard errors over a fixture's replicates


def mean_se(xs):
    xs = np.asarray(xs, float)
    return float(xs.mean()), float(xs.std(ddof=1) / math.sqrt(len(xs)))


# ====================================================================== unit checks

def brute(vals, d):
    """Exact expected lag-d matches by enumerating every permutation of the present values."""
    slots = [i for i, v in enumerate(vals) if v is not None]
    present = [vals[i] for i in slots]
    tot, cnt = Fraction(0), 0
    for perm in itertools.permutations(present):
        new = list(vals)
        for i, v in zip(slots, perm):
            new[i] = v
        tot += sum(1 for i in range(len(new) - d) if new[i] is not None and new[i + d] is not None and new[i] == new[i + d])
        cnt += 1
    return tot / cnt


def check_expectation():
    cases = [list('aabbc'), ['a', None, 'a', 'b', 'a'], [None, 'a', 'a', None, 'b', 'b', 'a'],
             ['a'], [None, None], ['a', 'a'], ['a', None, 'b'], list('abcabc'), ['q', 'q', 'q', None, 'o']]
    n = 0
    for vals in cases:
        for d in range(1, len(vals) + 2):
            _, _, _, e = R.para_counts(vals, d)
            assert abs(e - float(brute(vals, d))) < 1e-12, (vals, d, e)
            n += 1
    # off-diagonal expectation of the transition table
    vals = ['a', 'a', 'b', None, 'c', 'b', 'a']
    slots = [i for i, v in enumerate(vals) if v is not None]
    present = [vals[i] for i in slots]
    exp = C.Counter(); cnt = 0
    for perm in itertools.permutations(present):
        new = list(vals)
        for i, v in zip(slots, perm):
            new[i] = v
        for a, b in zip(new, new[1:]):
            if a is not None and b is not None:
                exp[a, b] += 1
        cnt += 1
    tt = R.transition_table([('g', vals)], min_expected=0.0)
    for cell in tt['off_diagonal']:
        assert abs(cell['expected'] - exp[cell['above'], cell['below']] / cnt) < 1e-12, cell
    for cell in tt['diagonal']:
        assert abs(cell['expected'] - exp[cell['glyph'], cell['glyph']] / cnt) < 1e-12, cell
    return f'expectation formulas equal brute force on {n} paragraph-lag cases and one transition table'


def check_paragraph_rules():
    rec = lambda page, marker, kind='P0', body='x', raw='x': dict(page=page, marker=marker, kind=kind, body=body, raw=raw)
    rs = [rec('f1r', '@'), rec('f1r', '+'), rec('f1r', '+', body='y<$>'), rec('f1r', '+'), rec('f1r', '+'),
          rec('f1r', '=', kind='Pt'), rec('f1r', '+'), rec('f1v', '+'), rec('f1v', '='), rec('f1v', '+'),
          rec('f1v', '+', kind='P1'), rec('f1v', '+', kind='P1')]
    runs = [len(p) for p in R.h_paragraphs(rs)]
    assert runs == [3, 2, 1, 1, 2], runs       # split after <$>, at another kind, at a page change, at '='
    assert [len(p) for p in R.h_paragraphs(rs, 'P1')] == [2]
    z = [rec('f1r', '@', raw='<%>a'), rec('f1r', '+', raw='b'), rec('f1r', '+', raw='c<$>'), rec('f1r', '+', raw='<%>d'),
         rec('f1r', '+', raw='e'), rec('f1r', '+', kind='L0', raw='lab'), rec('f1r', '+', raw='f'), rec('f1r', '+', raw='g<$>')]
    assert [len(p) for p in R.zl_paragraphs(z)] == [3, 2, 2]
    return 'paragraph rules: <$> split, kind change, page change, = run, ZL <%> and <$>'


def check_parsing():
    AS = R._load('analyze_structure_v', 'research/analyze_structure.py')
    op = lambda body: R.opening(R.nonempty(AS.clean(body, 'split')))
    assert op('fya!ys.ykal.ar') == 'f'
    assert op('%%%%%%%%lkeey.rar.ain') is None         # text missing at line start: no opening
    assert op('?okeey.dar') is None and op('!!!!daiin.ol') == 'd'
    assert op('{comment}shedy.qokal') == 's' and R.opening(R.nonempty(AS.clean('shedy.qokal', 'split')), 'coalesced') == 'sh'
    segs = R.nonempty(AS.clean('daiin.ol<->chedy.qokal', 'split'))
    assert R.opening(segs, 'eva', 1) == 'c' and len(segs) == 2
    assert R.slot_value(segs, 'token2') == 'o' and R.slot_value(segs, 'token3') == 'c'
    assert R.slot_value(segs, 'last_token_last_component') == 'l' and R.slot_value(segs, 'first_token_whole') == 'daiin'
    assert R.interior_tokens([['a', 'b', 'c', 'd', 'e'], ['f', 'g', 'h']]) == ['c', 'd', 'g']
    return 'layer parsing, opening, slot and interior-token definitions on hand-made rows'


def check_layouts():
    words = lambda: iter(['abc', 'de', 'fghij', 'k', 'lmnopqrs', 'tu', 'v', 'wx', 'yz'] * 5)
    sk = [[[['x', 'x', 'x', 'x']], [['x', None, 'x'], ['x']], [[None, 'x']], [['x', 'x', 'x', 'x', 'x', 'x']]]]
    w = R.lay('W', sk, words())[0]
    assert [r['open'] for r in w] == ['a', 'l', None, 'y'], w
    assert w[1]['toks'] == ['lmnopqrs', None, 'tu', 'v']
    e = R.lay('E', sk, words())[0]
    assert [r['open'] for r in e] == ['a', 'e', None, 'i'], e
    wa = R.lay('WA', sk, words())[0]
    # line 1 (cap 4): abc fits, de does not -> 3 letters; line 2 (cap 3): de (2), fghij does not fit;
    # line 3 (cap 1, first slot uncertain): fghij overflows an empty line; line 4 (cap 6): k, then lmnopqrs does not fit
    assert [(r['letters'], r['capacity']) for r in wa] == [(3, 4), (2, 3), (5, 1), (1, 6)], wa
    assert [r['open'] for r in wa] == ['a', 'd', None, 'k']
    zero = R.lay('WA', [[[[None]], [['x', 'x']]]], words())[0]
    assert zero[0]['letters'] == 0 and zero[1]['open'] == 'a'
    # planted control: pointer advances past used words
    laid = R.lay('W', [[[['x']], [['x']], [['x']], [['x']]]], iter(['ab', 'ac', 'ad', 'ae']))
    stream = iter(['ax', 'bq', 'ay', 'br', 'cs', 'ct'])
    n = R.plant(laid, stream, 'fixture', p=1.0)
    assert n == 2 and [r['open'] for r in laid[0]] == ['a', 'b', 'a', 'b'], (n, laid)
    assert next(stream) == 'cs'
    return 'layouts W, E and WA (overflow, zero capacity, uncertain first slot) and the planting pointer'


# ====================================================================== synthetic fixtures

GLY = list('odqsyctk')
SKEW = [0.24, 0.18, 0.15, 0.13, 0.10, 0.09, 0.06, 0.05]


def m1_text(rng, lengths, alpha, m0=SKEW, first=None, group=lambda i: i % 40):
    """Paragraphs of continuation lines from M1(alpha); `first` is an optional distribution for the
    first continuation line."""
    out = []
    for i, n in enumerate(lengths):
        vals, prev = [], None
        for j in range(n):
            if prev is None:
                g = rng.choices(GLY, first if (first and j == 0) else m0)[0]
            else:
                w = [p * (alpha if h == prev else 1.0) for h, p in zip(GLY, m0)]
                g = rng.choices(GLY, w)[0]
            vals.append(g); prev = g
        out.append((group(i), vals))
    return out


def fixture_1_merged_paragraphs():
    """Independent openings, distinct paragraph-first distribution: R ~ 1 under the protocol's rule,
    below 1 when paragraphs are merged as the marker-only rule does."""
    rng = random.Random('fixture1')
    first = [0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.44, 0.44]       # gallows-like openers t, k
    proto, merged = [], []
    for _ in range(40):
        paras = []
        for i in range(400):
            head = rng.choices(GLY, first)[0]
            paras.append((head, [rng.choices(GLY, SKEW)[0] for _ in range(3)]))
        proto.append(R.ratio_plain([(0, v) for _, v in paras]))
        blocks = []
        for k in range(0, 400, 4):
            vals = list(paras[k][1])
            for head, v in paras[k + 1:k + 4]:
                vals += [head] + v
            blocks.append((0, vals))
        merged.append(R.ratio_plain(blocks))
    (mp, sp), (mm, sm) = mean_se(proto), mean_se(merged)
    assert abs(mp - 1) <= SE4 * sp, (mp, sp)
    assert mm + SE4 * sm < 1, (mm, sm)
    return f'1 merged paragraphs: protocol rule R {mp:.3f} (se {sp:.3f}); marker-only rule R {mm:.3f} (se {sm:.3f})'


def fixture_2_short_paragraphs():
    """M1 with alpha = 0.4: R nearer 1 the shorter the paragraphs; fitted alpha the same within error
    for short and long paragraphs, and at or slightly above the planted factor."""
    rng = random.Random('fixture2')
    res = {}
    for n, k in ((3, 3000), (6, 1200), (30, 210)):
        rs, als = [], []
        for _ in range(20):
            t = m1_text(rng, [n] * k, 0.4)
            rs.append(R.ratio_plain(t)); als.append(R.alpha(R.lag1_pairs(t))['alpha'])
        res[n] = (mean_se(rs), mean_se(als))
    (r3, s3), (a3, t3) = res[3]; (r6, s6), _ = res[6]; (r30, s30), (a30, t30) = res[30]
    assert r3 - r6 > SE4 * math.hypot(s3, s6) and r6 - r30 > SE4 * math.hypot(s6, s30), res
    assert abs(a3 - a30) <= SE4 * math.hypot(t3, t30), res
    for a, t in ((a3, t3), (a30, t30)):
        assert 0.4 - SE4 * t <= a <= 0.5, (a, t)
    return (f'2 short paragraphs: R {r3:.3f} / {r6:.3f} / {r30:.3f} for n = 3 / 6 / 30; '
            f'alpha {a3:.3f} (n = 3) and {a30:.3f} (n = 30), planted 0.4')


def fixture_3_lag_identity():
    rng = random.Random('fixture3')
    worst = 0.0
    for _ in range(500):
        vals = [rng.choice('abcde') for _ in range(rng.randint(2, 12))]
        tot = 0.0
        for d in range(1, len(vals)):
            _, _, o, e = R.para_counts(vals, d)
            tot += o - e
        worst = max(worst, abs(tot))
    assert worst < 1e-9, worst
    return f'3 lag identity: sum over lags of observed minus expected is 0 (largest deviation {worst:.1e})'


def fixture_4_upper_line():
    """No avoidance, distinct distribution on the first continuation line: alpha with M0 from the
    lower lines is within error of 1."""
    rng = random.Random('fixture4')
    first = [0.02, 0.02, 0.02, 0.70, 0.06, 0.06, 0.06, 0.06]
    als = [R.alpha(R.lag1_pairs(m1_text(rng, [4] * 1500, 1.0, first=first)))['alpha'] for _ in range(20)]
    a, s = mean_se(als)
    assert abs(a - 1) <= SE4 * s, (a, s)
    return f'4 upper-line distribution: alpha {a:.3f} (se {s:.3f}) with no avoidance'


def fixture_5_addition_replacement():
    """An invented token language whose stems take some prefixes and may stand bare. Conditions 1-3
    of section 3 hold under addition; under replacement 1 and 2 hold and 3 fails."""
    rng = random.Random(11)
    PRE = list('qoydsl')
    onsets = ['k', 't', 'ch', 'sh', 'p', 'f', 'ck', 'ct', 'a', 'e', 'r', 'ol', 'ot', 'ok', 'al', 'ar']
    mids = ['ee', 'e', 'ai', 'o', 'a', 'eo', 'eee', 'oi']
    cores = sorted({o + m for o in onsets for m in mids})
    rng.shuffle(cores); cores = cores[:70]
    suf = ['dy', 'y', 'in', 'iin', 'r', 'l', 'n', 'm', 's', 'dal', 'dar', 'ey', 'ody', 'ol']
    allowed = {c: [p for p in PRE if rng.random() < 0.35] + ([''] if rng.random() < 0.8 else []) for c in cores}
    allowed = {c: v or [''] for c, v in allowed.items()}
    sufok = {c: [s for s in suf if rng.random() < .5] or ['y'] for c in cores}
    cw = [1 / (i + 1) ** .8 for i in range(len(cores))]

    def tok():
        c = rng.choices(cores, cw)[0]
        return rng.choice(allowed[c]) + c + rng.choice(sufok[c])
    START = list('dsy')
    comps = lambda t: B.components(t, 'coalesced')
    cell = lambda t: (comps(t)[0], min(len(comps(t)), 8))
    names = list(range(40))
    out = {}
    for mode in ('addition', 'replacement'):
        vocab = C.Counter(tok() for _ in range(30000))
        known = lambda s: vocab[s] >= 2

        def opener():
            t = tok()
            if mode == 'addition':
                return rng.choice(START) + t
            c = comps(t)
            return rng.choice([g for g in START if g != c[0]]) + ''.join(c[1:])
        ini = [t for t in (opener() for _ in range(6000)) if len(comps(t)) >= 3]
        inter = [t for t in (tok() for _ in range(40000)) if len(comps(t)) >= 3]
        sc = [(i % 40, cell(t), R.deletion_measures(t, known)) for i, t in enumerate(ini)]
        it = [(i % 40, cell(t), R.deletion_measures(t, known)) for i, t in enumerate(inter)]
        out[mode] = R.section3_reading(R.matched_contrasts(sc, it, names))
    a, r = out['addition'], out['replacement']
    assert a['condition_1'] and a['condition_2'] and a['condition_3'] and a['reading'] == 'addition', a
    assert r['condition_1'] and r['condition_2'] and not r['condition_3'], r
    return '5 addition and replacement: conditions 1-3 hold under addition; under replacement 1 and 2 hold, 3 fails'


def fixture_6_pages_differ():
    """Page-specific opening distributions with M1 inside pages: the stratum-wide alpha exceeds the
    planted one, R_1 falls below the band simulated from that alpha, and R_2 lies inside the band
    simulated with alpha_sim."""
    rng = random.Random('fixture6')
    planted, texts = 0.4, 8
    als, below, inside = [], 0, 0
    for t in range(texts):
        paras = []
        for page in range(40):
            w = [p * (4.0 if rng.random() < 0.25 else 1.0) for p in SKEW]
            m0 = [x / sum(w) for x in w]
            paras += m1_text(rng, [6] * 8, planted, m0=m0, group=lambda i, page=page: page)
        names = sorted({g for g, _ in paras})
        prof = R.lag_profile(paras, names, f'fixture6/{t}', sims=100)
        als.append(prof['fitted_alpha'])
        model = R.Models(R.lag1_pairs(paras))
        draw = model.sampler('M1')
        r1 = [R.ratio_plain(R.simulate(paras, draw, rng), 1) for _ in range(100)]
        below += prof['observed'][1]['R'] < B.ci(r1)[0]
        lo, hi = prof['simulated'][2]['band95']
        inside += lo <= prof['observed'][2]['R'] <= hi
    a, s = mean_se(als)
    assert a - SE4 * s > planted, (a, s)
    assert below >= texts - 1 and inside >= texts - 2, (below, inside)
    return (f'6 pages that differ: stratum-wide alpha {a:.3f} against planted {planted}; R_1 below the fitted-alpha band '
            f'in {below} of {texts} texts; R_2 inside the alpha_sim band in {inside} of {texts}')


def fixtures():
    out = [check_expectation(), check_paragraph_rules(), check_parsing(), check_layouts()]
    for f in (fixture_1_merged_paragraphs, fixture_2_short_paragraphs, fixture_3_lag_identity, fixture_4_upper_line,
              fixture_5_addition_replacement, fixture_6_pages_differ):
        out.append('fixture ' + f())
    return out


# ====================================================================== checks on the results

def independent_counts(D, lang, value, builder=None, records=None, kind='P0', d=1, pair_ok=None):
    """Observed matches, pairs and exact expectation (as a Fraction) with code that shares nothing
    with run.para_counts or run.ratio."""
    records = D.H if records is None else records
    builder = builder or R.h_paragraphs
    obs = pairs = 0
    exp = Fraction(0)
    for p in builder(records, kind):
        page = p[0]['page']
        if page not in D.faces or not D.open_page(page) or D.lang(page) != lang:
            continue
        cont = p[1:]
        vals = [value(r) for r in cont]
        have = [v for v in vals if v is not None]
        if len(have) < 3:
            continue
        same = sum(Fraction(c * (c - 1)) for c in C.Counter(have).values()) / (len(have) * (len(have) - 1))
        for i in range(len(vals) - d):
            if vals[i] is None or vals[i + d] is None:
                continue
            if pair_ok is not None and not pair_ok(cont[i], cont[i + d]):
                continue
            pairs += 1
            obs += vals[i] == vals[i + d]
            exp += same
    return obs, pairs, exp


def same_counts(entry, got, label):
    obs, pairs, exp = got
    assert entry['observed'] == obs and entry['pairs'] == pairs, (label, entry['observed'], obs, entry['pairs'], pairs)
    assert abs(entry['expected'] - float(exp)) < 1e-9, (label, entry['expected'], float(exp))


def check_results(path, raw_dir):
    res = json.loads(Path(path).read_text())
    notes = []
    # input hashes
    for p, h in res['sha256'].items():
        assert R.sha(R.ROOT / p) == h, f'hash changed: {p}'
    D = R.Data(raw_dir)                       # asserts the ZL hash and, through seal.py, the sealed hash
    assert res['zl_sha256'] == D.zl_sha
    notes.append(f"{len(res['sha256'])} input hashes, the ZL hash and the sealed-set hash")
    # no per-page or per-group entries; strata have at least 5 unsealed folio groups
    def walk(x, trail=()):
        if isinstance(x, dict):
            for k, v in x.items():
                assert not re.fullmatch(r'f\d+[rv]\d*', str(k)), f'page-level key {k}'
                walk(v, trail + (k,))
        elif isinstance(x, list):
            for v in x:
                walk(v, trail)
        elif isinstance(x, str):
            assert not re.fullmatch(r'f\d+[rv]\d*', x), f'page id in output: {x}'
    walk({k: v for k, v in res.items() if k != 'sha256'})
    for L in 'AB':
        for name, cell in res['strata'][L]['strata'].items():
            assert cell['folio_groups'] >= 5 and cell['lag1']['pairs'] >= 150, (L, name)
    notes.append('no per-page or per-group output; every reported stratum has at least 5 unsealed folio groups')

    zmap = {(r['page'], r['line']): r for r in D.ZL['primary'] if r['kind'][0] == 'P'}
    zalt = {(r['page'], r['line']): r for r in D.ZL['alternative']}
    n = 0
    for L in 'AB':
        S = res['strata'][L]
        h = lambda r: R.opening(r['segs'])
        same_counts(S['primary_H']['lag1'], independent_counts(D, L, h), 'primary')
        same_counts(S['coalesced_H']['lag1'], independent_counts(D, L, lambda r: R.opening(r['segs'], 'coalesced')), 'coalesced')
        for d in R.LAGS:
            same_counts(S['lag_profile']['observed'][str(d)], independent_counts(D, L, h, d=d), f'lag {d}')
        for what in R.SLOTS:
            same_counts(S['slot_profile'][what], independent_counts(D, L, lambda r: R.slot_value(r['segs'], what)), what)
        zl = lambda r: (R.opening(zmap[r['page'], r['line']]['segs'])
                        if h(r) is not None and (r['page'], r['line']) in zmap else None)
        same_counts(S['ZL_on_H_paragraphs']['layer']['lag1'], independent_counts(D, L, zl), 'ZL on H')
        same_counts(S['ZL_own_paragraphs']['layer']['lag1'],
                    independent_counts(D, L, h, R.zl_paragraphs, D.ZL['primary']), 'ZL own')
        same_counts(S['ZL_own_paragraphs']['alternative_version']['lag1'],
                    independent_counts(D, L, lambda r: R.opening(zalt[r['page'], r['line']]['segs']),
                                       R.zl_paragraphs, D.ZL['primary']), 'ZL alternative')
        for code in 'FC':
            lay = D.layers[code]
            lv = lambda r: (R.opening(lay[r['page'], r['line'], r['kind']])
                            if h(r) is not None and (r['page'], r['line'], r['kind']) in lay else None)
            same_counts(S[code + '_layer']['layer']['lag1'], independent_counts(D, L, lv), code)
        same_counts(S['section4']['lag1'],
                    independent_counts(D, L, lambda r: R.opening(r['segs'], 'eva', 1),
                                       pair_ok=lambda a, b: len(a['segs']) == len(b['segs'])), 'section 4')
        n += 14 + len(R.SLOTS)
        # permutation mean against the exact expectation
        for key in ('primary_H',):
            pm = S[key]['permutation']
            assert abs(pm['permutation_mean'] - pm['exact_expectation']) <= SE4 * pm['permutation_sd'] / math.sqrt(pm['permutations']), (L, pm)
        pm = S['ZL_own_paragraphs']['layer']['permutation']
        assert abs(pm['permutation_mean'] - pm['exact_expectation']) <= SE4 * pm['permutation_sd'] / math.sqrt(pm['permutations']), (L, pm)
        # layout capacities and paragraph counts; planted control's replacement count
        H = R.stratum_paras(D, D.H, R.h_paragraphs, L, h)
        skeleton = [[r['segs'] for r in p] for _, _, _, p in H]
        assert S['layout']['lines'] == sum(map(len, skeleton)) and S['primary_H']['paragraphs'] == len(skeleton)
        works = R.corpus('French')
        stream = R.word_stream(works, f'French/W/{L}/0')
        laid = R.lay('W', skeleton, stream)
        assert sum(t is not None for rows in laid for row in rows for t in row['toks']) == S['layout']['certain_slots']
        assert R.plant(laid, stream, L) == S['positive_control']['replacements'], L
        wa = R.lay('WA', skeleton, R.word_stream(works, f'French/WA/{L}/0'))
        for rows, para in zip(wa, skeleton):
            for row, segs in zip(rows, para):
                cap = sum(t is not None for t in R.flat(segs))
                assert row['capacity'] == cap and (row['letters'] <= cap or cap == 0 or row['letters'] > 0)
    notes.append(f'{n} observed and expected match counts recomputed independently; permutation means within '
                 f'{SE4} Monte Carlo standard errors of the exact expectations; layouts and planted control reproduced')
    return res, notes


def compare(a, b, tol=1e-12, trail='results'):
    if isinstance(a, dict):
        assert isinstance(b, dict) and set(a) == set(b), trail
        for k in a:
            compare(a[k], b[k], tol, f'{trail}/{k}')
    elif isinstance(a, list):
        assert isinstance(b, list) and len(a) == len(b), trail
        for i, (x, y) in enumerate(zip(a, b)):
            compare(x, y, tol, f'{trail}[{i}]')
    elif isinstance(a, float) or isinstance(b, float):
        assert a == b or abs(a - b) <= tol * max(abs(a), abs(b), 1e-300), (trail, a, b)
    else:
        assert a == b, (trail, a, b)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw-dir', type=Path)
    ap.add_argument('--fixtures-only', action='store_true')
    ap.add_argument('--rerun', type=Path, help='fresh path for a full rerun to compare with')
    ap.add_argument('results', type=Path, nargs='?')
    a = ap.parse_args()
    notes = fixtures()
    if not a.fixtures_only:
        res, more = check_results(a.results, a.raw_dir)
        notes += more
        if a.rerun:
            fresh = R.study(a.raw_dir)
            with a.rerun.open('x') as out:
                json.dump(fresh, out, indent=1, sort_keys=True, allow_nan=False)
                out.write('\n')
            same_bytes = a.rerun.read_bytes() == a.results.read_bytes()
            if not same_bytes:
                x, y = json.loads(a.rerun.read_text()), res
                x['environment'].pop('platform'); y['environment'].pop('platform')
                compare(x, y)
            notes.append('full rerun ' + ('byte-identical' if same_bytes else 'equal within 1e-12 relative (another platform)'))
    for n in notes:
        print('ok:', n)
    print('PASS')


if __name__ == '__main__':
    main()
