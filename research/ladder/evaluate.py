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
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
LANGS = ['french', 'latin', 'latin_reduced', 'arabic', 'german_enhg', 'german_mhg', 'italian', 'occitan', 'hebrew']
SIZES = {'A': 11044, 'B': 22778}   # plaintext letters per challenge (Currier A and B token counts, ledger)
NOISE = 0.02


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


def eval_uses(lang):
    """{group: number of evaluation replicates drawn from it}; replicate r uses group r mod G."""
    gs = groups(lang)
    out = {g: 0 for g in gs}
    for r in range(REPS):
        out[gs[r % len(gs)]] += 1
    return out


@functools.lru_cache(maxsize=None)
def layout(lang):
    """{group: (dev block or None, [evaluation slots])}, as word-index ranges (start, end).

    Development and evaluation never share text (22 December review of #44, point 5). A group whose
    word stream holds at least one B-size passage for development plus one per evaluation replicate
    drawn from it reserves its first B-size passage as the development block. A smaller group has no
    development block and serves evaluation only. The rest of the group is cut into equal slots, one
    per evaluation replicate, so replicates that share a group share no text either."""
    out = {}
    need = SIZES['B']
    for g, uses in eval_uses(lang).items():
        cum = cum_letters(lang, g)
        n = len(cum) - 1
        dev = (0, _cut(cum, 0, need)) if cum[-1] >= need * (1 + uses) else None
        lo = dev[1] if dev else 0
        share = int(cum[-1] - cum[lo]) // uses
        slots, s = [], lo
        for k in range(uses):
            e = n if k == uses - 1 else _cut(cum, s, share)
            slots.append((s, e))
            s = e
        for a, b in slots:
            assert cum[b] - cum[a] >= need, ('slot smaller than a B-size passage', lang, g)
        out[g] = (dev, tuple(slots))
    return out


def dev_groups(lang):
    return [g for g, (dev, _) in layout(lang).items() if dev is not None]


