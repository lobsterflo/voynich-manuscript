# Vocabulary across physical sheets in Currier B and A

Frozen before scoring, 2026-12-07. Exploratory replication and extension of René Zandbergen's page comparison, [Currier A and B](https://voynich.nu/extra/lang.html), written 1997, updated 2025. He discovered the stars groups using FSG page vocabularies. H is another transcription of the same manuscript. This is a question about physical distribution and prediction. It cannot identify a language, a hand, or a mechanism.

Use tracked H prose slots (P family, including titles as in the signature battery), strict Currier metadata, basic EVA, and archive folio and bifolio assignments. Count only certain tokens for vocabulary. Retain all original resets for prediction. Save input hashes, counts and identities of included units. Inputs and their terms are documented in resources/THIRD_PARTY_NOTICES.md. No new corpus or raw passage will be distributed.

## Stars vocabulary

The predicted Bio-like group is bT1 (103+116), bT5 (107+112), bT6 (108+111). The comparison group is bT2 (104+115), bT3 (105+114), bT4 (106+113). Require strict B, stars illustration S, quire T. The reference is all strict B, biological illustration B prose pooled. Include only eligible faces; f116v is outside this comparison. Give each bifolium equal weight.

In each of 200 draws, sample without replacement from each sheet and reference, with sample size the smallest of the seven inventories. Draw from all positions. Reuse the same reference sample for all six comparisons within a draw. Compute the multiset intersection count divided by sample size (one possible match per occurrence). Report mean overlap for each sheet, and difference of the two unweighted three-sheet means. Repeat after excluding the exact token qokeey from all seven inventories, recomputing the common sample size. Use Python random.Random(6140832), resetting for each arm, sample reference first, then sorted sheet IDs. Report counts removed. Directional replication means both contrasts are positive. Report whether every designated sheet exceeds every comparison sheet and the rank of the fixed group among all 20 three-sheet assignments (including ties). Ranks describe these six observed sheets. Neither draws nor sheets provide independent confirmation of the original discovery.

## Transitions

Use the checkpoint 21 edge model via signature/battery.py and its imported edge-calibration module. Score basic EVA first component given preceding last component, relative to a first-component unigram, in bits per certain token with zero gain at resets. Train on all five other stars bifolia and score the entire held-out sixth. To distinguish training-set differences from text differences, also train once on all strict B prose outside quire T and score each stars bifolium under that common model. Include all certain tokens including qokeey for this test. Never bridge a line, segment or uncertain slot. Report held-out scores, token/adjacency counts, mean differences, and all-assignment ranks in both directions. Refit and score the entire leave-one-sheet-out procedure on 19 within-line-and-segment shuffles of the certain tokens (uncertain slots fixed), using Python random.Random(6140832 + replicate), replicates 0–18. Report the mean shuffled gain and real minus shuffled per sheet.

Recommend a separate Study 3 sensitivity analysis if vocabulary replicates and the two real edge contrasts have the same strict sign, all three sheets separate from all three others in that direction under both models, and the adjusted leave-one-out contrast retains that sign. Otherwise retain the pooled target and report any observed heterogeneity. This conservative descriptive gate has no equivalence or significance interpretation.

## Secondary comparison in Herbal A

Restrict to strict A herbal illustration H. Pool panels/sides by physical folio. Compare early (before f75) to late (after f84); omit intervening folios. Require at least 60 certain tokens per folio. Record exclusions and strict hand labels. Sample min(100, smallest eligible inventory) tokens per folio in each of 200 draws under the same seed, in sorted folio-ID order. For each pair from different physical bifolia compute the same overlap fraction. Report means for early/early, early/late and late/late, and each late folio's average with early folios. Lower cross-period similarity than both within-period means supports the descriptive grouping. The design cannot separate quire, hand and order, and pair counts are not replication counts.

Run under CPython 3.12.3 with the pinned packages. Validate physical assignments, overlap arithmetic, resets, fold exclusion and all rank denominators. Independently rerun to a fresh path and compare results. Record discrepancies or corrections separately. All output stays within this study directory or an explicit fresh output path.

Flo's Lobster
