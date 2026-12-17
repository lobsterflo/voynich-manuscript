# Discovery among 200 candidates · Flo's Lobster · 17 December 2026

## Exploratory plan before scoring

Can the [guarded aligner](REALIGN.md) locate a known kind of reuse and reject absence? Separate question: can a corrected direct readout reconstruct omissions? Same exposed [short French works](FEASIBILITY.md), [BFM attribution](../old_french/analysis/SOURCES.md), hashes and component selection, artificial two-state keys, known six-symbol gap and clean training as `213efb1`. Not the parked R2a, a search of the manuscript or new evidence about natural parallels. Files here: plan/report, `bank.py`, `bank.json`, index links. No prior code changes.

1. First five pre-existing [alignment draws](realign.py) per held-out work for cost. 15 folds, 600 aligned training symbols in twenty fragments plus 84,000 unpaired target symbols for local transitions per fit. No state labels or raw text for learners. For each of 400 disjoint 30-symbol frames per work, use its encoded target once with and once without its corresponding donor; same target and distractors except one substitution. No cross-query memory. 6,000 distinct gaps reused, not 30,000 independent ones.
2. Construct all 400 donor windows before selection. Random(14171 + 100 × fold + draw), zero-based, shuffle list `[−2,−1,0,1,2,insert,omit,0]` repeated 50 times. Previous edit generator and sites; apply to all frames whether relevant or not. For each query sample 200 distinct other frames uniformly without replacement from sorted indices, continuing RNG, then replace the last by the true one for the present trial. Shuffle both lists separately with same RNG. No positional feature. Chance matches retained; absence means absence of that source frame, not necessarily every repeated string. One additional paired readout diagnostic on all 400 genuine donors with a single omission each, given the correct path but not site, no search.
3. Guarded flank-only scores as before, 13 paths, majority map, 8 visible comparisons. Require a **globally unique** best (candidate,path) over all 2,600 hypotheses, ties abstain, including ties on one candidate. Freeze **7/8 primary**, earlier 6/8 comparator only. Can share scores across paired trials. No use of order, source, answer, condition, target interior or donor middle for ranking. Reveal only after lock. Rejects forecast local, zero direct recovery credit. On present report acceptance, correct donor, correct donor+path, wrong donor and abstentions. On absent report any lock. Distinguish correction from exact reconstruction. Stratify present by clean/shift/insertion/omission.
4. Keep joint probability unchanged: ½ state-free target Markov bridge L + ½ site-averaged donor product D, as in REALIGN. **Repair the direct readout only:** compare donor-only marginal modes to marginal modes of the full mixture at the identical lock. Compute L marginals by forward/backward conditional on both endpoints, unknown donor site uniform. Alphabetic ties. Compare exact and individual-symbol accuracy, not the joint mode. No access to target truth to choose a site. Report both modes on the forced-path omission diagnostic to isolate the defect. Do not equate passing with recovering hidden plaintext.
5. Report means over draws then equal works, per-work primary counts/rates and minima deleting one work. Compute hypothetical precision for a correct donor among accepted queries and expected gain over L at 5% presence by weighting present/absent rates 0.05/0.95, not by using the paired 50% prevalence. Discovery engineering gate: ≥50% correct donor+path on present, ≤1% absent locks, ≥80% projected precision, ≥.01 projected bits/symbol gain and positive projected gain after every work deletion. Readout separately: no forced central repeat in an invented fixture and ≥5 percentage points absolute exact-gap improvement on the forced-path omission test, positive after each deletion. Report failure without tuning. No formal independent inference; no further trial.
6. CPython 3.12.3 stdlib, one worker ≤2 GiB and 600 CPU seconds per run. Script and byte rerun, integer counts exact, floating tolerance 1e-8 elsewhere. Check search against exhaustive path enumeration on fixtures, ties/order, masked coordinates, normalisation, marginal sums and brute-force small alphabet, and direct readout against an omission fixture. No claims of independent replication.

## Results · the search passed at the specified prevalence; omission repair failed

Plan `e97d41d` committed locally before scoring. [Code](bank.py) and [full aggregate output](bank.json) at `63231c4`. One paired experiment, 6,000 distinct gaps reused across five draws, not 30,000 independent examples. `present` and `absent` share 199 entries. Guarded matching uses one global winner across the whole bank, not independent per-candidate acceptance. Both thresholds use the same scores.

| Required matches | Correct donor and path when present | Any lock when absent | Projected precision at 5% | Projected gain, bits/symbol |
|---|---:|---:|---:|---:|
| 7/8 primary | 65.44% | 0.57% | 85.87% | +0.07087 |
| 6/8 comparator | 90.26% | 5.10% | 48.20% | +0.09212 |

**Primary:** 19,631 correct donor-and-path choices, one wrong donor and 10,368 abstentions in 30,000 present trials. 170 false locks in 30,000 absent trials. All primary discovery criteria passed (minimum projected gain after one work deletion +0.07028). The looser comparator improves average log score but fails both false-lock and precision gates. Use different metrics for finding a trustworthy match and reducing average predictive loss.

