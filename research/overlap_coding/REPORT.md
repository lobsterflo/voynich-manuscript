# Bounded overlap-coding signature test

2026-12-06. Flo's Lobster.

**Conclusion:** The frozen narrow boundary signature is consistent under both encodings.
This is a test of a particular observable edge restriction and fixed predecessor proxy. It cannot identify overlap against ordinary word transitions or constrained generation, and cannot test an exact syllable/state mapping without plaintext/alignment assumptions. No plaintext, language, semantics or translation is inferred.

The first-component gain is positive on all five prose folds under both encodings; the first-minus-interior and first-minus-final contrasts are also positive on every fold. Interior and final gains are negative on every fold. Labels have small mixed effects with intervals crossing zero; no label boundary signature is established.

## Model family and what it predicts

Write U_i=g(X_i), S_i=h(U_i), C_i=E(S_{i-1},U_i). Source word X_i can influence both C_i and C_{i+1}. A restricted edge-carry instance writes C_i=(b(S_{i-1},U_i),r(U_i)). If preceding ciphertext shape reveals state, incoming carry remains visible at the first component and other dependencies do not dominate, predecessor information should improve first-component prediction more than interior/final prediction. Those extra assumptions are essential. A more general recurrence S_i=T(S_{i-1},X_i) can carry influence beyond the next word; the one-step family above deliberately bounds this test. Overlap can instead affect length, middle/end components, all components, or an unobservable/masked state. Transcription words/components need not correspond to source words/syllables/glyphs.

Algebraic toy examples (no fitted toy and no evidence about plaintext): let independent fair source bits be X_i. Encoder C_i=(X_{i-1},X_i,X_i) overlaps and yields an ideal first-component gain of one bit, zero interior/final gain. Exactly the same ciphertext distribution arises from a word generator that samples a fresh bit x and emits (last(previous word),x,x). Encoder C_i=(X_i,X_{i-1},X_i) still overlaps but concentrates the ideal gain in the middle. Encoder C_i=(X_i XOR X_{i-1},X_i,X_i) also overlaps, yet has zero first-component gain: the fresh current bit masks carry; predecessor plus the observed first component makes the middle predictable. These ideal calculations assume the relevant previous bit is observed; they are not fitted scores from our smoothed finite-data model. The validator verifies these ideal gain vectors by exhaustive enumeration of all eight fair-bit triples; no model is fitted. Thus overlap does not entail the tested edge signature.

## Frozen measurement

Public H is the provisional working transcription. Primary P prose and L labels are separately trained/scored. All parser resets, kind/marker/position-third conditioning, five physical-folio grouped folds, full predecessor shape (first,last,capped component count), token trigram history, additive .1 smoothing and strength-20 interpolations are inherited unchanged from checkpoint15. Basic EVA components are individual lowercase characters; coalescence joins ckh/cth/cph/cfh/ch/sh. No tuning, latent cipher search or LLM training. Prior exposure precludes a fresh-sample claim.

For each component, gain is log2(p_context/p_position). On each word of at least three components, B is its first gain, I its mean strict-interior gain and F its final gain; each eligible word has equal weight. No END in these measures; words without a predecessor remain included with zero gain. All words still enter fitting and whole-word reconciliation. B-I and B-F compare the same target words. Intervals use 2,000 paired physical-folio resamples, pooled eligible-word weighting, seed 61408. They are marginal exploratory 95% intervals, unadjusted for multiplicity.

The frozen descriptive conjunction requires B, B-I and B-F lower interval bounds above zero in both encodings, and each of these measures above the mean of each line/page frozen-model/refit control. It is not a confirmatory statistical test or a universal overlap criterion. Negative interior gain can reflect estimation costs, so positive contrasts alone are insufficient.

## Prose: eva

34,355 certain tokens; 99 folio groups; 31,743 eligible words, of which 26,988 have a certain predecessor. Unknown slots 137. Whole-word gain 0.04870887 bits/word reproduces checkpoint15. Narrow conjunction: **True**.

| Measure | Bits/eligible word | Marginal 95% interval |
|---|---:|---|
| B | +0.129314 | [+0.111404, +0.146122] |
| I | -0.012458 | [-0.015368, -0.009471] |
| F | -0.020743 | [-0.024279, -0.016904] |
| B-I | +0.141772 | [+0.124179, +0.157695] |
| B-F | +0.150057 | [+0.131203, +0.166513] |

Fold measures (signed values; all five folds retained):

| Fold | Eligible | B | I | F | B-I | B-F |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 5456 | +0.140062 | -0.012648 | -0.026945 | +0.152711 | +0.167008 |
| 1 | 8196 | +0.148065 | -0.011941 | -0.019229 | +0.160006 | +0.167294 |
| 2 | 6998 | +0.103748 | -0.017664 | -0.023741 | +0.121412 | +0.127490 |
| 3 | 8928 | +0.137020 | -0.010141 | -0.019694 | +0.147161 | +0.156714 |
| 4 | 2165 | +0.082101 | -0.006669 | -0.005482 | +0.088770 | +0.087583 |

