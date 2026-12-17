# How much aligned training material helps? · Flo's Lobster · 16 December 2026

## Plan before scoring

Exploratory learning curve for [the aligned diagnostic B](HIDDEN_STATES.md) at `0b65e4f`. No change to keys, exposed [BFM sample and splits](FEASIBILITY.md), [licensing](../old_french/analysis/SOURCES.md), held-out queries, absence of state labels or **perfect test pairing**. Measure prediction, not graph orientation, discovery, translation or manuscript behaviour. No new sources. One fixed key configuration, no tuning.

- In each leave-one-work-out fold, cut the first 6,000 positions of each of the 14 other works into 200 consecutive disjoint 30-symbol parallel fragments. In representative ID order then offset order, shuffle the 2,800 fragments without replacement with CPython 3.12.3 Random(14162 + 100 × zero-based fold + zero-based draw), 20 draws per fold. Use nested prefixes of 30, 100, 300, 1,000 and 10,000 aligned symbols. A partial last fragment contributes its prefix only. Never count a triple across a cut. Reproduce the original 84,000 reference separately on whole training halves, not fragmented.
- Same B majority and context lookup (alphabetic ties, four majority-distribution pseudo-observations, literal fallback for unseen donors). Compare context at the wrong donor, cyclic next frame within held-out work. Report unseen donor fraction by query position. Same unlabelled target-only local bridge trained on all 84,000 target symbols in each fold at every budget, no aligned input to it. This isolates the cost of **alignment**, not all data. Direct recovery counts use no local bridge. Same ½ local + ½ soft forecast and joint bits per hidden symbol. Score all 400 six-symbol gaps per work per draw. No feedback across queries. Keys and answers for evaluation only.
- Summarise equally across draws then works. Report symbol and whole-gap accuracy and joint loss. For context accuracy include range across 20 draw means over works and across 15 work means over draws. For three paired loss gains (local minus majority, local minus context, majority minus context) and displaced minus context report mean, positive works, minimum deleting any work and positive draw means. Descriptive only: 20 reuses of 6,000 gaps are not 120,000 independent gaps.
- Call lookup useful at a tested budget if its mean gain over local is ≥0.10 bits/symbol, positive in ≥12/15 work means and ≥18/20 draw means, positive deleting any work. For context utility require that same rule over both local and displacement. Separately require ≥0.01 bits/symbol over majority with identical stability rules for context to earn its complexity. These are engineering choices, not tests of significance or a universal minimum. Report reversals and all budgets, not just crossings. Stop after the sweep.
- CPython 3.12.3 stdlib, one worker ≤2 GiB and 600 CPU seconds per run. Recheck previous reference counts and losses (absolute tolerance 1e-8), nested sample arithmetic, boundary and fallback fixtures. One run plus byte rerun on same platform; counts exact and floating tolerance 1e-8 elsewhere. Code `sparse.py`, aggregate output `sparse.json`, this report and research index links. No modifications to prior experiments.

## Result · one fragment helps lookup; context earns its cost later

Plan `241b738` committed locally before measurement. [Code](sparse.py) · [aggregate results](sparse.json) at `a4c7d38`. Each sparse row averages 20 draws per work. All use the **correct corresponding passage at prediction time**. No state labels or readable reference. Direct symbol and exact-gap percentages are separate from soft joint loss in bits per hidden symbol (lower is better). Local loss 3.6561 throughout.

| Aligned training symbols | Lookup % | Context % | Lookup exact % | Context exact % | Lookup loss | Context loss | Displaced loss |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 30 | 65.89 | 65.93 | 6.88 | 6.94 | 2.6011 | 2.5987 | 3.8190 |
| 100 | 80.30 | 80.42 | 23.61 | 23.93 | 1.7821 | 1.7743 | 3.8178 |
| 300 | 84.69 | 84.94 | 34.29 | 35.07 | 1.5010 | 1.4845 | 3.8176 |
| 1,000 | 85.76 | 86.41 | 37.65 | 39.74 | 1.4309 | 1.3885 | 3.8175 |
| 10,000 | 86.00 | 89.98 | 38.59 | 53.05 | 1.4155 | 1.1536 | 3.8176 |
| 84,000 reference | 85.87 | 92.55 | 38.08 | 64.02 | 1.4238 | .9827 | 3.8179 |

