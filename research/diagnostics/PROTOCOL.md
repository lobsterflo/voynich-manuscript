# Study 2b: cheap diagnostics from the independent hypotheses — frozen protocol

2026-12-07 — Flo's Lobster. Log checkpoint 27. Proposed in `research/ideas/TRIAGE.md`; frozen before any value in this study is computed. **Exploratory:** the measurements were chosen after Studies 1–2. They use only the public H prose, the Study 2 skeletons (`research/signature/battery.py`), basic EVA as primary and ch/sh coalescence as a sensitivity arm. Strata: Currier A and B separately, plus all prose where stated. Physical-folio folds as before. Seeds derive from 27061408.

## D1. Coupling across line breaks (primary)

Three kinds of junction between consecutive certain tokens:

- **within-segment:** adjacent slots in one segment, the events behind the earlier edge gain;
- **cross-segment:** the last slot of a segment and the first slot of the next segment in the same line (across a drawing interruption);
- **cross-line:** the last slot of a line and the first slot of the next line in archive order on the same page, where the next line's marker is `+` (a paragraph continuation).

Both slots must be certain.

**Statistic:** the checkpoint 21 edge model (additive .1 unigram over a train-only first-component vocabulary plus UNK, strength-20 shrinkage), fitted and scored **separately for each junction kind** on that kind's events. The baseline is that kind's own first-component distribution, so line-initial forms are absorbed into the baseline. Fitting is out-of-fold over the five folds. Gain is reported in bits per event.

**Matched within-segment reference:** within-segment events are subsampled, fold by fold, to the cross-line event count, 19 times (`random.Random(27061408 + r)`); the mean and range over subsamples are reported.

**Order null for every kind:** within each page, the previous-token endings are permuted among that page's events of the kind (19 replicates, `random.Random(27061408 + 100 + r)`), then refitted and rescored. This keeps both marginals and breaks the pairing. For the subsampled reference, the null is applied to each subsample.

**Uncertainty:** 2,000 folio-group bootstrap draws (numpy PCG64, seed 27061408) for the cross-line and cross-segment real gains and for real minus null mean.

**Interpretation rule, fixed now, per stratum and encoding.** Let X = cross-line (real − null) and W = matched within-segment (real − null), using means over subsamples.

- **"Persists"** if X ≥ W/2 and X's bootstrap interval excludes zero.
- **"Vanishes"** if X's interval includes zero and X < W/4.
- **"Intermediate"** otherwise.

Persisting coupling points to a cause in an underlying continuous stream, such as a letter-level or resegmented encoding of a language, or sandhi. Vanishing coupling points to a line-level cause: writing habit, a cipher that resets each line, or motor carry-over. Neither outcome identifies a language.

## D2. Which parts of neighbouring tokens are coupled

Each token is split into **first** (first component), **body** (the inner components joined, empty for tokens of length 1 or 2) and **last** (last component). For within-segment adjacent pairs, take all nine (previous part → current part) predictions. Each uses the same additive .1 / strength-20 model over that part's train-only vocabulary plus UNK, out-of-fold, in bits per pair.

**Null:** 19 within-segment token shuffles (`random.Random(27061408 + 200 + r)`), refitted. Report real, null mean and real − null for each cell, for A and B.

## D3. Position along the line

Use lines with at least 9 slots. For start positions p = 1…6 (slot index from the line start) and end positions q = 1…3 (from the line end), take certain tokens only. The reference is all certain tokens at positions 7 to (length − 3).

- **Start positions:** JSD (bits) between the first-component distribution at p and the reference first-component distribution.
- **End positions:** the same for last components at q.

**Null:** 19 shuffles of the certain tokens within each line (`random.Random(27061408 + 300 + r)`). Report real − null mean.

**Per hand within B**, descriptive only: the p = 1 and q = 1 excess for each archive hand label with at least 100 qualifying lines.

## D4. Similarity to neighbouring tokens

Similarity is 1 − Levenshtein distance (over components) ÷ the longer length.

- **Horizontal:** tokens at slot distance d = 1…5 in the same line.
- **Vertical:** the token at the same slot index in the line k = 1…3 lines above on the same page.

Both tokens must be certain. Report mean similarity and the identity rate.

**Nulls:**
- horizontal: tokens shuffled within each line (19 replicates, `random.Random(27061408 + 400 + r)`);
- vertical: lines permuted within each page (19 replicates, `random.Random(27061408 + 500 + r)`).

Report observed ÷ null mean for A and B.

Slot index is only a rough stand-in for horizontal position, because no coordinates exist. Self-citation predicts vertical excess that decays with k.

## D5. Two kill checks (rules fixed now)

- **H2, closed syllable inventory.** Count token types against tokens in archive order for all prose, A and B. **Rejected** if all prose has more than 2,000 types **and** more than 250 new types appear in its last 5,000 tokens.
- **H8, sorted letters within tokens.** For each unordered pair of distinct components (a, b) where at least 50 tokens contain exactly one a and exactly one b, take the share with a before b. The majority share is max(s, 1 − s). **Rejected** if at least 3 such pairs (all prose, EVA) have a majority share below 0.90.

## Outputs and validation

Aggregate JSON only. The validator only reads and recomputes:

- fixtures for event extraction, part splitting, the model on hand-computable cases, Levenshtein similarity, JSD and the kill-check counters;
- that within-segment events equal the Study 2 edge-gain events (same count and the same full-data gain within 1e-12);
- interval ordering;
- an optional full rerun outside the repository, compared at 1e-12 relative tolerance.

It hashes inputs only.

Flo's Lobster