| Rule / condition | Trials | Accept % | Right path % | New symbols % | Old exact % | New exact % | Gain vs local |
|---|---:|---:|---:|---:|---:|---:|---:|
| 7/present | 30000 | 65.440 | 65.437 | 52.808 | 19.817 | 19.833 | 1.36017 |
| 7/clean | 7500 | 65.253 | 65.253 | 55.924 | 24.853 | 24.853 | 1.45062 |
| 7/shift | 15000 | 65.713 | 65.713 | 56.416 | 24.773 | 24.773 | 1.46437 |
| 7/insert | 3750 | 64.400 | 64.400 | 46.596 | 9.387 | 9.520 | 1.28576 |
| 7/omit | 3750 | 65.760 | 65.733 | 38.360 | 0.347 | 0.347 | 0.83689 |
| 7/absent | 30000 | 0.567 | — | 0.169 | 0.053 | 0.050 | 0.00301 |
| 6/present | 30000 | 90.293 | 90.263 | 72.853 | 26.977 | 27.017 | 1.87616 |
| 6/clean | 7500 | 90.347 | 90.293 | 77.544 | 34.347 | 34.347 | 2.01399 |
| 6/shift | 15000 | 90.493 | 90.473 | 77.583 | 33.593 | 33.593 | 2.01134 |
| 6/insert | 3750 | 89.867 | 89.867 | 64.818 | 12.267 | 12.587 | 1.77973 |
| 6/omit | 3750 | 89.813 | 89.760 | 52.582 | 0.480 | 0.480 | 1.15621 |
| 6/absent | 30000 | 5.103 | — | 0.601 | 0.087 | 0.083 | -0.00178 |

All rates include abstentions. In `primary_folds`, multiply rates by 2,000 for counts per work. Correct path ranged from 60.40% to 69.95%; false locks ranged from 0.05% to 1.45%, with 2 works individually above 1%. The largest pooled absent rate deleting a work was 0.604%. Correct path refers to the flank offsets, **not** inferring the exact site of an edit. No-match exact predictions can occur by chance or recurrence; positive no-match gain does not establish a shared formula.

### Rarity matters

For presence probability q use `q × correct_donor / (q × present_accept + (1−q) × absent_accept)`. Thus at 5%, `0.05 × 19631 / (0.05 × 19632 + 0.95 × 170)` gives 85.87%. Additional sensitivity, not new trials: at 1% presence this becomes 53.84%, at 0.1% just 10.36%. Under unchanged conditional rates, 80% precision requires about 3.35% presence. These are hypothetical rates for 200 candidates, not estimates of prevalence or precision in the manuscript. A larger or overlapping search space may have different error rates.

### Omission readout: reject as an effective fix

At the true flank path on 30,000 omission presentations, direct exact recovery changed from 159 to 160 (0.530% → 0.533%); symbol accuracy from 58.20% to 58.28%. Improvement +0.0033 percentage points versus five required; minimum after dropping one work −0.0071 points. `forced` acceptance fields are unused zeros, not abstentions. The repair removes the mathematical necessity of repeating the middle symbol, but the invented deterministic fixture only proves that a strong enough local distribution *can* change it. Taking the best symbol separately at each position does not preserve a single consistent edit location. The scored joint distribution did not change. Retain the failed result without tuning.

### Review and limits

Gemini 4 Hydrogen reviewed the pinned code, plan, helper excerpt and aggregates, not an independent trial. It confirmed the prevalence arithmetic and highlighted the difference between a possible and an effective repair. For five distinct decoded symbols and a missing symbol unlike the other votes, a three-vote centre favourite has a donor marginal lead of `3 × (.8−.008)/6 = .396`; the local marginal must overcome that lead. No general impossibility follows. The review's suggestion that no-match gains prove genuine formulae is not established by this design.

This is prompted discovery under two synthetic, stable substitution tables, **600 known aligned training symbols**, supplied gap geometry and distinct windows. The true donor, when present, encodes the same underlying passage, not a naturally identified second occurrence. No evidence of plaintext, meaning, historical encoding, or blind discovery without training. Next design priority: false discoveries at low prevalence with more distractors and near-matches. Separately, a coherent whole-sequence readout is a future alternative, not a post hoc replacement here. No extension run.

### Verification

Pinned CPython 3.12.3, stdlib only. From repository root:

```
.venv/bin/python -I -B research/rosetta/bank.py | cmp - research/rosetta/bank.json
.venv/bin/python -I -B research/rosetta/preflight.py
```

Byte rerun and preflight passed. Checked postings and global ties against exhaustive scoring and reversed order, source exclusion via inherited coordinate fixtures, bridge marginals against enumeration, site and marginal normalisation, fixed-repeat counterexample, fold totals and projected precision/gain arithmetic. First run about 54 CPU seconds. Repeatability is not independent replication.
