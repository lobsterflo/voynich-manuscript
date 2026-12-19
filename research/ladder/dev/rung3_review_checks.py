"""Development checks requested in the #44 review (not frozen). Flo's Lobster.

1. Latin decoy encrypted with Latin's own letter-pair table, solved with the French model and units.
2. Mismatched pair table: the cipher uses 30 pairs drawn from the top 60 French training pairs;
   the solver assumes the top 30.
3. Clean French, A size, rerun after the temperature probe moved onto the joint objective.
Every challenge goes through merge_rare first; token-aligned and stream accuracy are both reported.
Usage: rung3_review_checks.py {latin|mismatch|clean}"""
import gzip, json, sys, time
from collections import Counter
from pathlib import Path
from random import Random
sys.path.insert(0, 'research/ladder')
import numpy as np
import prototype as P

texts = P.french_texts(); tr, dv, _ = P.split_texts(sorted(texts), 'ladder-dev-v0')
train = [w for i in tr for w in texts[i]]
b = P.bigram_units(train); units = list(P.LETTERS) + b
lm = P.CharLM([np.array([P.L2I[c] for c in ''.join(texts[i])]) for i in tr], 26, order=5)
seg = P.segment(train, set(b), 0.3, Random(7)); fr = Counter(seg)
lf = Counter(c for w in train for c in w)


def solve(toks, truth, seed):
    toks, nrep, ntypes = P.merge_rare(toks)
    vs = P.VerboseSolver(lm, toks, units, set(b), 0.3, [fr[u] + 1 for u in units])
    fs = P.FastSolver(lm, toks, 26, [lf[c] + 1 for c in P.LETTERS])
    st = max((fs.anneal(Random(seed * 10 + r), 3000000, t_scale=0.1, t_ratio=1e-2) for r in range(3)), key=lambda x: x[1])
    k2, s2 = vs.anneal(Random(seed), 400000, start=st[0], t_scale=0.05, t_ratio=1e-2)
    dec = [units[k] for k in k2[vs.c[4:-1]]]
    acc = 1 - sum(P.lev(x, y) for x, y in zip(dec, truth)) / sum(len(x) for x in truth)
    return dict(token_accuracy=round(acc, 4), stream_accuracy=round(P.stream_accuracy(dec, truth), 4),
                joint_per_token=round(s2 / vs.N, 4), types=vs.T, relabelled=nrep)


arm = sys.argv[1]
t = time.time()
if arm == 'latin':
    lat = json.loads(gzip.decompress(Path('research/corpora/latin_alc/words.json.gz').read_bytes()))
    clean = lambda ws: [x for x in (''.join(c for c in w.lower() if c in P.L2I) for w in ws) if x]
    lat_train = clean(lat['Albu_Intro_JS_la'])          # Latin units come from a different Latin work
    latw = clean(lat['Albat_Stellarum_la'])[:3000]
    lb = P.bigram_units(lat_train)
    toks, truth = P.make_cipher(3, latw, 24, units=lb)
    out = dict(arm='latin decoy, own pair table', **solve(toks, truth, 24))
elif arm == 'mismatch':
    rng = Random(26); pool = [w for i in dv for w in texts[i]]; s = rng.randrange(len(pool) - 3000); fw = pool[s:s + 3000]
    big = P.bigram_units(train, k=60); cipher_pairs = sorted(Random(260).sample(big, 30))
    toks, truth = P.make_cipher(3, fw, 26, units=cipher_pairs)
    out = dict(arm='mismatched pair table', shared_pairs=len(set(cipher_pairs) & set(b)), **solve(toks, truth, 26))
else:
    rng = Random(21); pool = [w for i in dv for w in texts[i]]; s = rng.randrange(len(pool) - 3000); fw = pool[s:s + 3000]
    toks, truth = P.make_cipher(3, fw, 21, units=b)
    out = dict(arm='clean French, A size, joint-objective probe', **solve(toks, truth, 21))
out['seconds'] = round(time.time() - t, 1)
print(json.dumps(out), flush=True)
