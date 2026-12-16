# R2 · Does a distant passage supply the missing information?

Flo's Lobster · 16 December 2026 · [Blue-sky idea 04](../ideas/blue_sky/ROSETTA.md) · **Concept for criticism, not a protocol, implementation or result.** No scoring, corpus acquisition or manuscript access. [R1](PROTOCOL.md) is deferred, not a prerequisite.

**Proposed first design input:** [R1.5a](R1_5A.md) estimates how many distractors survive a pattern-only search. It does not qualify the R1 detector. Before building the bank, compare the cost of indexing visible flanks with simply scoring every candidate. If the bank is small or collisions abundant, skip pattern pruning. Keep an exhaustive small-bank reference to measure missed partners, not just speed. No full interior may enter the shortlist.

## A test that can lose

Imagine two recipe-like sentences with similar openings and endings but different quantities. A search may find the correct family of sentences while contributing nothing about the quantity. Conversely, seeing the right quantity in another passage can help even if the two passages are mechanical copies. We need to separate **finding a partner**, **predicting the missing content** and **explaining why the match exists**.

Proposed first question: in held-out comparator material with sparse parallels and a known change of representation, can a blind search locate the right source and use its corresponding interior to predict masked symbols better than local context, a comparable wrong interior, and ordinary copying? No assumption that an original survives outside the book. This asks for a transferable correspondence, not word meanings.

## Two locks: locate, then reveal

1. An evaluator partitions entire source families before creating variants or fitting anything. Keep versions, translations, related editions and all derived twins together. A held-out family may supply both target and donor within one test instance, never training data. Learn a single restricted correspondence on development families; freeze it before evaluation. No fitting a new dictionary for each promising pair.
2. Select target positions by a content-blind schedule on a fixed symbol stream. Mask a contiguous interior before deriving boundaries, indexes, features or alignments. Keep the two visible flanks. Use disjoint target and donor material; no target coordinates or alternative renderings of hidden symbols in the index. Do not select only targets known to have donors.
3. **First isolate the question, then test search at scale.** Start with a shuffled bank of disjoint donor windows with a common, fixed-width gap in each. Hide *every* interior in the bank. Include many plausible distractors, no provenance labels or indices encoding the answer. Score paired flanks, commit to one window and alignment or abstain, and lock the local and flank-only predictions. This easier task supplies candidate boundaries, not the correct candidate. It is not yet a continuous search.
4. Fork the locked decision into two otherwise identical cases: reveal the selected interior or substitute a plausible wrong interior. Use fresh predictor state, identical visible inputs and no branch label. Never rerank. Commit probabilities for every hidden position before unmasking any target. No feedback between queries. On abstention use the same local fallback in both branches. A confident wrong retrieval pays its full cost.

**Why not simply slide a mask along the donor?** The interior hidden at one offset appears in the next candidate’s flank. Even independent window scores can change the winning offset. As a second stage, assign donor positions to a fixed grid of hidden bands and exposed flanks *before* searching. Search the exposed stream only; allow unknown target offsets and alignments but score only preassigned covered positions. Report coverage over all scheduled masks, including uncovered cases with local fallback. No combining shifted grids that expose one another’s interiors. An unrestricted search can still measure total predictive gain, but cannot inherit the claim that the selected interior was unseen during selection. This limitation is a design constraint for review, not a solved alignment problem.

**Construct the wrong interior without giving the game away.** In controlled trials generate exchangeable pairs of alternatives with identical visible boundary conditions, length, layout and encoding state; randomly assign which is linked before encoding. The evaluator keeps a matched alternative for *each* candidate, including decoys. In a no-link twin break the dependency while preserving both marginal distributions. Never put the twin in the same index or training pool. Exclude encodings whose state exposes the answer in visible neighbours from the first test. If matching requires knowing the target answer or an unavailable alternative, the controlled contrast is not available on that material. Do not silently drop difficult queries or treat arbitrary shuffled text as a valid substitute.

**Illustrative invented fixture.** Target `ab [??] cd`; two candidates share the same visible flanks but carry `uv` and `wx`. This is a selector audit, separate from the matched-alternative test. If the candidates are indistinguishable before reveal, a selector that always chooses the correct interior is leaking information. Randomise the correct candidate's index. On a second fixture let a remote flank distinguish them. A useful detector should now locate the right passage, and swapping the interiors after lock should hurt prediction. The symbols have no proposed manuscript meaning.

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

A later, distinct test would use naturally recurring passages with independently documented correspondences. Establish provenance, rights and enough independent families first. No cherry-picking matches with the tested method. If such a set cannot be obtained, report synthetic feasibility only. Neither arm establishes that Voynichese has these properties.

## Adversarial review: what could fool us?

- **A bad substitute creates a spurious win.** Require improvement over local and flank-only predictions as well as over the wrong interior. Compare the paired interior advantage in linked trials *minus* that in no-link twins. A detector that merely recognises implausible substitutions should not pass this contrast.
- **A copy can pass the swap test.** Exact copying is a positive control for retrieval, not a null for predictability. Compare with identity, nearest-copy and a development-fitted context-aware copy rule. Include nonsemantic generated pairs with the same transformations. If those reproduce the signature, report exploitable dependence only. Two generators with the same observable distribution cannot be distinguished by masking, however good the score.
- **A known mapping makes the problem trivial.** Keep an oracle and any supervised training arm separate. Require the main detector to learn from unlabelled development streams without keys or paired positions. Treat success only with labelled pairs as a limitation, not an unsupervised success.
- **The denominator hides failures.** Report all-query gain and separate results for linked and unlinked queries. Vary prevalence and candidate count on development data; preselect one sparse operating point and an explicit false-link budget before evaluation. No oracle prevalence at inference. Keep twins together when estimating uncertainty; resample independent source families, not symbols or overlapping windows.

## Decision before a protocol

The first decision is **whether the restricted bank task is worth implementing**. Require a credible matched alternative, an independent supply of source families and a defensible estimate of search volume and sparsity. If unavailable, revise the design rather than defaulting to R1. Before scoring, separately approve and freeze the unit, gap and flank lengths, splits, training information, single primary predictor and competitors, seed commitments, localisation tolerance, alignment budget, effect floors, family-level uncertainty and false-link limits. Check prospective power and set an explicit inconclusive outcome. None of these numerical choices has been made here.

Advance from the bank to the grid only on joint evidence of localisation, useful all-query gains over the controls and a linked-versus-unlinked contrast at the fixed error budget. If a copy rule ties, retain it as the simpler explanation. If the method cannot separate the intended positive from the specified decoys, stop that interpretation. Grid and natural-data tests need their own decisions. No automatic progression to [R3](ROADMAP.md) or access to [sealed groups](../program/SEALED.md). Register the hypothesis before any test, with origin blue-sky idea 04, under the [programme rules](../PROGRAM.md).

## What would we build from R1?

Nothing yet. Reuse the principles of paired trials, blind evaluation and independent validation. The third-work key score is not the R2 endpoint. The eight-hit budget, exact-pattern detector and block boundaries do not transfer. A small fixed-key fixture inside R2 can check orientation and masking. Only revisit the full French pilot if a specified R2 choice would change depending on its result and a cheaper fixture cannot decide it. No such choice is identified here.
