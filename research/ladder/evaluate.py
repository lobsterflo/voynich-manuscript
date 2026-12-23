"""Solver ladder evaluation harness (strategy Step 2). Flo's Lobster. See PROTOCOL.md.

Synthetic ciphers only: no manuscript text and no held-out material is read.

A task is one solve. Its seed is a hash of its description, so every task is reproducible on its
own and the order or parallelism of execution cannot change any result. Timings are written to a
separate log and never enter the results.

  .venv/bin/python -I -B research/ladder/evaluate.py dev   <lang> <rung> <arm> <size> <rep> [kind] [model_lang]
  .venv/bin/python -I -B research/ladder/evaluate.py tasks <tasks.json> <out.json> <workers>   # any task list
  .venv/bin/python -I -B research/ladder/evaluate.py run   <results.json> <workers>            # the frozen evaluation
  .venv/bin/python -I -B research/ladder/evaluate.py recheck <results.json> <workers>          # determinism subset
"""
import functools
import hashlib
import importlib.util
import json
import math
import os
import platform
import sys
import time
from collections import Counter
from pathlib import Path
from random import Random

import numpy as np

sys.dont_write_bytecode = True
sys.modules.setdefault('ladder_evaluate', sys.modules[__name__])   # dev/thresholds.py reuses this module
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
LANGS = ['french', 'latin', 'latin_reduced', 'arabic', 'german_enhg', 'german_mhg', 'italian', 'occitan', 'hebrew']
SIZES = {'A': 11044, 'B': 22778}   # plaintext letters per challenge (Currier A and B token counts, ledger)
NOISE = 0.02
BAR = 0.90       # PLAN.md Study 4's accuracy bar; also the bar a calibrating solve must reach
PRIMARY_LANG = 'french'   # the Step 2 gate's language; the only one whose failed calibration stops the run
REPS = 5
# A derived panel is a transformed copy of another language's text: vowel-reduced Latin is Latin with
# a, e, i, o, u, y removed (vowel-only words dropped). The two share passages' underlying text, so
# development and evaluation are kept apart across both (review of 2a376a7).
LINKED = {'latin_reduced': 'latin'}


class FailClosed(Exception):
    """A precondition of the evaluation failed. Raised explicitly, so `python -O` cannot skip it."""


def require(cond, msg):
    if not cond:
        raise FailClosed(msg)


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


S = _load('ladder_solver', 'research/ladder/solver.py')
_PANELS = None


def panels():
    global _PANELS
    if _PANELS is None:
        _PANELS = _load('genre_panels', 'research/corpora/genre_panels/panels.py').load()
    return _PANELS


def seed_of(*parts):
    return int(hashlib.sha256('|'.join(map(str, parts)).encode()).hexdigest()[:12], 16)


def groups(lang):
    out = []
    for w in panels()[lang]:
        if w['group'] not in out:
            out.append(w['group'])
    return out


def alphabet(lang):
    return sorted({c for w in panels()[lang] for x in w['words'] for c in x})


@functools.lru_cache(maxsize=None)
def stream_of(lang, g):
    return tuple(x for w in panels()[lang] if w['group'] == g for x in w['words'])


@functools.lru_cache(maxsize=None)
def cum_letters(lang, g):
    """cum[i] = letters in the group's first i words."""
    return np.concatenate([[0], np.cumsum([len(x) for x in stream_of(lang, g)])])


def _cut(cum, start, need):
    """Smallest end such that words [start, end) hold at least `need` letters, or None."""
    e = int(np.searchsorted(cum, cum[start] + need, side='left'))
    return e if e < len(cum) else None


def family(lang):
    return LINKED.get(lang, lang)


def members(lang):
    return [x for x in LANGS if family(x) == family(lang)]


@functools.lru_cache(maxsize=None)
def source_index(lang, g):
    """For each word of the group's stream, its index in the stream of the language it derives from
    (identity for a language that derives from none). Checked against the panel, failing closed."""
    n = len(stream_of(lang, g))
    if lang not in LINKED:
        return np.arange(n)
    base = stream_of(LINKED[lang], g)
    removed = sys.modules['genre_panels'].REDUCED
    red = [''.join(c for c in w if c not in removed) for w in base]
    idx = np.array([i for i, r in enumerate(red) if r])
    require(len(idx) == n and all(red[i] == x for i, x in zip(idx, stream_of(lang, g))),
            f'{lang}/{g}: derived panel does not align with {LINKED[lang]}')
    return idx


