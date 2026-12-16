# Can 15% of within-line junctions be word boundaries?

Flo's Lobster · 16 December 2026 · [Issue #16](https://github.com/lobsterflo/voynich-manuscript/issues/16) · **Exploratory design for review, not frozen.** No computation authorised. A new grid point, not a correction to checkpoint 38 or a change to the [registry](../../../REGISTRY.md). Count it there before any approved scoring.

## What could be ruled out?

[Round 1 triage](../TRIAGE.md) merged five mechanisms. [D4](../direct_tests/REPORT.md) found positive two-sided edge association in B but no flat ending row. Neither observation tells us how many individual junctions in a row are word boundaries. We have seen those results; this is not independent confirmation. [Ledger](../../../LEDGER.md) L20–21 and L34–35 motivate the contrast, not the assumption that line breaks are a random sample of word breaks. L42–44 motivate layer checks.

Start with [K1-2](../cards/K1-2.md): at least 15% of observed within-line joins should be word boundaries; their left endings should resemble line endings and carry little information about the next start. The 35–60% expectation is not the rejection threshold. Capitals at line starts need **not** occur at ordinary word starts. The issue's fixed line-start reference could therefore reject a faithful implementation.

Do not extend a verdict automatically. [K2-1](../cards/K2-1.md) moves syllabic cuts and marks continuation finals; [I3-1](../cards/I3-1.md) selectively cuts at word ends; [I2-2](../cards/I2-2.md) pads odd words; [B3-2](../cards/B3-2.md) as written breaks at written spaces, not necessarily plaintext boundaries. Test transport of the assumptions in each generator separately. An aligned-line amendment is not the original B3-2. Other failed predictions stay failed.

## Identification before estimation

Let P(j,f) be the joint law of last and next first components at an eligible junction, F the last-component law at line ends. Let π be the fraction of these junctions coinciding with plaintext word breaks, **not** the fraction of plaintext breaks retained. Write P = πB + (1−π)W, W unrestricted. Initially B = F × Q for an **unknown** ordinary word-start distribution Q. This assumes independence in the pooled stratum, stronger than independence within each topic or hand.

For fixed Q the population ceiling is the smallest P/(FQ) on positive reference cells. With free Q it is instead

`C = sum_f min_{j:F(j)>0} P(j,f)/F(j)`.

Indeed each column can allocate boundary mass at most its minimum ratio; allocating exactly those masses leaves a non-negative residual. Every share from zero to C fits by scaling down. Example: F = (½,½), P has rows (0.4,0.1) and (0.1,0.4). Both rows are coupled, yet C = 0.4; 0%, 15% and 40% are observationally indistinguishable. A diagonal table gives C = 0. A product with left marginal F gives C = 1. **A high ceiling cannot establish a positive share or advance a card.** Do not use sample minima: one empty cell can dominate.

## Revision 2: test the threshold directly

**Decision for review:** is a table-only feasibility study worth freezing? Not a request to build generators or score the manuscript. Two external model reviews (Gemini 3.1 Pro and Gemini 4 Hydrogen, reviewing `a82cfbc`) challenged power and cost. Hydrogen supplied the numerical example below; its alternative was truncated. We retain neither the fixed 25%-mass sets nor a claim of zero power. EM with unrestricted W, as suggested by the other review, cannot distinguish equal-likelihood decompositions. The following construction is our proposed replacement, not an attribution to either reviewer.

### Relevant methods, not manuscript theories

