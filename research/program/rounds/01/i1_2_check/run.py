#!/usr/bin/env python3
"""I1-2 plaintext check (checkpoint 40), implementing PROTOCOL.md in this directory: aspect-ordered
abbreviated Latin laid on the unsealed H prose lines; vocabulary and adjacent repeats against the
Voynich values. Writes results.json (statistics only; no plaintext). Flo's Lobster

  uv run python -B research/program/rounds/01/i1_2_check/run.py"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / 'research/signature'))
import collections as C, gzip, hashlib, importlib.util, json, platform
import numpy as np
import battery as B


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


G = _load('sim_generators', 'research/simulation/generators.py')
SC = _load('sim_score', 'research/simulation/score.py')
SEAL = _load('program_seal', 'research/program/seal.py')
SEED = 32061408                      # Study 3's scoring seed
REPLICATES = range(10)
CAPS = (3, 4, 5)
MERGE = str.maketrans('jvwky', 'iuuci')
CLASSES = 'abcdefghilmnopqrstuxz'   # 21 letter classes after merging
ENDINGS = {3: {'tur': 7}, 2: {'us': 0, 'um': 1, 'is': 2, 'es': 3, 'as': 3, 'os': 3, 'ae': 4, 'nt': 6, 'ur': 7},
           1: {'a': 4, 't': 6, 'r': 7}}
DIGNITY = [1, 10, 7, 4, 11, 5, 2, 8, 9, 3, 12, 6]
ANGULAR, CADENT = {0, 3, 6, 9}, {2, 5, 8, 11}
FORBIDDEN = {'A': {6}, 'B': {6, 0}}


# ------------------------------------------------------------------ spelling and signs

def ending(w):
    """(ending class, ending length) by longest match; w already class-merged."""
    for n in (3, 2, 1):
        if len(w) >= n and w[-n:] in ENDINGS[n]:
            return ENDINGS[n][w[-n:]], n
    if w[-1] in 'eiou':
        return 5, 1
    if w[-1] in 'mn':
        return 8, 1
    return 9, 1


def spell(word, cap):
    w = word.translate(MERGE)
    k, n = ending(w)
    stem = w[:-n] or w[0]
    if len(stem) > cap:
        stem = stem[:cap - 1] + stem[-1]
    return tuple(stem) + (f'E{k}',), w[0], k


def head_table():
    allw = json.loads(gzip.decompress((ROOT / G.CORPORA['Latin'][0]).read_bytes()))
    freq = C.Counter(w.translate(MERGE)[0] for words in allw.values() for w in words if w)
    totals, table = [0] * 12, {}
    for c in sorted(CLASSES, key=lambda c: (-freq[c], c)):
        s = min(range(12), key=lambda i: (totals[i], i))
        table[c] = s; totals[s] += freq[c]
    return table, {c: freq[c] for c in CLASSES}


# ------------------------------------------------------------------ line order (the volvelle)

def order(heads, tails, forbidden):
    """Positions of the line's words (plaintext indices) in written order."""
    n = len(heads)
    seq = [h - 1 for h in DIGNITY if h - 1 < min(n, 12)] + list(range(12, n))
    if n > 1 and heads[seq[0]] in CADENT:                              # opening
        for k in range(1, n):
            if heads[seq[k]] not in CADENT:
                seq[0], seq[k] = seq[k], seq[0]; break
    if n > 2 and tails[seq[-1]] in ANGULAR:                            # closing
        for k in range(n - 2, 0, -1):
            if tails[seq[k]] not in ANGULAR:
                seq[k], seq[-1] = seq[-1], seq[k]; break
    for k in range(1, n - 1):                                          # aspects, positions 2..n-1
        t = tails[seq[k - 1]]
        if (heads[seq[k]] - t) % 12 in forbidden:
            for m in range(k + 1, n - 1):
                if (heads[seq[m]] - t) % 12 not in forbidden:
                    seq[k], seq[m] = seq[m], seq[k]; break
    return seq