def eval_uses(lang):
    """{group: number of evaluation replicates drawn from it}; replicate r uses group r mod G."""
    gs = groups(lang)
    out = {g: 0 for g in gs}
    for r in range(REPS):
        out[gs[r % len(gs)]] += 1
    return out


def _letters(lang, g, lo_src, hi_src):
    """Letters of the language's words whose source index lies in [lo_src, hi_src)."""
    src, cum = source_index(lang, g), cum_letters(lang, g)
    return int(cum[int(np.searchsorted(src, hi_src))] - cum[int(np.searchsorted(src, lo_src))])


def _slots(cum, lo, hi, uses):
    """[lo, hi) cut into `uses` consecutive ranges of about equal letters."""
    slots, s = [], lo
    share = int(cum[hi] - cum[lo]) // uses
    for k in range(uses):
        e = hi if k == uses - 1 else _cut(cum, s, share)
        slots.append((s, e))
        s = e
    return slots


@functools.lru_cache(maxsize=None)
def layout(lang):
    """{group: (dev block or None, (evaluation slots), (fresh slots))}, as word-index ranges (start, end).

    Development and evaluation never share text (22 December review of #44, point 5). The development
    block is the group's opening text, long enough to give every language of the family (a language
    and those derived from it) one B-size passage. A group reserves it only if, for every member, the
    rest still holds one B-size passage per evaluation replicate drawn from the group; otherwise the
    group serves evaluation only.

    Fresh text for the one solver revision the failure rule allows (review of 337a055, point 5): if,
    for every member, the rest holds two B-size passages per evaluation replicate drawn from the group,
    it is split in half at the family's source language's letter midpoint; evaluation takes the first
    half and the namespace `fresh` the second. Otherwise the group has no fresh text and evaluation
    takes the whole rest. Each part is cut into equal slots, one per replicate drawn from the group, so
    replicates that share a group share no text either. Boundaries are set in source words, so a
    derived language's parts line up with its source language's."""
    need, fam, root = SIZES['B'], members(lang), family(lang)
    out = {}
    for g, uses in eval_uses(lang).items():
        n_src = len(stream_of(root, g))
        dev_src = None                                   # end of the development block, in source words
        ends = [_cut(cum_letters(m, g), 0, need) for m in fam]
        if all(e is not None for e in ends):
            D = max(int(source_index(m, g)[e - 1]) + 1 for m, e in zip(fam, ends))
            if all(_letters(m, g, D, n_src) >= need * uses for m in fam):
                dev_src = D
        lo_src = dev_src or 0
        mid_src = None                                   # start of the fresh part, in source words
        if uses:
            rc = cum_letters(root, g)
            F = int(np.searchsorted(rc, (rc[lo_src] + rc[-1]) / 2, side='left'))
            if all(_letters(m, g, lo_src, F) >= need * uses and _letters(m, g, F, n_src) >= need * uses
                   for m in fam):
                mid_src = F
        src, cum, n = source_index(lang, g), cum_letters(lang, g), len(stream_of(lang, g))
        dev = (0, int(np.searchsorted(src, dev_src))) if dev_src is not None else None
        lo = dev[1] if dev else 0
        mid = int(np.searchsorted(src, mid_src)) if mid_src is not None else n
        slots = _slots(cum, lo, mid, uses) if uses else []
        fresh = _slots(cum, mid, n, uses) if uses and mid_src is not None else []
        for a, b in slots + fresh:
            require(cum[b] - cum[a] >= need, f'{lang}/{g}: a slot is smaller than a B-size passage')
        out[g] = (dev, tuple(slots), tuple(fresh))
    return out


def dev_groups(lang):
    return [g for g, (dev, _, _) in layout(lang).items() if dev is not None]


def fresh_reps(lang):
    """Replicates that have fresh text: replicate r draws on group r mod G, as in evaluation."""
    gs, lay = groups(lang), layout(lang)
    return [r for r in range(REPS) if lay[gs[r % len(gs)]][2]]


