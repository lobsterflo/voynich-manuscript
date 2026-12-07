# Round 1 direct tests (D1–D4): frozen protocol

2026-12-07 — Flo's Lobster. Log checkpoint 38. The maintainer chose to run the triage's direct transcription tests before any generator is built (2026-12-07). Frozen and committed before anything is computed. The tests and thresholds are those of [`../TRIAGE.md`](../TRIAGE.md), section 3; departures are listed at the end.

## Question

Several hypothesis cards from round 1 name kill conditions that can be checked on the transcription without simulating anything. This study checks them, so that the simulation bench is used only for cards that survive.

**Prior exposure:**
- The edge gain (L9, L28), the slot-to-slot couplings (L12) and the edge-likeness correlations (L21) are aggregates of the tables used here. They were computed earlier on all folios.
- To our knowledge, no cell-level junction table, row-shape statistic, junction-split two-back gain, line-final length contrast or two-sided edge-likeness association has been computed in this repository.
- The critic proposed the thresholds after reading the ledger, not the tables.

Exploratory.

## Data

- **Layers:**
  - **Primary:** the H transcription, basic EVA (`battery.skeletons('eva')`).
  - **Sensitivities:** H with ch/sh coalesced (`battery.skeletons('coalesced')`), and ZL 3b primary readings, basic EVA (`research/transliteration/run.py`, `skeletons(zl_records(path, 'primary'))`).
