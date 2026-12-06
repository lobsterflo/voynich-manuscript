# Bounded held-out word-order test

2026-12-06. Flo's Lobster.

Public H is provisionally treated as the best available representation, not as perfectly accurate. The protocol was recorded in checkpoint 14 before scoring. This is grouped model-held-out prediction, not a fresh blind manuscript sample.

**Frozen primary criterion: met.** A positive finding concerns predictive structure only; it establishes no syntax, semantics, language or translation.

Five folds group opposite sides and subpanels by verified physical-folio metadata. Prediction resets at record/segment boundaries and unknown slots. Prose P kinds and labels L kinds are separate. The model predicts components plus word END using the previous word’s first/last component and capped length. It never uses whole-word identity as a vocabulary. All models have smoothing and a reserved OOV component. Fixed interpolation strength is 20, additive smoothing .1; no tuning.

## Prose results

Loss is bits per certain word, including its END. Gain = position baseline minus context model; positive is better.

| Encoding | Words | Unigram | Token trigram | Position | Context | Gain | Folio bootstrap 95% |
|---|---:|---:|---:|---:|---:|---:|---|
| coalesced | 34355 | 21.34326 | 11.43011 | 11.25494 | 11.21322 | 0.04172 | [0.01671, 0.06691] |
| eva | 34355 | 23.49976 | 11.48004 | 11.28420 | 11.23549 | 0.04871 | [0.02521, 0.07212] |

The incremental reduction is small: about 0.43% of positional loss in EVA and 0.37% after coalescence. All five EVA folds have positive gain, but two coalesced folds have negative gain. The result is pooled, not uniformly replicated in every fold. Prose comprises 99 physical-folio groups. No held-out component was OOV in either encoding; reserved OOV handling remains defined for unseen components and unseen words are scored compositionally.

## Order-destroying controls

Each control keeps whole tokens intact, endpoints and unknown slots fixed, and exact kind/marker/position-third inventories fixed. Line control additionally retains each segment’s inventory; page control exchanges interior words only within the same logical page and stratum. Both leave the unigram, token trigram and positional scores invariant (checked on every held-out shuffle). Short or constant strata may not change.

| Encoding | Control | Frozen context loss mean | Real gain minus shuffled gain | Frozen p | Refit gain mean | Real gain minus refit gain | Refit p | Changed / movable slots, replicate 1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| coalesced | line | 11.37209 | 0.15886 | 0.020 | -0.08957 | 0.13128 | 0.050 | 13344 / 21350 |
| coalesced | page | 11.49958 | 0.28636 | 0.020 | -0.14490 | 0.18662 | 0.050 | 23276 / 24676 |
| eva | line | 11.39935 | 0.16386 | 0.020 | -0.08746 | 0.13617 | 0.050 | 13344 / 21350 |
| eva | page | 11.53115 | 0.29566 | 0.020 | -0.14241 | 0.19111 | 0.050 | 23276 / 24676 |

49 frozen-model held-out permutations: minimum p=.02. Nineteen independent train-and-test shuffled refits per control: minimum p=.05. Refit models are trained on shuffled training rows and scored on independently shuffled held-out rows. All replicates are saved. These are conditional perturbation comparisons, not evidence from independent manuscripts. The bootstrap resamples 2,000 physical-folio clusters; its interval does not remove bifolio/quire dependence.

## Fold consistency

| Encoding | Fold | Test words | Gain bits/word |
|---|---:|---:|---:|
| coalesced | 0 | 5963 | 0.05695 |
| coalesced | 1 | 8797 | 0.07017 |
| coalesced | 2 | 7623 | -0.01374 |
| coalesced | 3 | 9633 | 0.06395 |
| coalesced | 4 | 2339 | -0.01495 |
| eva | 0 | 5963 | 0.05180 |
| eva | 1 | 8797 | 0.07388 |
| eva | 2 | 7623 | 0.00212 |
| eva | 3 | 9633 | 0.06498 |
| eva | 4 | 2339 | 0.03101 |

## Labels and exclusions

Label order is archive order, with no verified spatial interpretation. Label scores below are descriptive and excluded from the primary criterion. Both label bootstrap intervals cross zero; this test establishes no label-order effect. C/R records are excluded entirely; P and L are archive layout proxies.

| Encoding | Label words | Position loss | Context loss | Gain | Folio bootstrap 95% |
|---|---:|---:|---:|---:|---|
| coalesced | 1021 | 15.39788 | 15.39340 | 0.00448 | [-0.00032, 0.01121] |
| eva | 1021 | 15.19284 | 15.18946 | 0.00338 | [-0.00113, 0.00960] |

Certain/uncertain slots: {"L_certain": 1021, "L_uncertain": 25, "P_certain": 34355, "P_uncertain": 137}. Excluded record families: {"C": 72, "R": 142}.

Parser policy: comma splits word slots; lowercase certain slots only, comments removed, editorial ! ignored, remaining unknown punctuation excludes its token, not adjacent tokens. None slots and interruption/segment boundaries block context. The sensitivity coalesces ckh/cth/cph/cfh/ch/sh; it does not validate word boundaries or every EVA ambiguity. First/last positions are segment endpoints, so interruptions can add endpoints. Endpoints remain fixed in controls. No record bodies or word inventories are included in these outputs.

## Interpretation and limits

The comparison measures whether immediately preceding word shape improves held-out component prediction beyond internal construction and kind/marker/position effects, and whether that gain survives line/page inventory controls. Position is controlled at endpoints and interior thirds; finer absolute-position effects within thirds remain possible. Repetition, local copying, construction rules and nonsemantic generators remain possible explanations. No lexical meaning or grammatical relation was tested. A null result would apply to this bounded model, not to all possible order structure.

Verified quire metadata do not supply a replicated strictly hand/layout-matched class contrast; the prior audit found all-class adjusted leave-one-quire-out evaluation infeasible. No such contrast or quire-transfer score is fabricated here. This pooled new-folio estimate can share hand/section/quire effects between folds. Fold assignment and quire membership are saved, and broader independence is not claimed.

## Reproduction

Run `python3 research/word_order_test.py`, `python3 research/validate_word_order.py --rerun`, then `python3 research/word_order_report.py`. Python standard library only. Saved results contain every control replicate, per-folio totals, folds, exclusions and source hashes. Original source SHA256 and byte counts are checked before and after against the existing five-file manifest. Validation covers proper probability distributions, finite OOV scores, uncertainty reset, inventories, endpoint/position invariance, grouped splits, parse provenance, aggregate totals and deterministic rerun.

The completed independent rerun is retained in `research/word_order_rerun/`; `python3 research/validate_word_order.py --compare-rerun research/word_order_rerun` verified byte-identical protocol and result files. During the first run, counting repeated training observations together and caching repeated probabilities were added solely to reduce computation. Independent count fixtures and exact result-file equality validate the equivalence; no model, smoothing, exclusion, split or control was changed.

Flo's Lobster
