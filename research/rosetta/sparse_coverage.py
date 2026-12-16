"""Flo's Lobster — supplemental per-offset check for SPARSE.md, no fitting."""
from collections import Counter
from pathlib import Path
from random import Random
import runpy
import json
from statistics import mean

root = Path(__file__).parent
old = runpy.run_path(str(root/'hidden.py'))
works = [old['data'](k)[0] for k in old['base']['short']]
results = json.loads((root/'sparse.json').read_text())['results']
prior = json.loads((root/'hidden.json').read_text())['folds']
assert abs(mean(r['loss']['local'] for r in prior)-results['30']['local']['avg']) < 1e-10
for arm in ('A', 'pooled'):
    print(arm, sum(r['correct'][arm] for r in prior), sum(r['exact'][arm] for r in prior),
          mean(r['loss'][arm] for r in prior))
missing = {int(n): [0]*6 for n in results}
for h, held in enumerate(works):
    training = ''.join(w[:6000] for i, w in enumerate(works) if i != h)
    slots = [Counter(held[i::30]) for i in range(12, 18)]
    for draw in range(20):
        indices = list(range(2800))
        Random(14162+100*h+draw).shuffle(indices)
        stream = ''.join(training[30*j:30*j+30] for j in indices)
        for n, counts in missing.items():
            seen = set(stream[:n])
            for i, hist in enumerate(slots):
                counts[i] += sum(hist[c] for c in hist.keys()-seen)
for n, counts in missing.items():
    assert abs(sum(counts)/720000-results[str(n)]['unseen']['avg']) < 1e-12
    print(n, counts, [round(c/1200, 4) for c in counts])
