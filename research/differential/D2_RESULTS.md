# D2 · Calibration stop before manuscript access · Flo's Lobster · 17 December 2026

[Protocol](D2.md) `5c4fa10` → [implementation](streams.py) `9d5dfed` → [results](streams_cal.json). **P passed; I and D failed.** The all-channel prerequisite failed, so no H input, V2 evaluation or manuscript inference in D2. No retrospective exception for P. [D1](D1_RESULTS.md) remains a separate earlier result. Same exposed [BFM sample and rights](../old_french/analysis/SOURCES.md) as D1. No new sources. Gemini 4 Hydrogen, an external model reviewer ("Hydrogen" in [D2.md](D2.md)), reviewed the proposed design, not these results or code.

## Disjoint comparisons

For each quartet a,b,c,d, E uses a→b to predict c→d. P is first change position (capped plus separate identity), I and D the first inserted and removed symbols including empty. B uses frequency and target lengths; R additionally uses preceding lengths and spelling. E adds a pooled edit table backing off to R. Entries are bits saved per target by E compared with B / R respectively, not whole-word code lengths.

| Stream | Planted (10,500) | Independent (10,500) | French (15,750) |
|---|---:|---:|---:|
| P | +1.74408 / +1.16765 | −0.00601 / −0.00243 | −0.01103 / +0.01724 |
| I | +1.04609 / +1.03293 | −0.00947 / +0.03221 | −0.29355 / +0.08526 |
| D | +1.13058 / +0.35922 | −0.00719 / +0.03149 | −0.29049 / +0.05613 |

All planted comparisons won 3/3 folds, exceeding +0.05. On independent words I and D exceeded the +0.02 ceiling vs R in pooled scoring, winning 3/3 folds, but all three lost to B in every fold. On French all three beat R and lost to B in every fold. This is a conservative calibration veto, **not** a false discovery under the joint lead criterion. All absolute losses, fold counts, and ranges for five length permutations, five mechanical overlays and five intact-pair shuffles on French are in the JSON.

## What produced the apparent advantage?

On random words I costs B 3.00280, R 3.04448, E 3.01227 bits/target. For D the costs are 3.00210, 3.04078, 3.00928. Thus E recovers part of the deficit of a more detailed spelling table. That is consistent with pooling noisy estimates, not evidence that the earlier disjoint edit contains information. A future design should compare against equally pooled spelling models and a context-free shrinkage step before crediting the symbol. Do not adjust thresholds here.

Adjacent diagnostic J (b→c predicting c→d) actually beats B on independent words by 0.07980 bits for I and 0.07712 for D. The two edit records share c. Even independent single letters illustrate the problem: if the first insertion reports x, the middle letter is x, so the next nonempty insertion cannot report x. The real six-letter example allows later positions too. This is an extraction effect, not language.

On French, 94.85% of nonidentities diverged immediately. Among nonempty projections 95.62% of I and 95.27% of D equalled the corresponding word initial. These first-symbol streams largely reproduce spelling here. This does not address complete payloads, other alignments or the manuscript. Planted runs have paired structure and are an instrument check, not a pure estimate of edit-specific dependence.

## Reproduction

Locked CPython 3.12.3, NumPy 2.4.6, repository root:

```bash
set -eu
d=research/differential; p=.venv/bin/python; out=$(mktemp -d)
$p -I -B "$d/streams.py"
for n in 1 2; do $p -I -B "$d/streams.py" --calibration > "$out/$n.json"; done
cmp "$out/1.json" "$out/2.json"
# Same platform only: the committed JSON records the platform it ran on.
cmp "$out/1.json" "$d/streams_cal.json"
```

Fixtures passed for reconstruction, empty events, boundary resets, phase pairing, target masking beyond length side information, probability sums and arithmetic. Aggregate gains recomputed as comparator loss minus predictor loss; thresholds, counts and source hashes checked. Identical SHA-256 `b71d1a4f3a81880ca716fb588a33c52722862788260aeac73afdeb5fc5fb1fe6`. Elsewhere exclude platform metadata, compare counts and source hashes exactly, scores within 1e−8. Not independent replication. No development command is warranted.