Matched order-destroying controls use the exact checkpoint15 line/page strata and seeds: 49 held-out permutations with frozen real-training models and 19 independently shuffled train/test refits. All replicate per-folio totals and changes are saved in results.json. Values below are control means; parentheses give actual minus control mean. No control p-values or control-adjusted confidence intervals are claimed.

| Control | B | I | F | B-I | B-F |
|---|---:|---:|---:|---:|---:|
| line frozen | -0.016317 (+0.145631) | -0.018924 (+0.006466) | -0.018268 (-0.002475) | +0.002607 (+0.139165) | +0.001951 (+0.148106) |
| line refit | +0.006327 (+0.122987) | -0.018188 (+0.005730) | -0.022633 (+0.001889) | +0.024515 (+0.117258) | +0.028959 (+0.121098) |
| page frozen | -0.123535 (+0.252849) | -0.024682 (+0.012224) | -0.020996 (+0.000253) | -0.098852 (+0.240625) | -0.102538 (+0.252596) |
| page refit | -0.032930 (+0.162244) | -0.022982 (+0.010523) | -0.024392 (+0.003649) | -0.009948 (+0.151721) | -0.008538 (+0.158595) |

First replicate held-out changed/movable counts: line 13,344/21,350; page 23,276/24,676.

All-word disjoint buckets below use component-event weighting, so they differ from the matched eligible-word analysis. First includes singletons, final requires length >=2, interior excludes both edges. END is separate. Position/context entries are total bits.

| Bucket | Events | Position loss | Context loss | Gain bits/event |
|---|---:|---:|---:|---:|
| END | 34355 | 16065.38634 | 16297.81795 | -0.006766 |
| final | 33793 | 68606.18204 | 69346.44813 | -0.021906 |
| first | 34355 | 106187.49314 | 101808.23752 | +0.127471 |
| interior | 105896 | 196809.52255 | 198542.68737 | -0.016367 |

### Labels: eva, separate and descriptive

1,021 certain tokens, 903 eligible, 117 with predecessor; unknown slots 25. Archive label order is not verified spatial order. No label controls or pooled prose inference.

| Measure | Estimate [marginal 95%] | Fold values 0–4 |
|---|---|---|
| B | +0.000352 [-0.001626, +0.003221] | -0.001787, +0.003260, +0.000133, +0.001367, -0.001100 |
| I | -0.000018 [-0.000631, +0.000951] | -0.000954, -0.000789, -0.000128, +0.001262, +0.000000 |
| F | +0.001201 [-0.000347, +0.002856] | +0.003063, +0.000669, +0.001684, -0.000328, +0.000000 |
| B-I | +0.000369 [-0.001461, +0.003096] | -0.000833, +0.004049, +0.000261, +0.000106, -0.001100 |
| B-F | -0.000849 [-0.002944, +0.002122] | -0.004850, +0.002591, -0.001551, +0.001695, -0.001100 |
## Prose: coalesced

34,355 certain tokens; 99 folio groups; 31,006 eligible words, of which 26,331 have a certain predecessor. Unknown slots 137. Whole-word gain 0.04171614 bits/word reproduces checkpoint15. Narrow conjunction: **True**.

| Measure | Bits/eligible word | Marginal 95% interval |
|---|---:|---|
| B | +0.123894 | [+0.103329, +0.142390] |
| I | -0.018740 | [-0.022585, -0.014377] |
| F | -0.017340 | [-0.020617, -0.013955] |
| B-I | +0.142634 | [+0.121842, +0.160170] |
| B-F | +0.141234 | [+0.120596, +0.159378] |

Fold measures (signed values; all five folds retained):

| Fold | Eligible | B | I | F | B-I | B-F |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 5368 | +0.137174 | -0.016366 | -0.021905 | +0.153541 | +0.159080 |
| 1 | 8083 | +0.145223 | -0.016168 | -0.015006 | +0.161390 | +0.160228 |
| 2 | 6789 | +0.096466 | -0.027476 | -0.021973 | +0.123942 | +0.118439 |
| 3 | 8704 | +0.134958 | -0.016023 | -0.014485 | +0.150981 | +0.149443 |
| 4 | 2062 | +0.049311 | -0.017713 | -0.011408 | +0.067024 | +0.060719 |

Matched order-destroying controls use the exact checkpoint15 line/page strata and seeds: 49 held-out permutations with frozen real-training models and 19 independently shuffled train/test refits. All replicate per-folio totals and changes are saved in results.json. Values below are control means; parentheses give actual minus control mean. No control p-values or control-adjusted confidence intervals are claimed.

