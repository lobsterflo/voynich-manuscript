#!/usr/bin/env python3
"""POST-HOC supplement to Study 2c (not in the frozen protocol): is the M1 distance-2 memory
mediated by the previous token's other parts? Repeats M1 with the first-order context widened
from last(t[i-1]) to (first(t[i-1]), last(t[i-1])) and, as a stricter variant, to
(first, body, last) of t[i-1]. Same model, conditional permutation within (fold, context), 19
replicates, folio bootstrap. Added after seeing M1. Aggregate output only. Flo's Lobster."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/signature'))
import collections as C, importlib.util, json, random
import numpy as np
import battery as B
_spec = importlib.util.spec_from_file_location('line_state_run', HERE / 'run.py')
S = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(S)

WIDEN = {'first_last': lambda t: (t[0], t[-1]), 'first_body_last': lambda t: (t[0], ''.join(t[1:-1]), t[-1])}


def windows(text, ctx):
    out = []
    for l in text:
        for s in l['segments']:
            for i in range(2, len(s)):
                w = s[i - 2:i + 1]
                if all(t is not None for t in w):
                    out.append((l['fold'], l['group'], w[0][-1], w[0][0], ctx(w[1]), w[2][0]))
    return out


out = {}
for mode in ['eva', 'coalesced']:
    out[mode] = {}
    for s in 'AB':
        text = B.skeletons(mode)[s]
        out[mode][s] = {}
        for wname, ctx in WIDEN.items():
            ev = windows(text, ctx)
            for name, use in (('last', 2), ('first', 3)):
                real, per = S.m1_gain(ev, use)
                nulls, per_null = [], C.Counter()
                for r in range(S.REPS):
                    g, pn = S.m1_gain(S.conditional_permute(ev, random.Random(S.SEED + 500 + r)), use)
                    nulls.append(g)
                    for gg, v in pn.items():
                        per_null[gg] += v[1] / S.REPS
                diffs = [sum(per[g][1] - per_null[g] for g in pick) / sum(per[g][0] for g in pick) for pick in S.draws(per)]
                out[mode][s][f'{wname}|k2_{name}'] = dict(events=len(ev), excess=real - float(np.mean(nulls)), excess_ci95=S.ci(diffs))
(HERE / 'supplement_mediation.json').write_text(json.dumps(dict(label='post-hoc supplement, not in the frozen protocol',
                                                                 results=out), indent=2, sort_keys=True) + '\n')
for mode, v in out.items():
    for s, x in v.items():
        print(mode, s, {k: (round(y['excess'], 4), [round(z, 4) for z in y['excess_ci95']]) for k, y in x.items()})
