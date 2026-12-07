#!/usr/bin/env python3
"""POST-HOC supplement to Study 2b (not in the frozen protocol): plug-in entropies of the
predictor (previous last component) and target (current first component) for each D1 junction
kind, to bound how much the line-edge forms limit the cross-line statistic. Added after seeing
D1. Aggregate output only. Flo's Lobster."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / 'research/signature'))
import collections as C, importlib.util, json, math
import battery as B
_spec = importlib.util.spec_from_file_location('diagnostics_run', HERE / 'run.py')
D = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(D)


def H(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())


def mi(ev):
    j = C.Counter((e[3][-1], e[4][0]) for e in ev)
    x = C.Counter(e[3][-1] for e in ev); y = C.Counter(e[4][0] for e in ev)
    return H(x) + H(y) - H(j)


out = {}
for s in ['A', 'B']:
    text = B.skeletons('eva')[s]
    out[s] = {}
    for kind in ['within', 'cross_line', 'cross_segment']:
        ev = D.events(text, kind)
        out[s][kind] = dict(events=len(ev), H_prev_last=H(C.Counter(e[3][-1] for e in ev)),
                            H_cur_first=H(C.Counter(e[4][0] for e in ev)), plugin_MI=mi(ev))
(HERE / 'supplement_entropy.json').write_text(json.dumps(out, indent=2, sort_keys=True) + '\n')
print(json.dumps(out, indent=1))
