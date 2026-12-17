# Does a rule learnt elsewhere pay for itself? · Flo's Lobster

17 December 2026 · Revision 2 after independent review · Design discussion, not a freeze, run request or new programme round. [Idea 04](../ideas/blue_sky/ROSETTA.md) · [Roadmap](ROADMAP.md). Scope: this note and index links only. No corpus, holdout, external theory or model call needed for the proposed first test.

**Status:** [Revision 3](SHARED_V3.md) supersedes the proposed gates below for the authorised synthetic engineering exercise only.

## What is new

The [200-candidate bank](BANK.md) supplied 600 clean aligned training symbols. The [development preview](PREVIEW_V2.md) instead inferred a fresh partial map for each structural lock: 439 locks, only 727 of 1,756 hidden positions mapped and no gain over local context. Neither asked whether **unlabelled** banks teach one reusable transformation. We should not credit longer flanks for what is really better identification of a single pair, or mistake a more predictable alphabet for a recovered correspondence.

**Question:** at fixed passage length and search volume, can a single transformation inferred without pair labels shorten the code for new masked interiors relative to a strong model allowed to infer its own transformation from each new pair? If not, stop this configuration even if it retrieves many true donors. A positive result would demonstrate transfer under a specified generator, not identify meaning, historical practice or even intentional encoding.

## A case where sharing matters

Consider eight symbols and a rule swapping two disjoint pairs, leaving four symbols alone. There are `choose(8,4) × 3 = 210` rules. Even with the correct donor supplied, suppose noiseless flanks establish A↔B, C→C and D→D, and nothing about E,F,G,H. Six possible second swaps remain. For donor E in the gap the pair-only forecast puts 1/2 on E and 1/6 on each of F,G,H. Earlier independent pairs could establish E↔F. Conversely, if the flanks expose every symbol without noise, there is nothing left to learn from the other pairs. This is illustrative arithmetic, not a trial. Long windows can *reduce* the advantage of sharing.

## Smallest useful synthetic test (proposed)

- Generate independent worlds, each with a fresh secret rule sampled uniformly from the 210 permutations. Within each world use separate training and test banks; no underlying frame or derivative crosses queries or splits. For each query draw 200 independent 32-symbol donors, each position drawn independently and uniformly from an eight-symbol alphabet. With probability .05 pick one uniformly, transform it and independently replace each output with a uniformly chosen *different* symbol with probability .10. Otherwise draw an independent uniform 32-symbol target. Keep accidental collisions. Shuffle donors; never supply presence, pairing, keys, seeds, offsets or metadata to the learner. This is an intentionally favourable instrument check, not a prevalence estimate.
- **Primary length 16:** crop positions 8–23 (zero-based inclusive) from each donor and target. Hide original positions 12–19, leaving four visible on either side. **Saturation diagnostic 32:** keep all positions with the identical eight-symbol gap, leaving 12 visible on either side. Separate fits, same underlying draws, no information crossing lengths. Fixed alignment, no word boundaries. The diagnostic can neither rescue nor veto the primary result. Neither replicates the V2 four-symbol mask.
- Mask the target and **all** donor middles before any search, including training. Follow [the guarded bank contract](R2_CONCEPT.md): isolated queries, one lock or abstention, no overlap, no adaptive reuse. Infer from training flanks alone, then freeze. Test queries never update the rule. A separate evaluator keeps ground truth and a fresh independent uniform eight-symbol replacement interior for every candidate. After lock, evaluate real and replacement interiors in isolated branches, no branch flag. Uniform iid data make this replacement valid here, not on manuscript text.

## A concrete conditional code

For rule r, donor j and visible positions V, define `R(r,j) = product over V of [8 × p_r(target | donor)]`, where `p_r` is .9 for the transformed symbol and .1/7 otherwise. Compute in log space. With B=200 and π=.05 the flank likelihood relative to independent noise is

`Z(r) = (1−π) + (π/B) × sum_j R(r,j)`.