def lay(skeleton, words, cap, signs, stratum, reorder=True):
    out, pos = [], 0
    for l in skeleton:
        k = sum(t is not None for s in l['segments'] for t in s)
        chunk = [spell(w, cap) for w in words[pos:pos + k]]; pos += k
        if reorder and chunk:
            seq = order([signs[f] for _, f, _ in chunk], [e for _, _, e in chunk], FORBIDDEN[stratum])
        else:
            seq = list(range(len(chunk)))
        it = iter(chunk[i][0] for i in seq)
        out.append(dict(l, segments=[[None if t is None else next(it) for t in s] for s in l['segments']]))
    assert pos <= len(words)
    return out


# ------------------------------------------------------------------ statistics

STATS = ('type_token', 'hapax_share', 'H4_repeat', 'H2_order', 'H4_near')


def stats(text):
    f, h = SC.fit(text), SC.heldout(text, SEED)
    return dict(type_token=f['type_token'], hapax_share=f['hapax_share'], H4_repeat=h['H4_repeat'],
                H2_order=h['H2_order'], H4_near=h['H4_near'])


def summary(reps, target):
    out = {}
    for k in STATS:
        v = [r[k] for r in reps]
        out[k] = dict(values=v, min=min(v), max=max(v), median=float(np.median(v)), voynich=target[k],
                      voynich_within=min(v) <= target[k] <= max(v))
    rule1 = out['H4_repeat']['median'] >= 0.85
    rule2 = out['type_token']['voynich_within'] and out['hapax_share']['voynich_within']
    return dict(stats=out, repeat_rule=bool(rule1), vocabulary_rule=bool(rule2), passes=bool(rule1 and rule2))


def compute():
    sealed = SEAL.sealed_groups()
    sk = {s: [l for l in B.skeletons('eva')[s] if not SEAL.is_sealed(l['group'], sealed)] for s in 'AB'}
    need = max(sum(t is not None for l in sk[s] for seg in l['segments'] for t in seg) for s in 'AB')
    signs, freq = head_table()
    targets = {s: stats(sk[s]) for s in 'AB'}
    words = {r: G.plaintext('Latin', r, need) for r in REPLICATES}
    configs = {f'cap{c}': (c, True) for c in CAPS}
    configs['control_cap4_no_reorder'] = (4, False)
    res = {}
    for name, (cap, reorder) in configs.items():
        res[name] = {s: summary([stats(lay(sk[s], words[r], cap, signs, s, reorder)) for r in REPLICATES], targets[s])
                     for s in 'AB'}
    passing = [n for n in configs if n.startswith('cap') and res[n]['A']['passes'] and res[n]['B']['passes']]
    return dict(authorship="Flo's Lobster", study='I1-2 plaintext check / checkpoint 40',
                protocol_sha256=hashlib.sha256((HERE / 'PROTOCOL.md').read_bytes()).hexdigest(),
                sealed_sha256=SEAL.SHA256, environment=dict(python=platform.python_version(), numpy=np.__version__),
                lines=dict(A=len(sk['A']), B=len(sk['B'])), head_signs=signs, initial_letter_counts=freq,
                targets=targets, results=res, passing_caps=passing,
                verdict='goes to design and screening' if passing else 'stops')


def main():
    res = compute()
    (HERE / 'results.json').write_text(json.dumps(res, sort_keys=True, indent=1) + '\n')
    for n, v in res['results'].items():
        for s in 'AB':
            st = v[s]['stats']
            print(n, s, {k: (round(st[k]['min'], 3), round(st[k]['median'], 3), round(st[k]['max'], 3), round(st[k]['voynich'], 3)) for k in STATS},
                  'repeat_rule', v[s]['repeat_rule'], 'vocab_rule', v[s]['vocabulary_rule'])
    print('verdict:', res['verdict'], res['passing_caps'])


if __name__ == '__main__':
    main()
