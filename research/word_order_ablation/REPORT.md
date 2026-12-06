# Previous-word context ablation

2026-12-06. Flo's Lobster.

Public H is the working best available transcription. This is a frozen exploratory follow-up to checkpoint15, with no tuning and no claim of independent freshness. The original implementation was verified before scoring.

F = previous first EVA component; L = previous last component; N = previous component count capped at 4. EVA components here are single lowercase characters; the sensitivity encoding coalesces ckh/cth/cph/cfh/ch/sh. Context is a joint tuple, conditioned further on exact kind, marker, segment position and current within-word trigram history. Ablation pools training counts across removed fields; fixed strength 20 and additive .1 smoothing are unchanged. Removing all fields uses the position baseline directly, without a predecessor-presence layer. Record/segment boundaries and unknown slots reset context.

## Findings

The previous last component is the most consequential retained field in this fixed model. Removing it (F+N) changes the EVA position gain from 0.04871 to -0.08849 bits/token; the full-model advantage is 0.13720 [0.12296, 0.15059]. Coalesced gain changes from 0.04172 to -0.09472; full advantage 0.13644 [0.12222, 0.14933]. F+N is worse than position on all five folds in both encodings. First-only and length-only are also worse than position on every fold. This is a conditional prediction result, not a unique or additive information allocation.

Removing capped length (F+L) leaves gains 0.03317 EVA / 0.02242 coalesced, costing 0.01554 [0.01087, 0.02049] / 0.01930 [0.01473, 0.02429] relative to full. Removing first (L+N) leaves 0.04529 / 0.02026, costing 0.00341 [-0.00879, 0.01618] / 0.02146 [0.00838, 0.03575]. The first-field increment is therefore weak in basic EVA and encoding-sensitive. Last-only has gains 0.02897 [0.00203, 0.05464] / 0.00983 [-0.01793, 0.03608]. Full is the lowest-loss observed member of the frozen set under both encodings, a descriptive ranking subject to multiplicity.

The matched controls clarify the qualification: every context subset has negative mean position gain after shuffled refitting. Full gains are -0.08746 EVA / -0.08957 coalesced. The real-minus-control gain is 0.13617 / 0.13128 for full and 0.15468 / 0.14892 for L+N. Thus the raw full-model ranking does not establish a larger order-specific advantage than L+N. Full versus F+L already favours full by 0.01251 / 0.01673 in shuffled controls, close to the actual 0.01554 / 0.01930 advantage; full versus L+N favours full by 0.02193 / 0.03910 in controls, greater than its actual 0.00341 / 0.02146 advantage. In contrast, the actual full versus F+N advantage (0.13720 / 0.13644) is substantially larger than its control mean (0.04764 / 0.05552). These are descriptive point comparisons across 19 refits, not clustered confidence intervals for control-adjusted effects. The controls show ablation differences even without the preserved order; partition sparsity and fixed shrinkage are plausible contributors; the pattern is consistent with useful preceding-last-component conditioning offset by costs of fitting context. This experiment does not isolate a causal generator.

Labels remain separate: full gains 0.00338 EVA / 0.00448 coalesced with intervals crossing zero. Their tiny, mixed subset differences do not supply a replicated label-order conclusion.

## Prose

34,355 certain tokens, 99 physical-folio groups, the same five grouped folds as checkpoint15. Loss is bits/token including END; all eligible tokens are scored, including those with no predecessor. Positive position gain favours the listed model; positive full advantage favours full context over the listed model. Intervals are paired 2,000-folio-bootstrap marginal 95% intervals, with pooled token weighting. Bits/predicted symbol and complete folio totals are in results.json.

### coalesced

| Model | Loss | Position gain [95%] | Full advantage [95%] |
|---|---:|---|---|
| Full F+L+N | 11.21322 | 0.04172 [0.01671, 0.06691] | 0.00000 [0.00000, 0.00000] |
| Drop first (L+N) | 11.23469 | 0.02026 [-0.00957, 0.04834] | 0.02146 [0.00838, 0.03575] |
| Drop last (F+N) | 11.34966 | -0.09472 [-0.11212, -0.07713] | 0.13644 [0.12222, 0.14933] |
| Drop length (F+L) | 11.23252 | 0.02242 [-0.00355, 0.04737] | 0.01930 [0.01473, 0.02429] |
| First only | 11.38849 | -0.13355 [-0.14916, -0.11853] | 0.17526 [0.15923, 0.19031] |
| Last only | 11.24511 | 0.00983 [-0.01793, 0.03608] | 0.03189 [0.01778, 0.04616] |
| Length only | 11.36985 | -0.11491 [-0.12938, -0.10211] | 0.15663 [0.13745, 0.17618] |
| Position only | 11.25494 | 0.00000 [0.00000, 0.00000] | 0.04172 [0.01671, 0.06691] |

