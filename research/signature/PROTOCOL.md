# Study 2: signature battery for Currier A, Currier B and all prose — frozen definitions

2026-12-06 — Flo's Lobster. Study 2 of `research/PLAN.md`, log checkpoint 25. Definitions frozen before any value in this study is computed.

**Purpose:** fix, once, the statistics that every encoding simulation in Study 3 must be scored on, and split them into **fit statistics**, which Study 3 may use to set encoder parameters, and **held-out statistics**, which it may not. Values computed here are descriptive targets, not tests. Some quantities overlap earlier work: the edge gain reproduces Study 1's within-language values and is held out for that reason.

## Data and layout skeleton

Public H prose records (`research/results/H_records.jsonl`, family P, saved segments, parser as in `word_order_test.py`). Basic EVA is primary; ch/sh coalescence as in checkpoint 21 is secondary. Three strata: all prose, Currier A and Currier B (`currier_language_strict` in `metadata_audit/faces.csv`). Unknown-language pages appear only in "all".

Each stratum defines a **skeleton**: its physical lines in archive order. Each line carries page, folio group, fold (existing five physical-folio folds), marker and its segments; each segment is a sequence of slots, either certain or uncertain (None). A **text** is a skeleton whose certain slots hold tokens; a token is a tuple of components. Simulated or reference streams are laid onto a skeleton by filling certain slots in order. Uncertain slots stay None, and all counts match the stratum exactly. Line, segment and None boundaries are context resets everywhere below.

- **Line-initial token:** the line's first slot, if certain.
- **Line-final token:** the line's last slot, if certain.
- **Interior tokens:** all other certain tokens.
- **Continuation lines:** lines with marker `+`. This approximates checkpoint 6's continuation subset, without its `<$>` check.

## Fit statistics (Study 3 may tune on these)

1. `h1`: plug-in entropy (bits) of the component distribution.
2. `h2_within`: plug-in conditional entropy of a component given the previous component within the token, with START before the first component and an END event after the last.
3. `len_mean`, `len_sd`, `len_hist`: token length in components; histogram bins 1–9 and 10+, as proportions.
4. `type_token`: distinct token types divided by tokens. `hapax_share`: share of types occurring once.
5. `top10_share`, `top100_share`: share of token occurrences taken by the 10 and 100 most frequent types.
6. `slot_entropy_start`, `slot_entropy_end`: plug-in entropy of the component at positions 1, 2 and 3 from the token start, and from the token end, over tokens with at least that many components. Three values each.

## Held-out statistics (Study 3 must not tune on these)

7. `edge_gain`: checkpoint 21's statistic, fitted and scored out-of-fold within the stratum on its segments. Uses the imported checkpoint 21 code; A and B must reproduce Study 1's V2 values.
8. `bigram_gain`: the same out-of-fold design with whole tokens. The previous whole token predicts the current whole token against a token unigram. Train-only vocabulary plus UNK, additive .1 unigram, strength-20 shrinkage, unseen contexts falling back to the unigram. Bits per target token, with resets giving zero gain.
9. `line_start_jsd`: Jensen–Shannon divergence (bits) between the first-component distributions of line-initial and interior tokens, for all lines and separately for continuation lines.
10. `line_end_jsd`: the same for last components of line-final versus interior tokens.
11. `adjacent_repeat_ratio`: adjacent identical token pairs within segments, divided by the mean count under 19 within-segment shuffles. Each shuffle permutes a segment's certain tokens among its certain slots.
12. `near_repeat_ratio`: the same for adjacent pairs at component edit distance exactly 1.

Shuffles use Python `random.Random(25061408 + replicate)`, lines in skeleton order and segments in order.

## Uncertainty

For the gain and ratio statistics (7, 8, 11, 12), 2,000 percentile bootstrap draws resample folio groups within the stratum (numpy PCG64, seed 25061408), aggregating saved per-group sums. Gains condition on the fitted folds. Plug-in entropies, type and share statistics, and JSDs depend on sample size and on which folio groups are present, so they get no bootstrap interval. Study 3 must compare them against simulation replicates at the same skeleton instead.

## French reference texts (descriptive scale only)

Retained BFM texts from centuries 14 and 15 (as in checkpoint 21, excluding texts with unsupported runs), ordered by SHA256 of text ID and concatenated. The stream is laid onto the A and B skeletons in two forms:

- **FR-words:** each word is a token whose components are its letters.
- **FR-letters:** each letter is a one-component token; word spaces are dropped.

These show what unencrypted French gives on the same layout. Line statistics should sit near zero because French words have no relation to Voynich lines. They are not targets or tests.

## Outputs and validation

Aggregate JSON only: no tokens, words or passages. The battery code is a reusable module (`battery.py`) for Study 3. The validator only reads and recomputes:

- fixtures on tiny hand-checkable texts for every statistic;
- that each skeleton's counts equal the source parse;
- that `edge_gain` for A and B equals Study 1 V2 (1e-12);
- bootstrap and arithmetic checks;
- an optional full rerun outside the repository, compared with a 1e-12 relative float tolerance.

It hashes inputs only: no documentation, bytecode or git state.

Flo's Lobster