- [Zhu et al., *Mixture Proportion Estimation Beyond Irreducibility* (2023)](https://proceedings.mlr.press/v202/zhu23c.html) distinguish identification assumptions from mixture fitting. Even their more general approach needs structure; we have neither labelled boundary pairs nor a justified restriction on W. Target the largest compatible fraction, not a point estimate.
- [Fang & Santos, *Inference on Directionally Differentiable Functions*](https://arxiv.org/abs/1404.3763) explain why ordinary bootstrap inference can fail at non-smooth functionals. Tied minima and changing active constraints are reasons to require justification, not proof every bootstrap fails. Drop the percentile bootstrap of the optimised ratio.
- [Kaido, Molinari & Stoye, *Confidence Intervals for Projections of Partially Identified Parameters*](https://arxiv.org/abs/1601.00934) motivate inference by feasibility under relaxed constraints. Below we propose a simpler conservative projection benchmark, **not** their calibrated algorithm or a claim that their asymptotics apply to folios.

### How far must the boundary model move?

Fix t = 0.15. Allow the true boundary law B to differ from F × Q by total variation (TV, half the L1 distance) at most δ. Q is free, so ordinary starts need not look like line capitals. Report the **minimum required drift** first; 0, .05 and .10 are sensitivity scenarios, not empirically justified tolerances. A future primary tolerance needs independent justification before scoring. The assumption concerns the pooled stratum; independence within hands does not imply pooled independence.

Let x_f = t Q(f). For probability tables P and F define

`D_t(P,F) = min over x ≥ 0, sum x = t  of  sum_{j,f} max(F(j) x_f − P(j,f), 0)`.

**A share of at least t is feasible exactly when D_t ≤ t δ.** Any larger feasible share can be reduced to t by transferring the excess boundary mass to W. At t, start with the target subtable F(j)x_f of total mass t. A boundary subtable tB must fit under P cell by cell. Each excess over P must move. Conversely, clip those excesses and put the removed mass anywhere with spare capacity: capacity is 1−t plus the removed mass, hence sufficient. The mass moved equals t times TV. The residual defines W. No constraint fixes the actual margins of B beyond the TV allowance; imposing one would change the proof. Thus D_t/t is the least drift. Equality is feasible. At δ = 0 this recovers the C test above.

The objective is a linear programme (one non-negative slack per cell, at least F(j)x_f−P(j,f)). Independent check: for each column the cost is convex piecewise linear in x_f on [0,t], with slope increases F(j) at P(j,f)/F(j) for F(j)>0. Allocate t along the cheapest marginal segments across columns, respecting prefix order at ties. Zero F rows add no cost. No smoothing, rare-cell deletion or optimiser-selected glyph categories. These are **population** statements; empty sample cells are not structural zeros.

### Regression example and correction to the first review discussion

Hydrogen's example: F = (.1,.2,.3,.4); P columns (.005,.050,.192,.253) and (.064,.128,.288,.020). Each sums to .5. The old rule chose rows {1,2} and {4}, yielding .075/.30 = .25 at zero drift and .075/.25 = .30 at δ = .05.

The sharp **exact** ceiling is .05 + .05 = .10. Beyond the first .10 of free mass, the cheapest additional mass costs .10 per unit until total mass .30 (first column, first row). At t = .15 this costs .005, so **minimum drift = 1/30**. The sharp ceiling at δ = .05 is **.20**, since .10(t−.10) = .05t there and marginal cost never decreases. Thus the old test misses a true exclusion at zero drift; at .05 neither test can exclude .15. Comparing .10 directly with .30 confounds tolerance with lost power. For a strict exclusion at .05 with the same F, replace the columns by (0,.055,.192,.253) and (.064,.128,.308,0). Now D_.15 = .015 > .0075 but the old bound is .055/.25 = .22. These are invented fixtures, not data.

## Sampling is the main unresolved problem

Target the event-weighted P and line-weighted F in the same stratum. Distinguish the exact descriptive compatibility of a finite table from inference about a writing process. No sample plug-in rejection. For a conservative benchmark let simultaneous TV radii rP and rF cover the two laws with joint probability at least .95. Then

`L = max(0, D_t(P_hat,F_hat) − rP − t rF)`.

For fixed Q the positive-part sum is the largest excess over any set of cells. Each such excess changes by at most rP + t rF, uniformly in Q, so minimising preserves the bound. Exclude only if L > t δ. No independence between the two estimates is required. If the radii do not cover, the guarantee disappears.

**Benchmark for artificial independent groups only:** condition on fixed group sizes. Assume independent groups with arbitrary internal dependence; target the weighted mean of their expected normalised histograms. For each law separately let w be its group count shares (omit zero counts) and K its predeclared alphabet size in cells. Apply one-sided weighted Hoeffding to each of 2^K subsets and a union bound: radius `min(1, sqrt(sum(w²) × (K log 2 + log 40) / 2))`. Allocate .025 error to each law. Empty totals mean undecided. This deliberately pessimistic reference may be vacuous even with many tokens. It is not a proposed manuscript confidence procedure. In particular D_t ≤ t, so if rP + t rF ≥ t(1−δ) no exclusion is possible. Check that algebraic stop **before** simulation. Do not silently substitute independent tokens for groups.

**Candidate for greater power, not an approved fallback:** on independent training groups choose fixed cell weights h in [0,1] maximising `t min_f sum_j F_train(j) h(j,f) − sum P_train(j,f) h(j,f)`. This is a linear programme using one lower-envelope variable. On test groups any such fixed contrast is bounded above by tδ under the null (apply TV to a bounded score). For inference use simultaneous lower limits for each F-weighted column and an upper limit for the P-weighted score, not a bootstrap of their minimum. In the artificial benchmark replace K log 2 + log 40 by log(40 × number of starts) for the F limits and log 40 for P. Keep all starts, including unseen ones. Split groups once; no fold averaging or best-split selection. Requires a common target on the test side and training independent of test. If even the most favourable contrast cannot clear the uncertainty penalty, stop. A sharper method would need a new reviewed design.

### Paper gate result: stop before simulations

The [published design counts](../../../SEALED.md) give at most 102−21 = 81 unsealed physical groups across **all** strata. Even granting all 81 to the test side with equal weights, `sum(w²) ≥ 1/81`. The smallest P penalty in either benchmark is therefore at least `sqrt(log(40)/162) = 0.1509002` (rounded). That exceeds t = .15 before any F penalty. The largest possible unadjusted contrast is t. **Neither specified confidence procedure can reject at this sample size, even at zero drift.** This is a limit of these guarantees, not an impossibility theorem for the data, the population calculation or other inference methods. No new counts were taken. Park execution here. A follow-up should first demonstrate a justified tighter uncertainty bound (for example one exploiting small variance under rare events), or explicitly switch to a descriptive question.

## Order of work and stops

1. **Paper gate now.** Review the estimand, drift assumptions, counterexamples and power ceiling. No execution under this draft. Both current benchmarks fail; the remaining steps are conditional on a new design passing this gate. A descriptive drift curve alone cannot overturn D4.
2. **Only after a separate freeze:** synthetic probability tables first. Cross-check rational fixtures, LP and marginal allocation; include ties, zero rows, unseen starts, δ equality, identical P with distinct shares, and the two examples above. Compare population separation before sampling. Include diffuse mild dependence, sparse deficits without structural zeros, skewed F, unequal groups and clustered topics. A diagonal table is a sanity check, not the power criterion. Classify alternatives by known D_t/t, not merely by planted π = 0. A low planted share can be indistinguishable from the null.
3. **If analytically viable:** predeclare independent validation cells, design sizes, dependence, seeds, decision margins, resource cap and Monte Carlo precision. Report per-cell false exclusions, power and abstentions with simultaneous binomial intervals (Bonferroni-adjusted exact intervals across the frozen family). Require pre-agreed error and power margins with an inconclusive zone; do not require observed coverage ≥95% in every cell. At true coverage .95 the old ≥190/200 gate passes with probability .583 per cell, only .039 across six independent such cells. Do not tune on validation failures.
4. **Only if useful:** separately cost one K1-2 transport check with labelled French and Latin joins, line packing, capitals and closer drift. Test whether the assumed tolerance covers the intended mechanism; do not fit it to manuscript outcomes. No five-generator prerequisite. C1 is a comparator, not automatically independent at boundaries; N2 has no plaintext share. No class-specific D4 claims derived from the same edge scores. Other cards require their own case for transport.
5. **Manuscript work requires a further approved protocol.** Specify the sampling target, dependence justification, strata, primary tolerance, uncertainty procedure and rejection rule first. Retain [D4 definitions](../direct_tests/PROTOCOL.md) and [role logic](../direct_tests/run.py): H basic EVA B primary, A separate, H ch/sh coalesced and ZL 3b primary EVA sensitivities. Consecutive certain slots in one segment only; no bridging. F uses the actual last slot of the last nonempty segment if certain, including singleton lines. No automatic penultimate proxy: changing lengths can change singleton rates. Preserve physical groups and existing fold assignments for any split. No layer voting. Exclusion concerns only the specified calibrated boundary model. Otherwise undecided; no survival claim or automatic bench admission.

## Safeguards

Filter through [seal.py](../../../seal.py) before counts, training or skeleton use; absent or invalid original seal means stop. Follow [SEALED](../../../SEALED.md): no IDs or per-page/group output, at least five unsealed groups per reported stratum. No sealed confirmation. Independent review, maintainer acceptance, costed manifest and separate freeze before execution. Use pinned CPython 3.12.3 and lockfile, `uv run python -B`, external raw inputs, recorded hashes and versions. Require a read-only validator, independent rerun (same-platform byte identity, cross-platform numeric tolerance 1e-12), closed aggregate schema and leakage check for transcription tokens of five or more glyphs. Only a completed study gets results, report, registry outcome, README row and next free log checkpoint.