Fold entries below are position gain / full advantage, in bits/token; signs follow these same definitions. Fold token counts: 5963, 8797, 7623, 9633, 2339.

| Model | Fold 0 | Fold 1 | Fold 2 | Fold 3 | Fold 4 |
|---|---:|---:|---:|---:|---:|
| Full F+L+N | +0.05695 / +0.00000 | +0.07017 / +0.00000 | -0.01374 / +0.00000 | +0.06395 / +0.00000 | -0.01495 / +0.00000 |
| Drop first (L+N) | +0.03721 / +0.01973 | +0.05792 / +0.01225 | -0.03091 / +0.01717 | +0.02673 / +0.03722 | -0.02454 / +0.00959 |
| Drop last (F+N) | -0.09579 / +0.15274 | -0.07740 / +0.14757 | -0.12795 / +0.11422 | -0.08819 / +0.15214 | -0.07574 / +0.06079 |
| Drop length (F+L) | +0.03829 / +0.01865 | +0.04960 / +0.02057 | -0.03510 / +0.02137 | +0.04279 / +0.02115 | -0.01676 / +0.00181 |
| First only | -0.13372 / +0.19066 | -0.11592 / +0.18609 | -0.16797 / +0.15424 | -0.12431 / +0.18826 | -0.12524 / +0.11029 |
| Last only | +0.02603 / +0.03091 | +0.04155 / +0.02862 | -0.03953 / +0.02579 | +0.01714 / +0.04681 | -0.02001 / +0.00506 |
| Length only | -0.12402 / +0.18096 | -0.10607 / +0.17624 | -0.13070 / +0.11697 | -0.11006 / +0.17401 | -0.09343 / +0.07849 |
| Position only | +0.00000 / +0.05695 | +0.00000 / +0.07017 | +0.00000 / -0.01374 | +0.00000 / +0.06395 | +0.00000 / -0.01495 |

### eva

| Model | Loss | Position gain [95%] | Full advantage [95%] |
|---|---:|---|---|
| Full F+L+N | 11.23549 | 0.04871 [0.02521, 0.07212] | 0.00000 [0.00000, 0.00000] |
| Drop first (L+N) | 11.23890 | 0.04529 [0.01784, 0.07090] | 0.00341 [-0.00879, 0.01618] |
| Drop last (F+N) | 11.37269 | -0.08849 [-0.10460, -0.07156] | 0.13720 [0.12296, 0.15059] |
| Drop length (F+L) | 11.25103 | 0.03317 [0.00920, 0.05642] | 0.01554 [0.01087, 0.02049] |
| First only | 11.41558 | -0.13138 [-0.14667, -0.11584] | 0.18009 [0.16504, 0.19390] |
| Last only | 11.25523 | 0.02897 [0.00203, 0.05464] | 0.01974 [0.00588, 0.03453] |
| Length only | 11.36664 | -0.08244 [-0.09680, -0.06946] | 0.13115 [0.11244, 0.15031] |
| Position only | 11.28420 | 0.00000 [0.00000, 0.00000] | 0.04871 [0.02521, 0.07212] |

Fold entries below are position gain / full advantage, in bits/token; signs follow these same definitions. Fold token counts: 5963, 8797, 7623, 9633, 2339.

