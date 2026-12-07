import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, collections, sys
R=[json.loads(l) for l in open(_REPO + '/research/results/H_records.jsonl')]
print(len(R))
print(collections.Counter(r['kind'] for r in R).most_common(40))
print(collections.Counter(r['marker'] for r in R).most_common(40))
print(collections.Counter(len(r['segments']) for r in R if r['kind'].startswith('P')).most_common())
for r in R[:400]:
    if len(r['segments'])>1: print(r['page'],r['line'],r['body']); break
import re
bodies=[r['body'] for r in R]
print(sum('<$>' in b for b in bodies), sum('<->' in b for b in bodies))
print([r['body'] for r in R if r['kind'].startswith('L')][:15])
