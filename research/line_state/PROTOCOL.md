# Study 2c: is there a line-level state carried along the line? — frozen protocol

2026-12-07 — Flo's Lobster. Log checkpoint 28. Tests the maintainer's proposal: a recursive or run-length-like encoding that resets at every line, where earlier choices or input change the rest of the line. Frozen before any value in this study is computed.

**Exploratory.** It is motivated by Study 2b (the coupling stops at line breaks; line effects only at positions 1 and last) and by one unplanned observation in Study 2b's D4: in Currier B, similarity at horizontal distance 2 (ratio 1.076, identity 1.24) exceeds distance 1 (1.011, 1.01).

**Data and settings.**
- Public H prose skeletons (`research/signature/battery.py`), Currier A and B separately.
- Basic EVA is primary, ch/sh coalescence a sensitivity arm. M4 uses basic EVA only: i and e runs are unchanged by coalescence.
- Physical-folio folds as before.
- Seeds derive from 28061408. Bootstraps: 2,000 folio-group draws, numpy PCG64 seed 28061408.
- Aggregate output only: no token types are reported by name.

## M1. Memory beyond the previous token (primary)

**Events:** consecutive certain tokens t(i−k), …, t(i−1), t(i) inside one segment, for k = 2 (primary) and k = 3 (secondary).

**Target:** first(t(i)). **First-order context:** x1 = last(t(i−1)).

**Model:** first order, q1(y | x1), is the checkpoint 21 model (additive .1 unigram over the train-only vocabulary plus UNK, strength-20 shrinkage). The extended model adds xk = last(t(i−k)):

q2(y | xk, x1) = (c(xk, x1, y) + 20·q1(y | x1)) / (n(xk, x1) + 20),

with unseen (xk, x1) falling back to q1. The extended model is fitted out-of-fold, and the gain is the mean of log2 q2 − log2 q1 per event. A secondary variant uses xk = first(t(i−k)).

**Null (conditional permutation):** within each (fold, x1) stratum, permute the xk values among events, 19 replicates (`random.Random(28061408 + r)`). This keeps the joint distribution of x1 and the target exactly, and keeps xk's distribution given x1, but removes any information xk adds beyond x1.

**Excess:** real − null mean. **Rule:** memory is **present** in a stratum if the k = 2 excess has a bootstrap interval excluding zero and a positive point estimate, under basic EVA.

## M2. Does the line behave as a unit beyond its edges?

Use lines with at least 8 slots. The **early part** is the certain tokens at slot positions 2–4; the **late part** is those at positions 6 to (length − 1). Line edges are excluded to remove the edge forms. For each part, take the component frequency distribution, counting all components of its tokens.

- **Within-line distance:** JSD(early(L), late(L)).
- **Page reference:** the mean JSD(early(L), late(L′)) over other qualifying lines L′ on the same page.
- **Neighbour reference:** the same, over L′ in {L−1, L+1} only.

**Cohesion** = reference − within-line, averaged over lines, in bits; positive means a line's early and late parts are more alike than parts from different lines.

**Null:** permute late parts among the qualifying lines of each page, 19 replicates (`random.Random(28061408 + 100 + r)`), and recompute.

**Excess:** real − null mean, for both references, with a bootstrap interval.

**Rule:** **line cohesion present** if the neighbour-reference excess has an interval excluding zero and a positive point estimate. The neighbour reference separates a line-specific state from slow drift down the page.

## M3. The distance profile within lines

For horizontal distances d = 1…5 (slot distance in the flattened line, both tokens certain), compute mean edit similarity and the identity rate. Same similarity as Study 2b.

**Null:** within-line token shuffles, 19 replicates (`random.Random(28061408 + 200 + r)`).

**Ratios:** observed ÷ null mean, with bootstrap intervals from per-group observed and null sums. Also report how concentrated the distance-2 identity excess is: the share of excess identical pairs contributed by the 10 most frequent contributing types, as a number only.

**Rule:** the **distance-2 peak** is confirmed in a stratum if the d = 2 identity ratio's interval excludes 1 and lies entirely above the d = 1 interval.

## M4. Run-length signatures (basic EVA, descriptive)

For each token, take the longest run of `i` and the longest run of `e`: 0, 1, 2, 3 or 4+.

1. Report the distribution of non-zero run lengths and the successive ratios P(k+1) ÷ P(k).
2. **Dependence on the previous token:** the out-of-fold gain for predicting the current token's run class from the previous token's run class (same smoothing as the checkpoint 21 model), minus a null of within-segment token shuffles (19 replicates, `random.Random(28061408 + 300 + r)`).
3. **Line edges:** JSD between the run-class distribution of line-initial or line-final tokens and that of interior tokens, minus the same quantity under within-line shuffles (19 replicates, `random.Random(28061408 + 400 + r)`).

**Interpretation:** run-length coding of a plaintext predicts runs that look like counts and a line-final excess (a pending run flushed at the end of the line). No pass/fail rule is set for M4.

## Interpretation (fixed now)

A line-carried state would show up as:
- memory beyond the previous token (M1);
- line cohesion relative to neighbouring lines (M2);
- possibly a structured distance profile (M3).

If M1 and M2 are both absent, a carried state with observable effects on these features is not supported, although a state invisible to them cannot be excluded. Any positive result is exploratory and would enter Study 3 as a simulator family: French and comparator plaintexts encrypted line by line with a resetting, text-dependent state. No result identifies a language.

## Validation

The validator only reads and recomputes:
- fixtures for triple extraction, the hierarchical model (it must reduce to the first-order model when every extended context is unseen), the conditional permutation (it must preserve (fold, x1, target) multisets), the part extraction and JSD, and the run-length counter;
- hashes;
- consistency of the d = 1, 2, 3 similarity values with Study 2b D4 (identical definitions);
- an optional full rerun outside the repository at 1e-12 relative tolerance.

Flo's Lobster