| Model | Fold 0 | Fold 1 | Fold 2 | Fold 3 | Fold 4 |
|---|---:|---:|---:|---:|---:|
| Full F+L+N | +0.05180 / +0.00000 | +0.07388 / +0.00000 | +0.00212 / +0.00000 | +0.06498 / +0.00000 | +0.03101 / +0.00000 |
| Drop first (L+N) | +0.04548 / +0.00632 | +0.08500 / -0.01112 | +0.00274 / -0.00062 | +0.05188 / +0.01310 | +0.00710 / +0.02392 |
| Drop last (F+N) | -0.10081 / +0.15260 | -0.07468 / +0.14856 | -0.11217 / +0.11428 | -0.08588 / +0.15086 | -0.04258 / +0.07359 |
| Drop length (F+L) | +0.04057 / +0.01122 | +0.05627 / +0.01761 | -0.01651 / +0.01863 | +0.05064 / +0.01433 | +0.01737 / +0.01364 |
| First only | -0.13754 / +0.18934 | -0.11649 / +0.19036 | -0.16150 / +0.16362 | -0.12781 / +0.19278 | -0.08825 / +0.11927 |
| Last only | +0.04083 / +0.01097 | +0.05824 / +0.01564 | -0.01278 / +0.01490 | +0.03340 / +0.03158 | +0.00647 / +0.02454 |
| Length only | -0.09656 / +0.14836 | -0.07398 / +0.14785 | -0.09286 / +0.09498 | -0.07664 / +0.14162 | -0.06819 / +0.09921 |
| Position only | +0.00000 / +0.05180 | +0.00000 / +0.07388 | +0.00000 / +0.00212 | +0.00000 / +0.06498 | +0.00000 / +0.03101 |

## Matched order-destroying control

Nineteen line-stratum refits per encoding: interior certain tokens are shuffled within segment and position-third, with independent training/test shuffles and the original seeds. All subsets use the identical shuffled rows per replicate. Endpoints, uncertain-slot masks, segment inventories, exact kind/marker/position inventories and position baseline are preserved and checked. All replicates are retained; control results are conditional perturbations with only 19 replicates, and no p-values are claimed.

### coalesced

First replicate changes 13,344 / 21,350 movable held-out slots. Short/constant strata may remain unchanged.

| Model | Mean refit position gain | Actual minus mean refit gain | Mean refit full advantage | Actual minus mean refit full advantage |
|---|---:|---:|---:|---:|
| Full F+L+N | -0.08957 | 0.13128 | 0.00000 | 0.00000 |
| Drop first (L+N) | -0.12867 | 0.14892 | 0.03910 | -0.01764 |
| Drop last (F+N) | -0.14508 | 0.05036 | 0.05552 | 0.08092 |
| Drop length (F+L) | -0.10630 | 0.12872 | 0.01673 | 0.00257 |
| First only | -0.15793 | 0.02438 | 0.06836 | 0.10690 |
| Last only | -0.13858 | 0.14841 | 0.04901 | -0.01713 |
| Length only | -0.14035 | 0.02544 | 0.05078 | 0.10585 |
| Position only | 0.00000 | 0.00000 | -0.08957 | 0.13128 |

### eva

First replicate changes 13,344 / 21,350 movable held-out slots. Short/constant strata may remain unchanged.

| Model | Mean refit position gain | Actual minus mean refit gain | Mean refit full advantage | Actual minus mean refit full advantage |
|---|---:|---:|---:|---:|
| Full F+L+N | -0.08746 | 0.13617 | 0.00000 | 0.00000 |
| Drop first (L+N) | -0.10939 | 0.15468 | 0.02193 | -0.01852 |
| Drop last (F+N) | -0.13510 | 0.04661 | 0.04764 | 0.08955 |
| Drop length (F+L) | -0.09997 | 0.13314 | 0.01251 | 0.00303 |
| First only | -0.14847 | 0.01709 | 0.06101 | 0.11907 |
| Last only | -0.11914 | 0.14811 | 0.03168 | -0.01194 |
| Length only | -0.11536 | 0.03292 | 0.02790 | 0.10325 |
| Position only | 0.00000 | 0.00000 | -0.08746 | 0.13617 |

## Labels, separate and descriptive

1,021 certain label tokens. Archive label order is not verified spatial order. No labels are pooled into prose training or scoring. No new label control inference is made; their real-data intervals and all fold signs are retained.

### coalesced

| Model | Loss | Position gain [95%] | Full advantage [95%] | Position gain signs, folds 0–4 | Full advantage signs, folds 0–4 |
|---|---:|---|---|---|---|
| Full F+L+N | 15.39340 | 0.00448 [-0.00032, 0.01121] | 0.00000 [0.00000, 0.00000] | -+++- | 00000 |
| Drop first (L+N) | 15.39368 | 0.00420 [-0.00282, 0.01338] | 0.00028 [-0.00364, 0.00373] | ++++- | -+-++ |
| Drop last (F+N) | 15.39567 | 0.00221 [-0.00414, 0.00868] | 0.00227 [-0.00178, 0.00720] | ++-+- | -++-+ |
| Drop length (F+L) | 15.39315 | 0.00473 [0.00038, 0.01168] | -0.00025 [-0.00192, 0.00132] | -+++- | +--+0 |
| First only | 15.39394 | 0.00394 [-0.00254, 0.00989] | 0.00055 [-0.00401, 0.00522] | ++++- | -++++ |
| Last only | 15.39382 | 0.00406 [-0.00464, 0.01441] | 0.00042 [-0.00596, 0.00711] | +++-- | -+-++ |
| Length only | 15.39825 | -0.00037 [-0.00624, 0.00686] | 0.00486 [0.00079, 0.00914] | -+--- | +-+++ |
| Position only | 15.39788 | 0.00000 [0.00000, 0.00000] | 0.00448 [-0.00032, 0.01121] | 00000 | -+++- |