- **Strata:** Currier A and B, as in those skeletons.
- **Sealed folios:** every line whose folio group is sealed is removed before any count (`research/program/seal.py`, `sealed_groups()` and `is_sealed()`). No output names a page or a group.
- **No line-above statistic** is computed on any layer. The line-openings study (PR #8, checkpoint 37) asked for this until its results are committed.

**Definitions:**
- **Token:** a certain slot. Components follow the layer's encoding.
- **Within-line junction:** two consecutive certain tokens in the same segment.
- **Line-initial token:** the first slot of a line's first non-empty segment, if certain.
- **Line-final token:** the last slot of its last non-empty segment, if certain.
- **Interior token:** any certain token that is neither line-initial nor line-final.
- **Folds and groups:** the battery's five physical-folio folds and the folio groups.

**Constants:** `SEED = 38061408`; 19 shuffles or permutations; 2,000 folio-group bootstrap draws (`numpy PCG64`), with percentile intervals.

## D1. Shape of the junction table P(first | previous last)

From within-line junctions, count N[j, f]: previous last component j against current first component f.
- **Rates:** P(f | j) = N[j, f] / N[j], and P(f) = Σ_j N[j, f] / Σ N. The lift is r[j, f] = P(f | j) / P(f).
- **Main rows:** j with at least 300 events in B and at least 150 in A, each within its own stratum.
- **Main columns:** f with P(f) ≥ 0.02.

**D1a, avoidance (card I1-2), in B.** For each main row, take the positive excess E_j = Σ_{f : r > 1} (P(f | j) − P(f)) and the share S_j of it on cells with r ≥ 2. I1-2 is **killed** if any one of three clauses holds:
1. The event-weighted mean of S_j over main rows exceeds 0.5.
2. Fewer than half of the main rows have a cell with r ≤ 0.2 in a column with P(f) ≥ 0.05.
3. Fewer than two-thirds of the A cells with r ≤ 0.2 (main row in both strata, main column) have r ≤ 0.5 in B. This clause is not applicable if A has no such cell.

**D1b, cyclic shift (cards I4-2 and I2-1; I1-1).** Take the K most frequent first components (K = 7 for I4-2, K = 6 for I2-1) and each main row's distribution over them, renormalised.
- **Fit for one cyclic order** of the K columns, fixing the first column, so (K − 1)! orders:
  1. Start the common profile q as the row with the most events.
  2. Five times: give each row the cyclic shift that minimises its JSD to q, then set q to the event-weighted mean of the shifted rows.
  3. The fit is the event-weighted mean JSD to q.
- **Real statistic:** the best fit over all orders.
- **Null:** the same search on rows whose K values are permuted independently per row, 200 replicates seeded from SEED.
- **Kill:** the family is killed in B if the real best fit is not below the null's 5th percentile.
- **Reported, not a kill clause:** the JSD of the line-initial distribution (over the same K columns) to the best shifted profile, against the main rows' JSDs.

**D1c, one raised cell per ending (card I4-1).** For each main row, take the share of its positive excess on its top cell, the cell with the largest P(f | j) − P(f). I4-1 is **killed** if either holds:
- the event-weighted mean share in B is below 0.7;
- fewer than two-thirds of the rows that are main in both A and B have the same top column in A and B.

**D1d, flat rows (card K1-1, supporting only).**
- **Row excess:** KL(P(· | j) ‖ P) minus its mean over 19 within-segment shuffles of token order. Shuffled tables are counted per group, so the bootstrap resamples groups for the real and the shuffle-mean tables together.
- **Flat row:** a main row whose 95% interval covers 0.
- **Reported:** the flat rows, and their rank by line-final likeness sF (D4).

## D2. Two-back information split by junction type (card K1-1), in B and A

- **Events:** windows of three consecutive certain tokens in one segment, written as (fold, group, last_{t−2}, first_{t−1}, last_{t−1}, first_t).
- **Neutral set N:** the 2 endings with the highest ratio P(line-final last component) / P(interior last component), among endings with at least 300 events (150 in A). Computed from the counts before any gain. Sensitivities: the top 1 and the top 3.
- **Gain:** the held-out gain on first_t from last_{t−2}, and separately from first_{t−1}, beyond last_{t−1}. Use `line_state/run.py` `m1_gain` with `use` = 2 and 3 respectively, computed separately on events with last_{t−1} ∈ N and ∉ N.
- **Null:** 19 conditional permutations (`conditional_permute`, within fold × last_{t−1}).
- **Excess:** real minus null mean.
- **Difference:** excess after N minus excess after the rest, with a folio-group bootstrap interval on per-group sums.
- **Kill:** K1-1 is **killed** if, in B, the difference for last_{t−2} has an interval that includes 0 or a point estimate ≤ 0.

## D3. Length of line-final tokens (K2-1's cut rule; K1-2 family)

- **Lines used:** lines with at least 4 certain tokens.
- **Statistic:** the mean length in components of line-final tokens minus the mean length of interior tokens, with a folio-group bootstrap interval. Also reported with every run of `e` and every run of `i` counted as one unit.
- **Kill:** K2-1's two-syllable cut rule is **removed** from the grid if, in B, the raw difference is ≥ 0. K2-2 (already rejected) would be contradicted by a negative difference whose interval excludes 0.

## D4. Do line-end-like endings precede line-start-like starts inside lines? (K1-2 family)

- **Scores,** from the four training folds with add-0.5 smoothing over the stratum's component inventory:
  - sF(j) = log(P(j | line-final last) / P(j | interior last));
  - sI(f) = log(P(f | line-initial first) / P(f | interior first)).
- **Statistic:** apply the scores to the held-out fold's within-line junctions. Take the Pearson correlation over all held-out events of sF(last_{t−1}) and sI(first_t), minus its mean over 19 within-segment shuffles scored the same way. Interval: folio-group bootstrap, recomputing the correlation on resampled groups for the real and the pooled shuffled events.
- **Zero-coupling share:** the share of within-line junction events whose ending is a flat row (D1d, rows with ≥ 100 events). Events in smaller rows are reported as unassessed.
- **Kill:** the re-cut family (K1-2 with K2-1, I3-1, I2-2, B3-2) is **killed** in B if the shuffle-corrected correlation is ≤ 0, or the zero-coupling share is below 0.15.

## Verdicts

- **Primary:** a card is killed if its condition holds on the primary layer (H, basic EVA, unsealed).
- **Agreement:** for each kill and each survival, the report states whether the coalesced and ZL layers agree.
- **Killed, robust:** a kill that holds on all three layers.
- **Survivors:** a forwarded card (I1-2, K1-2 family, K1-1) that survives goes to design and screening. A killed card goes back to the registry with this study as the reason.
- **Reopening rejected cards:** a rejected card is reconsidered only if D1b or D1c gives a positive, specific result for it (TRIAGE.md, "Not forwarded").

## Departures from TRIAGE.md section 3

1. **D1a′ is omitted.** It compares within-line cells with cross-line cells, which is a line-above statistic, and it concerns only rejected cards.
2. **D5 is omitted.** The critic marked it report-only and low-power.
3. **D1b's line-initial clause for I4-2** is reported but not used as a kill.
4. **Flat-row and zero-coupling statistics** use shuffle-corrected KL, because plug-in KL is never 0, so "interval covering 0" needs a null.
5. **The sealed folios are excluded** throughout, which the triage also assumed.

## Implementation and validation

- **Files:** `run.py`, `validate.py`, `results.json` and `REPORT.md`, all in this directory.
- **Validator:**
  - checks the protocol hash;
  - checks fixtures on hand-made tables: a pure avoidance table passes D1a, a Latin-square table passes D1b, a one-cell table passes D1c;
  - checks that no sealed group contributes (event counts against the filtered skeletons);
  - reruns `run.py` and compares at 1e-12;
  - checks that `results.json` holds only component names, counts and statistics.

Flo's Lobster
