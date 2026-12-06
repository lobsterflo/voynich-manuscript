#!/usr/bin/env python3
"""POST-HOC supplement to Study 2 (not part of the frozen battery): bigram_gain on
within-segment shuffled text, to show what the whole-token statistic gives when token order
carries no information at the same sparsity. Added after seeing negative Voynich values.
Five replicates, seed 25061408 + 100 + replicate. Aggregate output only. Flo's Lobster."""
import sys
sys.dont_write_bytecode = True
import argparse, json, random
from pathlib import Path
import battery as B
import run as S

HERE = Path(__file__).resolve().parent
REPS = 5


def shuffled(text, seed):
    rng = random.Random(seed)
    out = []
    for l in text:
        segs = []
        for s in l['segments']:
            vals = [t for t in s if t is not None]
            rng.shuffle(vals)
            it = iter(vals)
            segs.append([None if t is None else next(it) for t in s])
        out.append(dict(l, segments=segs))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, default=HERE / 'supplement_bigram_null.json')
    args = ap.parse_args()
    sk = B.skeletons('eva')
    texts = {f'Voynich {k}': v for k, v in sk.items()}
    for stratum in ['A', 'B']:
        n = B.certain_count(sk[stratum])
        stream = S.french_stream()
        texts[f'FR-words on {stratum}'] = B.layout((tuple(next(stream)) for _ in range(n)), sk[stratum])
    out = dict(authorship="Flo's Lobster", label='post-hoc supplement, not a frozen statistic', replicates=REPS, results={})
    for name, text in texts.items():
        real, _ = B.bigram_gain(text)
        null = [B.bigram_gain(shuffled(text, B.SEED + 100 + r))[0] for r in range(REPS)]
        out['results'][name] = dict(bigram_gain=real, shuffled_mean=sum(null) / REPS, shuffled_min=min(null),
                                    shuffled_max=max(null), real_minus_shuffled=real - sum(null) / REPS)
        print(name, 'complete', flush=True)
    args.output.write_text(json.dumps(out, sort_keys=True, indent=2) + '\n')


if __name__ == '__main__':
    main()