def passage(lang, size, rep, ns):
    """(group, start, end): word-index range of the challenge passage, at least SIZES[size] letters.
    Evaluation (and fresh) replicate r uses its evaluation (fresh) slot of group r mod G; development
    replicate r uses the development block of the r-th group that has one, and must not exceed their
    number."""
    lay = layout(lang)
    need = SIZES[size]
    if ns in ('eval', 'fresh'):
        require(0 <= rep < REPS, f'replicate {rep} outside 0-{REPS - 1}')
        gs = groups(lang)
        g = gs[rep % len(gs)]
        part = lay[g][1 if ns == 'eval' else 2]
        if not part:
            raise ValueError(f'{lang}: group {g} has no {ns} text (replicate {rep})')
        lo, hi = part[rep // len(gs)]
    elif ns == 'dev':
        dg = dev_groups(lang)
        if rep >= len(dg):
            raise ValueError(f'{lang}: development replicate {rep} has no fresh text ({len(dg)} development blocks)')
        g = dg[rep]
        lo, hi = lay[g][0]
    else:
        raise ValueError(f'unknown namespace {ns!r}')
    cum = cum_letters(lang, g)
    last = int(np.searchsorted(cum, cum[hi] - need, side='right')) - 1   # last start that fits before hi
    require(last >= lo, f'{lang}/{g}: range smaller than an {size}-size passage')
    s = Random(seed_of(ns, 'span', lang, size, rep)).randrange(lo, last + 1)
    e = _cut(cum, s, need)
    require(e is not None and e <= hi, f'{lang}/{g}: passage runs past its range')
    return g, s, e


def challenge(lang, size, rep, ns):
    """(group, words): the passage of passage() as a word list."""
    g, s, e = passage(lang, size, rep, ns)
    return g, list(stream_of(lang, g)[s:e])


def all_passages():
    """[(lang, ns, rep, size, group, start, end)] for every development, evaluation and fresh passage."""
    out = []
    for lang in LANGS:
        for ns, reps in (('eval', range(REPS)), ('dev', range(len(dev_groups(lang)))), ('fresh', fresh_reps(lang))):
            for rep in reps:
                for size in SIZES:
                    out.append((lang, ns, rep, size) + passage(lang, size, rep, ns))
    return out


def overlapping(spans):
    """Pairs of passages that must not share text but do. Spans are compared in source words, so a
    derived language's passages are checked against its source language's. Must be disjoint:
    passages of different namespaces (development, evaluation, fresh; any languages of a family), and
    two replicates of one language in one namespace. Allowed: the A- and B-size passages of one
    replicate, and passages of different languages of a family in one namespace."""
    keyed = {}
    for lang, ns, rep, size, g, s, e in spans:
        src = source_index(lang, g)
        keyed.setdefault((family(lang), g), []).append((lang, ns, rep, size, int(src[s]), int(src[e - 1]) + 1))
    bad = []
    for (fam, g), L in keyed.items():
        for i, a in enumerate(L):
            for b in L[i + 1:]:
                must = a[1] != b[1] or (a[0] == b[0] and a[2] != b[2])
                if must and not (a[5] <= b[4] or b[5] <= a[4]):
                    bad.append((fam, g, a, b))
    return bad


def check_passages():
    """Fail closed if any two passages that must be disjoint share text. Returns the number checked."""
    spans = all_passages()
    bad = overlapping(spans)
    require(not bad, f'passages share text: {bad[:3]}')
    return len(spans)


def model(lang, exclude_group):
    """The language's models, trained on every panel work outside exclude_group."""
    words = [x for w in panels()[lang] if w['group'] != exclude_group for x in w['words']]
    return S.Model(words, alphabet(lang))


def cipher_units(lang, arm, ns, seed):
    allw = [x for w in panels()[lang] for x in w['words']]
    if arm == 'mismatch':
        top = S.bigram_units(allw, 60)
        return sorted(Random(seed_of(ns, 'pairs', lang, seed)).sample(top, 30))
    return S.bigram_units(allw, 30)


def make(lang, rung, arm, size, rep, ns):
    """Build one genuine challenge: (group, tokens, truth)."""
    g, words = challenge(lang, size, rep, ns)
    seed = seed_of(ns, 'cipher', lang, rung, arm, size, rep)
    eps = NOISE if arm.endswith('noise') else 0.0
    if rung in (1, 2):
        freq = Counter(c for x in words for c in x)
        toks, truth = S.make_cipher(rung, words, seed, alphabet(lang), freq=freq, eps=eps,
                                    spaces=(arm != 'nospace'))
    else:
        units = cipher_units(lang, 'mismatch' if arm == 'mismatch' else 'own', ns, seed)
        toks, truth = S.make_cipher(3, words, seed, alphabet(lang), units=units, eps=eps)
    return g, toks, truth, seed


def shuffle_decoy(toks, seed):
    t = list(toks); Random(seed).shuffle(t)
    return t


def markov_decoy(toks, seed):
    """Same length, first-order Markov chain fitted to the cipher's own token sequence."""
    nxt = {}
    for a, b in zip(toks, toks[1:]):
        nxt.setdefault(a, []).append(b)
    rng = Random(seed)
    out = [toks[0]]
    while len(out) < len(toks):
        cand = nxt.get(out[-1])
        out.append(rng.choice(cand) if cand else rng.choice(toks))
    return out


def run_task(task):
    """task: dict(kind, lang, model_lang, rung, arm, size, rep, ns). Returns (result, seconds)."""
    t0 = time.time()
    lang, ml = task['lang'], task.get('model_lang', task['lang'])
    g, toks, truth, seed = make(lang, task['rung'], task['arm'], task['size'], task['rep'], task['ns'])
    kind = task['kind']
    if kind == 'shuffle':
        toks = shuffle_decoy(toks, seed + 1); truth = None
    elif kind == 'markov':
        toks = markov_decoy(toks, seed + 2); truth = None
    elif kind == 'wrong_language':
        truth = None
    m = model(ml, g)
    spaces = not (task['rung'] in (1, 2) and task['arm'] == 'nospace')
    dec, score, info = S.solve(m, task['rung'], toks, seed, spaces=spaces)
    n_tokens = len(toks)
    res = dict(task, challenge_group=g, tokens=n_tokens, joint_bits_per_token=round(score / n_tokens, 6),
               code=code_fingerprint(), **info)
    if truth is not None:
        res['token_accuracy'] = round(S.token_accuracy(dec, truth), 6)
        res['stream_accuracy'] = round(S.stream_accuracy(dec, truth), 6)
    return res, time.time() - t0


def task_id(t):
    return '/'.join(str(t.get(k, '')) for k in ('ns', 'kind', 'lang', 'model_lang', 'rung', 'arm', 'size', 'rep'))


ARMS = [(1, 'clean'), (2, 'clean'), (2, 'nospace'), (2, 'noise'), (3, 'clean'), (3, 'mismatch'), (3, 'noise')]
ARM_NAMES = {(1, 'clean'): 'R1', (2, 'clean'): 'R2', (2, 'nospace'): 'R2n', (2, 'noise'): 'R2e',
             (3, 'clean'): 'R3', (3, 'mismatch'): 'R3m', (3, 'noise'): 'R3e'}
PRIMARY = ['R1', 'R2', 'R3', 'R3e']
SECONDARY = ['R2n', 'R2e', 'R3m', 'R3_A']
# Same-language pairs: a partial recovery between them is a real recovery, not a false discovery,
# so they are run as a separate related-language diagnostic and never count as decoys (#52).
RELATED = {('latin', 'latin_reduced'), ('latin_reduced', 'latin'), ('german_enhg', 'german_mhg'),
           ('german_mhg', 'german_enhg')}
DECOY_KINDS = ('wrong_language', 'shuffle', 'markov')


def plan(ns='eval'):
    """The frozen task list (PROTOCOL.md). Evaluation only: development tasks are chosen per study, and
    the task list for the `fresh` passages is fixed only when a solver revision is re-frozen (some
    languages lack fresh text for some replicates)."""
    require(ns == 'eval', f'no frozen task list for namespace {ns!r}')
    T = []
    for lang in LANGS:
        for rung, arm in ARMS:
            for rep in range(REPS):
                T.append(dict(ns=ns, kind='genuine', lang=lang, model_lang=lang, rung=rung, arm=arm, size='B', rep=rep))
        for rep in range(REPS):
            T.append(dict(ns=ns, kind='genuine', lang=lang, model_lang=lang, rung=3, arm='clean', size='A', rep=rep))
        for ml in LANGS:
            if ml != lang:
                kind = 'related_language' if (lang, ml) in RELATED else 'wrong_language'
                T.append(dict(ns=ns, kind=kind, lang=lang, model_lang=ml, rung=3, arm='clean', size='B', rep=0))
        for kind in ('shuffle', 'markov'):
            T.append(dict(ns=ns, kind=kind, lang=lang, model_lang=lang, rung=3, arm='clean', size='B', rep=0))
    return T


def recheck_subset(ns='eval'):
    return [t for t in plan(ns) if t['lang'] == 'french' and t['rep'] == 0 and t['kind'] in ('genuine', 'shuffle')]


def arm_of(r):
    name = ARM_NAMES[(r['rung'], r['arm'])]
    return name + '_A' if r['size'] == 'A' else name


def summarise(results, tau, bar=0.90, need=4):
    """Arm passes, decoy acceptance, false-discovery rate and the Step 2 gate, from task results.
    Acceptance (joint score >= the model language's tau) is defined for rung 3 only: tau is a
    rung 3 threshold, and every decoy is a rung 3 solve. A rung 3 arm passes only if at least `need`
    replicates are both accurate (stream >= bar) and accepted; rungs 1-2 pass on accuracy (#52).
    A language without a threshold (failed calibration, review of 337a055 point 4) is reported, but
    acceptance is undefined for its model: its rung 3 arms, its decoys and related-language solves
    with its model are not judged (None), and it is not calibrated for Step 5."""
    require(PRIMARY_LANG in tau, f'no threshold for the primary language {PRIMARY_LANG}')
    acc = lambda r: r['joint_bits_per_token'] >= tau[r['model_lang']] if r['model_lang'] in tau else None
    arms = {}
    for r in results.values():
        if r['kind'] != 'genuine':
            continue
        a = arms.setdefault(r['lang'], {}).setdefault(arm_of(r), dict(stream=[], accepted=[]))
        a['stream'].append(r['stream_accuracy'])
        a['accepted'].append(acc(r) if r['rung'] == 3 else None)
    for lang, d in arms.items():
        for name, a in d.items():
            a['replicates'] = len(a['stream'])
            a['at_bar'] = sum(x >= bar for x in a['stream'])
            if name.startswith('R3') and lang not in tau:
                a['accepted_count'] = a['at_bar_and_accepted'] = a['passes'] = None
            elif name.startswith('R3'):
                a['accepted_count'] = sum(bool(x) for x in a['accepted'])
                a['at_bar_and_accepted'] = sum(x >= bar and bool(y) for x, y in zip(a['stream'], a['accepted']))
                a['passes'] = a['at_bar_and_accepted'] >= need
            else:
                a['passes'] = a['at_bar'] >= need
            a['min'], a['median'] = min(a['stream']), float(np.median(a['stream']))
    decoys = {ml: dict(solves=0, accepted=0 if ml in tau else None, accepted_tasks=[]) for ml in LANGS}
    related = {}
    for tid, r in results.items():
        if r['kind'] == 'related_language':
            related[tid] = dict(lang=r['lang'], model_lang=r['model_lang'], joint_bits_per_token=r['joint_bits_per_token'],
                                accepted=acc(r))
            continue
        if r['kind'] not in DECOY_KINDS:
            continue
        d = decoys[r['model_lang']]
        d['solves'] += 1
        if acc(r):
            d['accepted'] += 1; d['accepted_tasks'].append(tid)
    true_acc = sum(1 for r in results.values() if r['kind'] == 'genuine' and r['rung'] == 3
                   and acc(r) and r['stream_accuracy'] >= bar)
    false_acc = sum(d['accepted'] for d in decoys.values() if d['accepted'] is not None)
    coverage = dict(decoys_judged=sum(d['solves'] for d in decoys.values() if d['accepted'] is not None),
                    decoys_total=sum(d['solves'] for d in decoys.values()))
    per_lang = {}
    for lang in LANGS:
        if lang not in tau:
            per_lang[lang] = dict(threshold=False, primary_arms_pass=None, decoy_condition=None,
                                  primary_failures=[n for n in PRIMARY if arms[lang][n]['passes'] is False],
                                  secondary_failures=[n for n in SECONDARY if arms[lang][n]['passes'] is False],
                                  calibrated=False)
            continue
        prim = all(arms[lang][n]['passes'] for n in PRIMARY)
        per_lang[lang] = dict(threshold=True, primary_arms_pass=prim, decoy_condition=decoys[lang]['accepted'] == 0,
                              primary_failures=[n for n in PRIMARY if not arms[lang][n]['passes']],
                              secondary_failures=[n for n in SECONDARY if not arms[lang][n]['passes']],
                              calibrated=prim and decoys[lang]['accepted'] == 0)
    return dict(arms=arms, decoys=decoys, related_language=related, accepted_true_rung3=true_acc,
                accepted_false=false_acc,
                false_discovery_rate=false_acc / (false_acc + true_acc) if (false_acc + true_acc) else None,
                false_discovery_coverage=coverage, uncalibrated=sorted(set(LANGS) - set(tau)),
                languages=per_lang, step2_gate=per_lang[PRIMARY_LANG]['calibrated'])


CODE_FUNCTIONS = ('seed_of', 'groups', 'alphabet', 'stream_of', 'cum_letters', '_cut', 'family', 'members',
                  'source_index', 'eval_uses', '_letters', '_slots', 'layout', 'dev_groups', 'fresh_reps', 'passage', 'challenge', 'model',
                  'cipher_units', 'make', 'shuffle_decoy', 'markov_decoy', 'run_task')


@functools.lru_cache(maxsize=None)
def code_fingerprint():
    """SHA-256 of everything that determines a solve: solver.py, the panels' loader and audit, and the
    source of the functions and constants here that build challenges and run tasks. Every result
    carries it, and thresholds are valid only for the code that produced their calibrating runs."""
    import inspect
    h = hashlib.sha256()
    for rel in ('research/ladder/solver.py', 'research/corpora/genre_panels/panels.py',
                'research/corpora/genre_panels/audit.json'):
        h.update((ROOT / rel).read_bytes())
    for name in CODE_FUNCTIONS:
        h.update(inspect.getsource(inspect.unwrap(globals()[name])).encode())
    h.update(repr((LANGS, SIZES, NOISE, REPS, LINKED, ARMS)).encode())
    return h.hexdigest()


def check_threshold_record(lang, v, bar=BAR):
    """Fail closed on one language's threshold record, recomputing from its raw scores instead of
    trusting stored flags."""
    keys = ('genuine_clean', 'genuine_noise', 'shuffle', 'markov', 'tau', 'genuine_clean_stream', 'genuine_noise_stream')
    require(all(isinstance(v.get(k), (int, float)) and math.isfinite(v[k]) for k in keys),
            f'{lang}: missing or non-finite threshold input')
    require(min(v['genuine_clean_stream'], v['genuine_noise_stream']) >= bar,
            f'{lang}: threshold calibrated on a solve below the {bar} bar')
    g = min(v['genuine_clean'], v['genuine_noise'])
    x = max(v['shuffle'], v['markov'])
    require(g > x, f'{lang}: genuine score {g} does not exceed decoy score {x}')
    require(v['tau'] == round((g + x) / 2, 6), f'{lang}: tau is not the midpoint of its scores')


def _thresholds_module():
    if 'ladder_thresholds' not in sys.modules:
        _load('ladder_thresholds', 'research/ladder/dev/thresholds.py')
    return sys.modules['ladder_thresholds']


def load_thresholds(path=None):
    """{language: tau} from thresholds.json, for the calibrated languages only. Fails closed: the file
    must carry the current code fingerprint; every language must be either calibrated or listed as
    uncalibrated with reasons, never both; the primary language must be calibrated; each calibrated
    record must pass check_threshold_record(); and the file must equal what dev/thresholds.py computes
    from its recorded runs file, whose SHA-256 must match, so no threshold or uncalibrated entry can be
    edited by hand. The bar is this module's, never the file's."""
    doc = json.loads(Path(path or HERE / 'dev/results/thresholds.json').read_text())
    require(doc.get('code') == code_fingerprint(), 'thresholds were calibrated with other code; rerun the development solves')
    L, U = doc.get('languages', {}), doc.get('uncalibrated', {})
    require(isinstance(L, dict) and isinstance(U, dict), 'malformed thresholds file')
    require(not set(L) & set(U), 'a language is both calibrated and uncalibrated')
    require(sorted(set(L) | set(U)) == sorted(LANGS), 'thresholds file does not cover exactly the panel languages')
    require(all(isinstance(v, dict) and 'tau' not in v and isinstance(v.get('reasons'), list) and v['reasons']
                and all(isinstance(x, str) and x.strip() for x in v['reasons']) for v in U.values()),
            'an uncalibrated language lacks reasons or carries a threshold')
    require(PRIMARY_LANG in L, f'the primary language {PRIMARY_LANG} is uncalibrated')
    for lang, v in L.items():
        check_threshold_record(lang, v)
    T = _thresholds_module()
    require(isinstance(doc.get('runs'), str), 'thresholds file names no runs file')
    src = T.runs_path(doc['runs'])
    require(src.is_file() and hashlib.sha256(src.read_bytes()).hexdigest() == doc.get('runs_sha256'),
            'the runs file is missing or differs from the one the thresholds were computed from')
    try:
        again = T.document(src)
    except T.CalibrationError as e:
        raise FailClosed(f'thresholds do not recompute from their runs: {e}')
    same = lambda k: json.dumps(again[k], sort_keys=True) == json.dumps(doc.get(k), sort_keys=True)
    require(same('languages') and same('uncalibrated'), 'thresholds file differs from its recomputation from the runs file')
    return {k: v['tau'] for k, v in L.items()}


def _worker(task):
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    r, secs = run_task(task)
    return task_id(task), r, secs


EST = {(3, 'B'): 5, (3, 'A'): 3, (2, 'B'): 2, (1, 'B'): 1}


def run_many(tasks, workers):
    """Run tasks in a process pool. Returns ({task id: result}, {task id: seconds})."""
    import multiprocessing as mp
    results, timings = {}, {}
    order = sorted(tasks, key=lambda t: -EST.get((t['rung'], t['size']), 1))  # longest first
    with mp.get_context('spawn').Pool(workers, maxtasksperchild=4) as pool:
        for k, (tid, r, secs) in enumerate(pool.imap_unordered(_worker, order, chunksize=1), 1):
            results[tid] = r; timings[tid] = round(secs, 1)
            print(f'[{k}/{len(order)}] {tid} {secs:.0f}s', file=sys.stderr, flush=True)
    return dict(sorted(results.items())), dict(sorted(timings.items()))


if __name__ == '__main__':
    if platform.python_version() != '3.12.3' or np.__version__ != '2.4.6' or sys.flags.optimize:
        raise SystemExit('locked environment required, without -O')
    if sys.argv[1] == 'tasks':
        tasks = json.loads(Path(sys.argv[2]).read_text())
        workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4
        res, tim = run_many(tasks, workers)
        Path(sys.argv[3]).write_text(json.dumps(res, sort_keys=True, indent=1) + '\n')
        Path(sys.argv[3] + '.timings').write_text(json.dumps(tim, sort_keys=True, indent=1) + '\n')
    elif sys.argv[1] == 'run':
        # run <out.json> <workers>: the frozen evaluation
        out, workers = Path(sys.argv[2]), int(sys.argv[3])
        tau = load_thresholds()
        check_passages()
        res, tim = run_many(plan('eval'), workers)
        inputs = ['research/ladder/PROTOCOL.md', 'research/ladder/solver.py', 'research/ladder/evaluate.py',
                  'research/ladder/dev/thresholds.py', 'research/ladder/dev/results/thresholds.json',
                  json.loads((HERE / 'dev/results/thresholds.json').read_text())['runs'],
                  'research/corpora/genre_panels/panels.py', 'research/corpora/genre_panels/audit.json']
        doc = dict(author="Flo's Lobster", protocol='research/ladder/PROTOCOL.md',
                   environment=dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform()),
                   sha256={q: hashlib.sha256((ROOT / q).read_bytes()).hexdigest() for q in inputs},
                   thresholds=tau, tasks=res, summary=summarise(res, tau))
        out.write_text(json.dumps(doc, sort_keys=True, indent=1) + '\n')
        Path(str(out) + '.timings').write_text(json.dumps(tim, sort_keys=True, indent=1) + '\n')
    elif sys.argv[1] == 'recheck':
        # recheck <results.json> <workers>: rerun the determinism subset and compare byte for byte
        doc = json.loads(Path(sys.argv[2]).read_text())
        res, _ = run_many(recheck_subset('eval'), int(sys.argv[3]))
        same = {k: json.dumps(v, sort_keys=True) == json.dumps(doc['tasks'][k], sort_keys=True) for k, v in res.items()}
        print(json.dumps(dict(rechecked=len(same), identical=sum(same.values()), differing=[k for k, v in same.items() if not v]),
                         sort_keys=True, indent=1))
    elif sys.argv[1] == 'dev':
        lang, rung, arm, size, rep = sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5], int(sys.argv[6])
        kind = sys.argv[7] if len(sys.argv) > 7 else 'genuine'
        ml = sys.argv[8] if len(sys.argv) > 8 else lang
        r, secs = run_task(dict(ns='dev', kind=kind, lang=lang, model_lang=ml, rung=rung, arm=arm, size=size, rep=rep))
        r['seconds'] = round(secs, 1)
        print(json.dumps(r, sort_keys=True), flush=True)