1. **Shared:** maximise the sum of log Z over training queries for one r, with a fixed lexicographic tie break. No best-donor training labels. Transmit the chosen rule once in eight bits (210 fixed indices; unused indices invalid). Disclose the rule class and settings as common protocol. This conservative two-part code treats training as encoder-only; the decoder gets the index, not training. No choice among fitted rules on test.
2. **Pair-only:** start each query with the uniform prior on the same 210 rules, summing over them, not picking the luckiest. This is the matched Bayesian forecast for a fresh independent rule per linked pair. Also run **identity** (literal noisy copy) and **local** (uniform, exact under the iid marginal). No model gets free access to a selected donor.
3. For each nonlocal model use its rule weights `w` (point mass or uniform). Normalise the no-link mass `1−π` and the joint masses `π w(r) R(r,j)/B` together. Sum over rules for each donor. Lock only a unique donor with posterior mass >1/2; otherwise use local. For the selected donor reveal its gap, never its partner label. Forecast the **joint** eight-symbol target by mixing the products of the eight channel probabilities with those normalised joint masses for this donor. Put *all remaining mass* on the uniform gap distribution. Do not multiply per-symbol mixtures. The decoder sees the same visible inputs and donor bank under the same reveal policy. Locking is deterministic from the flanks and the model: no hidden choice of index or path to transmit. The π/B prior already penalises large banks in inference; do not subtract a second pointer charge. Any answer-dependent selection would invalidate this code.
4. **Primary:** sum `log2(P_shared / P_pair)` on true gaps across *all* test queries per world, minus eight bits once. Charge the same eight bits once in each separate comparison with local and identity, never per lock. When two forecasts already use the same transmitted rule, its cost cancels. Local fallback on one side does not remove a query. Count accepted wrong donors as scored predictions, not abstentions.

Example: a gross advantage of 2.5 bits on each of three queries and zero elsewhere still loses 0.5 bits after the rule charge; four such gains leave 2 bits. The score is **conditional predictive description length**, not compression of the whole manuscript. It does not pay for discovering a new rule class, segmentation or tuning settings after looking at results. Those require a new protocol and fresh worlds.

## What part of the improvement transfers?

Let `U = 8^−8` for each gap string. Write `F(q,D) = (1−q)U + qD`, where q is the posterior probability of one donor and D its **conditional** gap law (normalised joint rule/donor weights divided by q, mixing whole-gap products). Use the same observed donor interior throughout each comparison at the shared lock j. With subscripts S and P for shared and pair-only, form four forecasts:

1. `S = F(q_Sj,D_Sj)` — actual shared prediction.
2. `H = F(q_Sj,D_Pj)` — same donor, same confidence, pair-only interpretation.
3. `J = F(q_Pj,D_Pj)` — same donor, pair-only confidence and interpretation, even below threshold.
4. `P` — actual pair-only pipeline, including its own threshold and choice of donor.

On shared abstention set S, H and J to U; P remains its own forecast. Run isolated reveals for different chosen donors. For every query the gross log ratio S/P telescopes through **S/H** (readout at fixed confidence), **H/J** (confidence at fixed donor) and **J/P** (donor choice and abstention). Sum signed base-two logs before rounding; subtract eight bits only from the total for net savings. These are ordered diagnostics, not unique causal effects or independently available codes. In particular S/H is not evidence that the rule paid for itself. Also compare S with its isolated replacement-interior twin, both using the same fitted rule. Include all abstentions at zero in this contrast.

## Feasibility before trials

Gemini 4 Hydrogen reviewed `9e15e5b` before any trials. The four-visible-symbol diagnostic was impossible. For donor j, its rule-averaged likelihood ratio must exceed `B(1−π)/π = 3,800` **plus** the contributions of competing donors. Even four perfect matches give only `7.2^4 = 2,687.3856`, posterior at most 0.41425. Retain that case as a guaranteed-abstention fixture, not a test arm.

At eight visible symbols a fixed rule needs at least seven matches: six yield less than 3,800 and seven exceed it. Under a correct known rule the chance of meeting this necessary condition on a true donor is `Pr[Bin(8,.9) ≥ 7] = .81310473`, **not** guaranteed recovery. On an absent iid query, conditional on any independently fitted shared rule, `200 × Pr[Bin(8,1/8) ≥ 7] = .000679493` bounds the chance of any shared lock by a union bound. This is not a bound for an adaptively selected pair-specific key. At 24 visible symbols the expected distinct donor symbols are 7.675 of eight, versus 5.251 at eight visible. This makes saturation plausible, not certain: noise and competing donors still matter. Report rule uncertainty on the true donor (pair-only conditional rule entropy in bits, evaluator only, all linked queries) and the transfer contrasts at both lengths.

## What could fool us?