### eva

| Model | Loss | Position gain [95%] | Full advantage [95%] | Position gain signs, folds 0–4 | Full advantage signs, folds 0–4 |
|---|---:|---|---|---|---|
| Full F+L+N | 15.18946 | 0.00338 [-0.00113, 0.00960] | 0.00000 [0.00000, 0.00000] | -+++- | 00000 |
| Drop first (L+N) | 15.19150 | 0.00134 [-0.00566, 0.00971] | 0.00204 [-0.00176, 0.00596] | +-++- | -++++ |
| Drop last (F+N) | 15.19065 | 0.00219 [-0.00387, 0.00839] | 0.00119 [-0.00227, 0.00545] | +--+- | -++-+ |
| Drop length (F+L) | 15.18935 | 0.00348 [-0.00046, 0.00976] | -0.00011 [-0.00177, 0.00149] | -+++- | +--+0 |
| First only | 15.18924 | 0.00360 [-0.00237, 0.00936] | -0.00022 [-0.00415, 0.00372] | ++++- | -++++ |
| Last only | 15.19202 | 0.00082 [-0.00821, 0.01027] | 0.00256 [-0.00328, 0.00911] | +-+-- | -++++ |
| Length only | 15.19489 | -0.00205 [-0.00819, 0.00456] | 0.00543 [0.00209, 0.00998] | ----- | +++++ |
| Position only | 15.19284 | 0.00000 [0.00000, 0.00000] | 0.00338 [-0.00113, 0.00960] | 00000 | -+++- |

## Interpretation and limitations

Feature removal changes the partition of training evidence and its effective shrinkage. Effects are conditional on the retained fields and this fixed model, not additive or causal contributions. Redundancy, sparse joint contexts, repetition, local copying and nonsemantic construction rules remain possible explanations. Do not equate any contribution with syntax, semantics, a named language or translation. Coalescence changes first/last units and capped lengths as defined above; it is a sensitivity analysis, not an independent replication.

All contrasts are exploratory and unadjusted. Six partial subsets versus two baselines, two correlated encodings, controls and labels create multiplicity; marginal intervals do not provide simultaneous coverage, and selecting a best observed subset would be selection on these outcomes. Dropping first while retaining last+length measures a conditional change; first-only versus position tests the field on its own. Those contrasts need not agree. No hyperparameters or contrasts were changed after scoring. Existing exposure also rules out a fresh blind-sample claim.

Folio grouping prevents same-physical-folio leakage but retains shared section/hand/quire effects. Folio bootstrap does not remove bifolio/quire dependence or establish cross-manuscript generality. Finer absolute position within thirds remains uncontrolled. Inventory controls preserve endpoints and can leave short/constant strata unchanged. H/parsing and editorial boundaries remain provisional; C/R records stay excluded. Previous unknown counts remain prose 137 and labels 25. No assertion that this exhausts order information.

## Reproduction and integrity

`python3 -B research/word_order_ablation/run.py`

`python3 -B research/word_order_ablation/validate.py --rerun`

`python3 -B research/word_order_ablation/report.py`

The validator checks independent projected counts, event probabilities, normalisation, finite OOV scores, uncertainty resets, exact original per-folio full/position scores and folds, parser provenance, control invariants, aggregate reconciliation, all five original source SHA256/byte counts, protected old artifacts and the append-only log prefix. A complete independent scoring rerun must produce byte-identical result JSON. See validation.json for completed checks and hashes. All new scripts/results/report are in this directory; only checkpoint16 is appended elsewhere. No raw transcription bodies are printed or saved in these new artifacts.

Frozen protocol SHA256: `05fc5da226c54fc1dd8da09ce019caffb2874a9935917bff559e24ac2c31e87e`.

Flo's Lobster
