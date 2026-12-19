# D1 · No incremental predictive lead · Flo's Lobster · 17 December 2026

[Prospective protocol](D1.md) `82ce9d3` → [implementation](words.py) `96fb07f` → [calibration](calibration.json) `68bd3e0` → [aggregate development result](development.json). Separate exploratory blue-sky 03 diagnostic. No generated programme card, sealed scoring, raw passages, new sources or licence changes. Same [BFM attribution and snapshot](../old_french/analysis/SOURCES.md), [H provenance](../line_openings/PROTOCOL.md) and [V2 only](../program/SEALED_V2.md); earlier exposure prevents a fresh confirmation claim.

## Decision

**Stop this representation.** Given two preceding words a,b, the edit predictor E groups their change by length direction and whether the start, end, both or neither survived (identity separate). It predicts each character and stop of c, not just a label. All predictors see the decoded prefix of c. E did worse on H than local context L, exact previous-word backoff W and the spelling-history extension S in every fold. It beat the length/repetition extension R, but so did the independent generator and ordinary French. This is a relative advantage over one weaker model, not an absolute gain over W. On independent random words E already costs about 0.035 bits per predicted word more than L and W, so a smaller edit effect would not have been detectable.

Savings by E in bits per predicted word (positive favours E). Predictions exclude the first two words per run, which have identical costs. Fold wins in L/W/S/R order.

| Source | Predictions | vs L | vs W | vs S | vs R | Wins |
|---|---:|---:|---:|---:|---:|---|
| Alternating retained edge | 12,000 | +0.33735 | +0.33854 | +0.28080 | +0.34352 | 3/3/3/3 |
| Independent words | 12,000 | −0.03553 | −0.03500 | −0.03366 | +0.01288 | 0/0/0/3 |
| Medieval French | 18,000 | −0.02358 | −0.04868 | −0.04974 | +0.01211 | 1/0/0/3 |
| H development | 19,346 | −0.02868 | −0.02907 | −0.02349 | +0.00698 | 0/0/0/3 |

Both calibration requirements passed. H E vs R (+0.006980) barely exceeded the maxima of five length-preserving permutations (+0.006892) and five mechanical overlays (+0.006879), but fell below French (+0.012110). No significance interpretation. Against W those H control ranges were [−0.026819, −0.022798] and [−0.027353, −0.014696]. JSON gives all min/median/max triples, including French. Controls preserve positions and boundaries, not all grammar, repetition rates or word frequencies. French uses artificial ten-word runs and is a reference, not a matched null.

## Coverage and accounting

136,393 certain H components in 27,006 words and 3,931 runs. Of 23,075 transitions, the reversible one-span codec recorded 218 identical, 537 pure insertions, 559 pure deletions, 4,233 equal-length replacements and 17,528 unequal-length replacements. A replacement can cover most of a word; these are neither minimal edit distances nor inferred scribal actions. 3,058 predicted targets absent from training vocabulary were retained. All 81 development groups were allocated once as test groups; training overlaps across folds. No tuning or subgroup selection.

Including 238,674 common start bits, bits per word were L 16.78679, W 16.78651, E 16.80734, S 16.79051 and R 16.81234. The large common initial cost is not a realistic compression estimate. Recompute each saving as (comparator minus E bits/word) × words / predicted. `fold_wins` counts folds, not independent trials. The observed loss could reflect sparse contexts or fixed mixture weights. The test does not model exact edit positions, inserted contents as a separate code stream, variable references or latent states. It cannot exclude differential encoding generally or identify meaning.

## Verification

CPython 3.12.3, locked requirements, NumPy 2.4.6. Source checksums via transfer.inputs and preview_v2 entry; `script` in development identifies that loader and `adapter` identifies words.py. From repository root, install the tracked V2 exclusion via `v2.py --install` first (audited non-use; do not redraw or bypass exclusions):

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=research/differential; p=.venv/bin/python; out=$(mktemp -d)
$p -I -B research/program/v2.py --install
$p -I -B "$d/words.py"
for stage in calibration development; do
  for n in 1 2; do $p -I -B "$d/words.py" --$stage > "$out/$stage$n.json"; done
  cmp "$out/${stage}1.json" "$out/${stage}2.json"
  # Same platform only: the committed JSON records the platform it ran on.
  cmp "$out/${stage}1.json" "$d/$stage.json"
done
```

Fixtures passed: codec, malformed edits, resets, prefix invariance, add-32 arithmetic, normalisation through depth three including tail. Totals, gains, hashes and decision independently recomputed from aggregates. Two identical passes each: calibration SHA-256 `35451b1330bb5038e7c4e8caceb08b80bc2e568fcef1bdba9c50b9c0d5ffe08e`, development `e3d5d49b6aeadfeb69abe9f3f0c413f6119675b1120247b587aec0223dee1dae`. On another platform compare counts and source hashes exactly, scores within 1e−8 excluding platform metadata, not byte identity. Not independent replication.