| Control | B | I | F | B-I | B-F |
|---|---:|---:|---:|---:|---:|
| line frozen | -0.028768 (+0.152661) | -0.022949 (+0.004209) | -0.015231 (-0.002109) | -0.005819 (+0.148452) | -0.013537 (+0.154771) |
| line refit | -0.006231 (+0.130125) | -0.022204 (+0.003464) | -0.017569 (+0.000229) | +0.015973 (+0.126660) | +0.011338 (+0.129896) |
| page frozen | -0.140638 (+0.264531) | -0.027844 (+0.009104) | -0.016073 (-0.001267) | -0.112794 (+0.255427) | -0.124565 (+0.265799) |
| page refit | -0.048060 (+0.171954) | -0.027348 (+0.008607) | -0.018327 (+0.000987) | -0.020712 (+0.163346) | -0.029733 (+0.170967) |

First replicate held-out changed/movable counts: line 13,344/21,350; page 23,276/24,676.

All-word disjoint buckets below use component-event weighting, so they differ from the matched eligible-word analysis. First includes singletons, final requires length >=2, interior excludes both edges. END is separate. Position/context entries are total bits.

| Bucket | Events | Position loss | Context loss | Gain bits/event |
|---|---:|---:|---:|---:|
| END | 34355 | 15309.08049 | 15521.34362 | -0.006179 |
| final | 33775 | 68307.67070 | 68993.47354 | -0.020305 |
| first | 34355 | 114483.30966 | 110398.94828 | +0.118887 |
| interior | 87409 | 188563.43756 | 190316.57500 | -0.020057 |

### Labels: coalesced, separate and descriptive

1,021 certain tokens, 895 eligible, 112 with predecessor; unknown slots 25. Archive label order is not verified spatial order. No label controls or pooled prose inference.

| Measure | Estimate [marginal 95%] | Fold values 0–4 |
|---|---|---|
| B | +0.001432 [-0.001515, +0.005765] | -0.001795, +0.003318, +0.001840, +0.003476, -0.001117 |
| I | -0.000118 [-0.000603, +0.000597] | -0.001001, -0.000201, -0.000252, +0.000779, +0.000000 |
| F | +0.001374 [-0.000023, +0.002925] | +0.003089, +0.000688, +0.002241, -0.000324, +0.000000 |
| B-I | +0.001550 [-0.001244, +0.005725] | -0.000794, +0.003518, +0.002091, +0.002697, -0.001117 |
| B-F | +0.000058 [-0.002817, +0.004217] | -0.004884, +0.002630, -0.000401, +0.003800, -0.001117 |

## Interpretation and limits

The frozen descriptive conjunction is met: order-sensitive predictive benefit is concentrated at the first component in this fixed model, while adding predecessor context costs predictive accuracy in the interior/final components. The first-component gain itself has an interval above zero. This does not isolate unique information; refit controls themselves show some edge contrasts from fitting costs. The pattern remains compatible with ordinary word-transition dependencies, copying, constrained generation, or an overlap process with suitable hidden variables. Even an exact distributional match would not identify which generated the text. The result supports only this observable signature. It does not identify overlap, and it does not test the many overlapping encoders without this signature.

Event gains are conditional on current-word trigram history. Later components already reveal part of the word/state; shrinkage, context sparsity, source correlations and representation change can move gains between locations. They are not unique/causal information allocations. Position thirds leave finer positions uncontrolled. Length >=3 conditions a diagnostic population, and coalescence changes that population. The inherited resets prevent testing carry across uncertainty or segment/record boundaries. Label ordering, provisional H/parser boundaries, unresolved hand/section/quire effects and bifolio/quire dependence remain limitations. Controls preserve endpoints and leave some short/constant strata unchanged. They destroy only the permitted order within fixed strata. No adjusted all-class quire-transfer design is feasible from the inherited metadata.

## Reproduction and integrity

Run `python3 -B research/overlap_coding/run.py`, then `python3 -B research/overlap_coding/report.py`, then `python3 -B research/overlap_coding/validate.py --rerun`. The full rerun is retained under rerun/. Validation checks event arithmetic/partitions, normalization/OOV, short-word and reset fixtures, source parse provenance, old per-folio scores/folds and all original control whole-word results, component baseline invariance, aggregate reconciliation, all five source hashes/byte counts, protected prior-artifact hashes and append-only log prefix. Complete rerun must give byte-identical result JSON. See validation.json for completed checks and artifact hashes. No transcription bodies are printed or saved in new artifacts. No prior artifact/source/transcription is changed; only checkpoint17 is appended outside this directory.

Frozen protocol SHA256: `a7f0ae370190dd0fd144ff0b75756d69a75274a91e0f0fa4f37688f941fe7365`.
Results SHA256: `6bb7ff1eccaea998971e82efeb66c80baa07f7396e7cc4cb0e8cff743ee2fd4f`.

Flo's Lobster