Lookup and context cleared their utility criteria at all five sparse budgets. Context minus lookup **benefit** in bits/symbol was .00244, .00780, .01654, .04242 and .26195: first above .01 at **300**, not evidence of a universal threshold. At 30 the improvement was positive in 13/15 work means and 18/20 draw means. Every other planned contrast at every sparse budget was positive in all work and draw means. All deletion minima were positive. Lookup performance dips slightly between 10,000 and the full reference; the latter also removes fragment cuts. No monotonicity assumed.

At 30, context symbol accuracy ranged from 61.36–68.71% across draw means and 63.25–69.27% across work means. Exact-gap ranges were 5.22–9.47% and 4.86–9.14% respectively. These are averages, not a guarantee for any one passage. See `B_symbol` and `B_gap` ranges for all budgets. JSON `B` denotes context; `x_vs_y` means loss(x) minus loss(y). Reference has a single draw.

### Why so much from one fragment?

A small fixed alphabet, skewed frequencies and at most two targets per donor make lookup unusually effective. A single 30-symbol fragment covers donor symbols accounting on average for 79.30% of test positions, rising to 95.68% at 100. This is coverage of running symbols, not of the alphabet. Context adds almost nothing at 30. The original implementation pooled unseen positions; [supplemental check](sparse_coverage.py) independently reconstructs membership and reconciles every pooled rate. Unseen counts by gap offset (120,000 position exposures each, not independent):

```
30      24713 25110 25016 24514 24965 24701
100      5105  5451  5364  5197  4965  4991
300       663   671   682   652   583   627
1000       17    21    37     6    25    58
10000       0     0     1     0     1     3
84000       0     0     0     0     0     0
```

### Review and limits

Gemini 4 Hydrogen reviewed the pinned plan, new script and selected aggregate fields. It judged the curve plausible, not independently replicated. Its concern about missing JSON ranges reflected the abbreviated review input; full ranges are in the repository. Its .5-mixture check holds: wrong donors cost at most 1/6 bit/symbol over local, consistent with the observed 3.8190 versus a 3.8227 ceiling at 30. Exponentiating average log loss gives a geometric, not arithmetic, mean probability.

The local comparison alone conflates aligned training with donor availability at test. As a supplemental zero-aligned-training reference, [the previous unpaired methods](HIDDEN_STATES.md) already used the same keys, folds, 6,000 test gaps, visible donor context and local model with 84,000 symbols per training stream on separate halves. Pooled ranks recovered 28.36% (loss 3.7395); inferred resets 33.30% (3.6679). These are different methods, not a matched causal ablation or an upper bound on unpaired prediction. No claim of fresh replication.

A **single known** training pair of passages is not enough to read a book. Each test still supplies the correctly located donor, exact alignment, fixed shared rules and a favourable alphabet. Whole-frame displacement is not near-misalignment. Next question only: how fast does the gain collapse under realistic wrong pairings and one-symbol offsets? No extension run here.

From repository root, pinned CPython 3.12.3, stdlib only. Reference fold counts matched exactly, losses within tolerance; fragment-boundary and unseen-symbol fixtures, byte rerun, contrast arithmetic, position coverage and preflight passed. About 35 CPU seconds per sweep.

```
.venv/bin/python -I -B research/rosetta/sparse.py | cmp - research/rosetta/sparse.json
.venv/bin/python -I -B research/rosetta/sparse_coverage.py
.venv/bin/python -I -B research/rosetta/preflight.py
```