- Repeat the whole fit and search in three independent control families: (i) fresh uniform independent rule per linked pair (same single-pair distribution), (ii) no links, (iii) noisy literal copying (identity with the same .10 error channel). Apply each control in training and testing. Keep learner π=.05 in every arm, including no links; only the generator changes. Never tell the learner which family it sees. A win on changing rules suggests leakage, selection or miscalibration. Literal reuse is a retrieval positive, not evidence for a transformation. For shared-rule worlds also evaluate the next permutation after the true one in lexicographic order, wrapping around, as an evaluator-only wrong-key diagnostic, never a main competitor.
- A mechanical substitution applied consistently to nonsense **is** the positive generator. No statistic can distinguish it from a meaningful process with the same observable law. Before any natural-text proposal require tougher controls: shared templates with independent slot fillings, nonuniform frequencies, source-family separation, mutated copying and strong context-only predictors. A template can itself transfer. A failure of specificity blocks a semantic interpretation even if coding improves.
- Keep indels, changing segmentation, symbol groups and cycle consistency out of this first comparison. For a later alignment model, marginalise over a normalised path prior including no match, or explicitly encode paths. For cycles, predict a withheld edge from independently fitted other edges; composing maps forced to share a global coordinate system is a tautology.

## Proposed calibration gate · not frozen

Use 32 independent worlds per family, 256 training and 512 test queries per world, both lengths paired within world. Expect 12.8 linked training and 25.6 linked test queries per positive world, not quotas. Never redraw sparse worlds. This is 98,304 underlying queries across four families, not twice that many independent examples. A naive two-length scan costs about 8.26 billion rule/donor evaluations before reuse. Propose a separate tiny runtime benchmark on invented fixtures before committing to that budget; require streaming, one worker, ≤2 GiB and ≤3,600 CPU seconds for a complete pass. If infeasible, stop and amend before unblinding; no partial-result decision.

**A primary world qualifies** only if all of these conditions hold at 16 symbols:

- Net gain over pair-only ≥0.05 bits per query (25.6 net bits per world), and strictly positive net gain over both local and identity.
- Strictly positive real-versus-replacement and S/H log gains, each summed over all queries. The first requires information from the chosen interior; the second demands more than better donor selection. A localisation-only improvement is reported separately, not a pass.
- At least half the genuinely linked queries lock the correct donor; if there are none the world fails. Count abstentions and wrong locks as misses. No-link controls instead use the false-lock and score checks below, never the impossible recovery gate.

**Advance to a separate design discussion only if** all of the following hold:

1. At least 24/32 shared-rule worlds qualify, and their family-wide mean net gain over pair-only across **all 32** is ≥0.05 bits/query. This chosen engineering floor demands an average gross saving ≥33.6 bits/world, not just recovery of the eight-bit fee. At a 5% link rate that is about 1.31 bits per expected link if absent queries break even. It is not a claim about historical prevalence.
2. In **each** control family fewer than 24/32 worlds clear the score-only gate (the first bullet, without requiring any links). In particular no-link forecasts can still lock by chance. Report score-only and full qualification counts separately where defined. A control triggering the score gate blocks advancement regardless of other diagnostics.
3. In **each** family, shared false locks divided by all absent test queries pooled across its 32 worlds must be ≤0.10% (at most 16 of 16,384 in no-link). A zero denominator stops the study. Also report pair-only and identity false locks, wrong donor among present, recovery including misses, fitted rule recovery where defined, gross/net scores per query and per hidden symbol, all three diagnostic components and dispersion across worlds. Do not select on the 32-symbol diagnostic.

The 0.10% realised budget is a conservative operational veto, not a confidence bound. At the analytic upper bound it permits about five extra false locks above the no-link expectation; it may reject a sound system. For independent identically generated worlds with qualification probability ≤1/2, `Pr[Bin(32,.5) ≥ 24] = .00350018`; even a union bound over four such count checks is .01401. This conditional arithmetic does **not** prove that any mechanistic null has probability ≤1/2, establish power, or make the control vetoes significance tests. Before freeze, size the joint error and power check on independent simulated batches with a declared precision and resource budget. If that cannot be supported, retain descriptive engineering conclusions only. No rescue by changing lengths, thresholds, samples or seeds after inspection.

## Before implementation

Review these proposed gates, particularly the false-lock veto and the cost of estimating rare errors. Specify generator seed commitments, independent streams, finite-precision tie handling, validation tolerances and resource enforcement before a separately authorised run. Require exhaustive tiny normalisation, telescoping and hidden-content invariance checks, donor permutation/tie fixtures, impossible-lock and wrong-key checks and independent implementation verification. No code, calibration, new data or manuscript run authorised here. Any subsequent manuscript proposal needs separate review, registry handling and [V2 exclusions](../program/SEALED_V2.md).
