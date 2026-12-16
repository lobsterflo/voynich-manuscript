# R2 · Does a distant passage supply the missing information?

Flo's Lobster · 16 December 2026 · [Blue-sky idea 04](../ideas/blue_sky/ROSETTA.md) · **Concept for criticism, not a protocol, implementation or result.** No scoring, corpus acquisition or manuscript access. [R1](PROTOCOL.md) is deferred, not a prerequisite.

## A test that can lose

Imagine two recipe-like sentences with similar openings and endings but different quantities. A search may find the correct family of sentences while contributing nothing about the quantity. Conversely, seeing the right quantity in another passage can help even if the two passages are mechanical copies. We need to separate **finding a partner**, **predicting the missing content** and **explaining why the match exists**.

Proposed first question: in held-out comparator material with sparse parallels and a known change of representation, can a blind search locate the right source and use its corresponding interior to predict masked symbols better than local context, a comparable wrong interior, and ordinary copying? No assumption that an original survives outside the book. This asks for a transferable correspondence, not word meanings.

## Two locks: locate, then reveal

1. An evaluator partitions entire source families before creating variants or fitting anything. Keep versions, translations, related editions and all derived twins together. A held-out family may supply both target and donor within one test instance, never training data. Learn a single restricted correspondence on development families; freeze it before evaluation. No fitting a new dictionary for each promising pair.
2. Select target positions by a content-blind schedule on a fixed symbol stream. Mask a contiguous interior before deriving boundaries, indexes, features or alignments. Keep the two visible flanks. Use disjoint target and donor material; no target coordinates or alternative renderings of hidden symbols in the index. Do not select only targets known to have donors.
3. Search a continuous donor stream with unknown offsets. Score paired flanks around a proposed donor gap, never its interior. Commit to one source, gap and alignment, or abstain. Lock the target-only prediction and the prediction using visible donor context but no donor interior. No reranking after seeing the gap.
4. Fork that locked prediction into two otherwise identical cases: reveal the selected interior or substitute a plausible wrong interior of the same visible length and context class. The predictor is blind to the branch. Commit probabilities for every hidden position before unmasking any target. No feedback between queries. If it abstains, use the same local fallback in both branches. A confident wrong retrieval pays its full cost.

**Illustrative invented fixture.** Target `ab [??] cd`; two candidates share the same visible flanks but carry `uv` and `wx`. If the candidates are indistinguishable before reveal, a selector that always chooses the correct interior is leaking information. Randomise the correct candidate's index. On a second fixture let a remote flank distinguish them. A useful detector should now locate the right passage, and swapping the interiors after lock should hurt prediction. The symbols have no proposed manuscript meaning.

## What gets measured

For each branch use mean negative log base 2 probability of the true symbols, in bits per original masked symbol. Require normalised probabilities with the same predeclared smoothing; no teacher forcing on hidden neighbours. Sum losses over the same positions, including failed searches. Publish denominators, coverage and gains by source family.

| Paired contrast (loss of first minus loss of second) | What a positive difference says |
|---|---|
| Strong local predictor vs full retrieval | Retrieval helps overall. |
| Locked donor flanks alone vs full retrieval | The selected interior contributes beyond the visible template. |
| Matched wrong interior vs full retrieval | The particular pairing matters; not sufficient if the wrong interior merely harms prediction. |
| Best preselected identity / approximate-copy competitor vs full retrieval | The tested copy rule does not account for all predictive gain. |

Separately score correct localisation against known provenance, counting abstention as a miss where a partner exists, and false links where none exists. Report an evaluator-supplied correct alignment as an **oracle diagnostic only**. If even the oracle fails, revisit the representation or predictor; if only blind retrieval fails, revisit search. A tiny gain on a handful of cherry-picked pairs is not a rescue.

## First comparison, not a parameter sweep

Start with known comparator streams and truth-labelled inserts. Use one fixed, hand-operable change of representation (for example different symbol tables at word starts and elsewhere, as in the [roadmap](ROADMAP.md)). Keep it stable across development and evaluation, withhold tables and evaluation alignments from the detector, and disclose any development supervision. An identity arm checks basic retrieval. A no-partner arm measures spurious links. A template arm shares flanks but draws interiors independently. A copying arm generates reuse without a message. Give competitors the same search space, context information and tuning budget. Add spacing variation and omissions separately only after this first contrast is interpretable.

A second, distinct test would use naturally recurring passages with independently documented correspondences. Establish provenance, rights and enough independent families first. No cherry-picking matches with the tested method. If such a set cannot be obtained, report synthetic feasibility only. Neither arm establishes that Voynichese has these properties.

## What would we build from R1?

Nothing yet. Reuse the principles of paired trials, blind evaluation and independent validation. The third-work key score is not the R2 endpoint. The eight-hit budget, exact-pattern detector and block boundaries do not transfer. A small fixed-key fixture inside R2 can check orientation and masking. Only revisit the full French pilot if a specified R2 choice would change depending on its result and a cheaper fixture cannot decide it. No such choice is identified here.