def passage(lang, size, rep, ns):
    """(group, start, end): word-index range of the challenge passage, at least SIZES[size] letters.
    Evaluation replicate r uses its slot of group r mod G; development replicate r uses the
    development block of the r-th group that has one, and must not exceed their number."""
    lay = layout(lang)
    need = SIZES[size]
    if ns == 'eval':
        gs = groups(lang)
        g = gs[rep % len(gs)]
        lo, hi = lay[g][1][rep // len(gs)]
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
    assert last >= lo, ('range smaller than the passage', lang, g, size)
    s = Random(seed_of(ns, 'span', lang, size, rep)).randrange(lo, last + 1)
    e = _cut(cum, s, need)
    assert e is not None and e <= hi
    return g, s, e


def challenge(lang, size, rep, ns):
    """(group, words): the passage of passage() as a word list."""
    g, s, e = passage(lang, size, rep, ns)
    return g, list(stream_of(lang, g)[s:e])


def check_passages():
    """Fail closed: development and evaluation passages share no text, and evaluation replicates
    drawn from one group share no text. The A- and B-size passages of one replicate may overlap.
    Returns the number of passages checked."""
    spans = {}
    for lang in LANGS:
        for ns, reps in (('eval', range(REPS)), ('dev', range(len(dev_groups(lang))))):
            for rep in reps:
                for size in SIZES:
                    g, s, e = passage(lang, size, rep, ns)
                    spans.setdefault((lang, g), []).append((ns, rep, size, s, e))
    for (lang, g), L in spans.items():
        for i, a in enumerate(L):
            for b in L[i + 1:]:
                if a[:2] != b[:2]:
                    assert a[4] <= b[3] or b[4] <= a[3], f'passages share text: {lang} {g} {a} {b}'
    return sum(len(L) for L in spans.values())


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
    res = dict(task, challenge_group=g, tokens=n_tokens, joint_bits_per_token=round(score / n_tokens, 6), **info)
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
REPS = 5
# Same-language pairs: a partial recovery between them is a real recovery, not a false discovery,
# so they are run as a separate related-language diagnostic and never count as decoys (#52).
RELATED = {('latin', 'latin_reduced'), ('latin_reduced', 'latin'), ('german_enhg', 'german_mhg'),
           ('german_mhg', 'german_enhg')}
DECOY_KINDS = ('wrong_language', 'shuffle', 'markov')


def plan(ns='eval'):
    """The frozen task list (PROTOCOL.md)."""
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
    replicates are both accurate (stream >= bar) and accepted; rungs 1-2 pass on accuracy (#52)."""
    arms = {}
    for r in results.values():
        if r['kind'] != 'genuine':
            continue
        a = arms.setdefault(r['lang'], {}).setdefault(arm_of(r), dict(stream=[], accepted=[]))
        a['stream'].append(r['stream_accuracy'])
        a['accepted'].append(r['joint_bits_per_token'] >= tau[r['model_lang']] if r['rung'] == 3 else None)
    for lang, d in arms.items():
        for name, a in d.items():
            a['replicates'] = len(a['stream'])
            a['at_bar'] = sum(x >= bar for x in a['stream'])
            if name.startswith('R3'):
                a['accepted_count'] = sum(bool(x) for x in a['accepted'])
                a['at_bar_and_accepted'] = sum(x >= bar and bool(y) for x, y in zip(a['stream'], a['accepted']))
                a['passes'] = a['at_bar_and_accepted'] >= need
            else:
                a['passes'] = a['at_bar'] >= need
            a['min'], a['median'] = min(a['stream']), float(np.median(a['stream']))
    decoys = {ml: dict(solves=0, accepted=0, accepted_tasks=[]) for ml in LANGS}
    related = {}
    for tid, r in results.items():
        if r['kind'] == 'related_language':
            related[tid] = dict(lang=r['lang'], model_lang=r['model_lang'], joint_bits_per_token=r['joint_bits_per_token'],
                                accepted=r['joint_bits_per_token'] >= tau[r['model_lang']])
            continue
        if r['kind'] not in DECOY_KINDS:
            continue
        d = decoys[r['model_lang']]
        d['solves'] += 1
        if r['joint_bits_per_token'] >= tau[r['model_lang']]:
            d['accepted'] += 1; d['accepted_tasks'].append(tid)
    true_acc = sum(1 for r in results.values() if r['kind'] == 'genuine' and r['rung'] == 3
                   and r['joint_bits_per_token'] >= tau[r['model_lang']] and r['stream_accuracy'] >= bar)
    false_acc = sum(d['accepted'] for d in decoys.values())
    per_lang = {}
    for lang in LANGS:
        prim = all(arms[lang][n]['passes'] for n in PRIMARY)
        per_lang[lang] = dict(primary_arms_pass=prim, decoy_condition=decoys[lang]['accepted'] == 0,
                              secondary_failures=[n for n in SECONDARY if not arms[lang][n]['passes']],
                              calibrated=prim and decoys[lang]['accepted'] == 0)
    return dict(arms=arms, decoys=decoys, related_language=related, accepted_true_rung3=true_acc,
                accepted_false=false_acc,
                false_discovery_rate=false_acc / (false_acc + true_acc) if (false_acc + true_acc) else None,
                languages=per_lang, step2_gate=per_lang['french']['calibrated'])


def load_thresholds(path=None):
    """{language: tau} from thresholds.json. Fails closed: every language must be present, separated,
    calibrated by solves at the bar, and its threshold must lie above both its development decoys."""
    doc = json.loads(Path(path or HERE / 'dev/results/thresholds.json').read_text())
    L = doc['languages']
    assert sorted(L) == sorted(LANGS), 'thresholds missing for some languages'
    for lang, v in L.items():
        assert v['separated'] and v['tau'] > max(v['shuffle'], v['markov']), f'{lang}: threshold not above its decoys'
        assert min(v['genuine_clean_stream'], v['genuine_noise_stream']) >= doc.get('bar', 0.90), \
            f'{lang}: threshold calibrated on a failed solve'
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
    assert platform.python_version() == '3.12.3' and np.__version__ == '2.4.6', 'locked environment required'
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
                  'research/ladder/dev/results/thresholds.json', 'research/corpora/genre_panels/panels.py',
                  'research/corpora/genre_panels/audit.json']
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
