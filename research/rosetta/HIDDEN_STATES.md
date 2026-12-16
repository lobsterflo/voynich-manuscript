# Can the decoder infer when the table changes? · Flo's Lobster · 16 December 2026

## Exploratory plan before scoring

Same [exposed short BFM sample](FEASIBILITY.md), [provenance](../old_french/analysis/SOURCES.md), folds, keys, masks and 15 × 400 aligned queries as [two streams](TWO_STREAMS.md) at `661a7ab`. Withhold every start bit, space, key, work ID and readable letter from the learners. Give only encoded symbols. Each query supplies donor positions 12–19 (one neighbour on each side of six), visible target endpoints 12 and 19. No other test adaptation. A little more donor context than before, not a pure performance delta. Evaluator separately constructs data and scores hidden truth; logical isolation only. No manuscript or new data. Two states assumed, not discovered from scratch.

**Review before test.** Gemini 4 Hydrogen reviewed the design sketch, not implementation or results. Accept its warnings: a fitted split can reflect ordinary spelling rather than boundaries; symbol identity alone can be predictive; paired observations can teach a lookup without a shared switch. Do not treat its illustrative likelihood claim as proven (repeated VCV is not period two), assume a 4,500 trigram bound (26³ possible), or equate windowed fits with a whole sequence. Use exact scaled two-state recursion with a reset prior instead. No assertion this prior identifies word starts.

### A · unpaired, primary

Other 14 works: target first 6,000 vs donor second 6,000 each. Fit streams independently. Hidden reset model: state 1 emits from a common unigram; state 0 from a row indexed by previous observed symbol. Fixed switch probabilities P(1|0)=.30 and P(1|1)=.08, giving rare, self-avoiding resets. These are imposed assumptions, not estimated word lengths. At each new sequence condition on first symbol, start second at stationary .30/1.22. Initialise emissions by observed unigram and bigram counts from position 2 on, add ½ per cell. Do 16 full posterior-weighted count updates with same smoothing, no restarts. Then rank symbols by final posterior mass per state (alphabetical ties); match donor ranks to target ranks. Test posterior uses only the eight donor symbols, score positions 2–7, classify at ≥.5. Route via inferred state. Compare pooled unweighted ranks over training positions 2 onward, displaced (next frame cyclically within work, whole donor context, no bits), and local only. Earlier supplied-state direct recovery is context, not a formal upper bound.

### B · aligned training diagnostic only

Give the second method exact aligned training positions on both first halves (84,000 pairs). This is **extra supervision**. Predict the commonest target for each donor; compare direct context lookup from (previous, current, next) donor triple counts, backed off with four pseudo-observations distributed according to that donor's empirical target frequencies. Alphabetical ties. Unseen donor falls back to literal. Report minority performance on positions where majority is wrong. No labels or graph orientation used to predict symbols.

Separately ask whether the predicted pairs recover a common partition. The observed bipartite graph has degree ≤2 on each side; alternate edge colours on paths/cycles. Label the less frequent colour 1 within each component; abstain for tied totals, components with fewer than 100 observations, single edges or unobserved predictions. This assumes the same orientation convention across components, not guaranteed true. Report coverage and state results using only predicted edges on held-out data, never the true test pair. No credit to A from B. Pair-only lookup is not discovery of switching.

### Scores and decisions

- Primary state test: for each fold and donor symbol whose evaluator-only donor training start share lies in [0.2,0.8] and with both true states among scored cases, compute balanced accuracy (mean recall across states). Average equally across such symbols then works. A fixed guess per symbol scores .5. Count missing strata, evaluated positions and abstentions. Report ordinary balanced accuracy, MCC (zero on constant predictions), and evaluator-only labelled training majority per donor symbol on the same positions (ties 0). Also within each six-letter gap compare balanced accuracy of adjacent state-change flags versus this majority rule; B requires both endpoints covered. Undefined fold metrics preclude passing. Call A contextual recovery only if within-symbol mean exceeds .5 and change-flag gain is positive, both after any one fold deletion. Report B descriptively only; selective coverage precludes comparison as equals.
- Score all symbol predictions regardless of state gate. Same soft mixture and six-symbol log loss as [previous decoding](DECODING.md), but L uses target first halves, add-half bigrams without bits, normalised between known endpoints. Require A to beat local, displaced and pooled on mean loss including every single-work deletion **and** pass both state gates before retaining. B compared to majority and local separately. Direct symbol and complete-gap counts. Verify true composed key, transition and posterior arithmetic on a tiny enumerated fixture, bridge by two directions and one-bit downside. All positive/negative results reported, no retuning or escalation. No independent significance claim.
- One run plus verification, stdlib CPython 3.12.3, one worker, 2 GiB and 600 CPU seconds per run. Files here: plan/report, `hidden.py`, `hidden.json`, index links. Same-platform bytes, otherwise counts exact and floating tolerance 1e-8. Stop here.

## Result · stop A; B is a supervised diagnostic

Plan `717a831` committed locally before scoring. [Code](hidden.py) · [aggregate results for every fold](hidden.json). The unpaired method **failed**. Some state information was present within symbols, but it did not beat a labelled symbol-only control on switch detection, and the corresponding donor did not improve mean log loss over local context. No tuning or replacement run.

| Forecast | Correct symbols / 36,000 | Exact gaps / 6,000 | Joint loss per symbol |
|---|---:|---:|---:|
| Local only | — | — | 3.6561 |
| A inferred resets | 11,988 | 0 | 3.6679 |
| A pooled | 10,208 | 2 | 3.7395 |
| A displaced | 2,542 | 0 | 3.8200 |
| B aligned, majority | 30,914 | 2,285 | 1.4238 |
| B aligned, context | 33,318 | 3,841 | 0.9827 |

Counts score direct predictions; losses score the mixture. A versus local, pooled and displaced respectively: gains −0.0118, +0.0717 and +0.1522 bits per symbol; wins 7, 12 and 15 of 15; minimum deletion means −0.0205, +0.0612 and +0.1433. B context versus local and majority: +2.6734 and +0.4411, both positive in all works (minimum deletion means 2.6671 and 0.4347). Context corrected 3,189 of the 5,086 majority errors but introduced 785 errors elsewhere. Even the simple aligned lookup recovered 85.87%: quoting 92.55% without it would obscure most of the explanation.

### Did the methods track the hidden switch?

| Equal-work metric | A | A labelled symbol control | B | B labelled symbol control |
|---|---:|---:|---:|---:|
| Within ambiguous symbols, balanced accuracy | .5443 | .5000 | .7891 | .5000 |
| Overall balanced accuracy | .5790 | .7890 | .8930 | .7936 |
| MCC | .2121 | .6100 | .7975 | .6101 |
| Switch balanced accuracy | .5425 | .7325 | .8595 | .7290 |

Control uses training truth **only for evaluation**, not as a feature or a deployable method. A and B have different training halves. JSON state metric pairs list method then control. Both covered all 36,000 positions and 30,000 adjacent decisions, with no B abstentions. Within-symbol scores use 11,413 positions in 161 eligible fold-symbol strata per arm; 19 and 18 further ambiguous strata respectively lacked both classes. A beat .5 in 14 works (minimum deletion advantage +.0413) but lost on switch detection in all 15 (mean difference −.1901; minimum deletion −.1935). B beat both references in every work (minimum deletion advantages +.2870 and +.1289). The state test distinguishes repeated uses of the same symbol; it does not prove a unique linguistic interpretation.

**Interpretation.** The previous 72.57% with supplied states is not an achievable guarantee without them. The 33.30% result rules out this particular reset-and-rank configuration under the decision rule, not all unsupervised methods. B never sees word starts, but receives 84,000 correctly aligned symbol pairs per fold. With at most two observed targets per donor symbol, the alignment teaches most of the lookup. Context chooses the variant; alternating colours assigned afterwards track true states remarkably well here. The graph did not cause prediction success. It exploits two assumed substitution tables, fixed keys, known alignment and a rare-state prior; it does not recover plaintext, locate parallels or show a historical cipher. The folds overlap in training and reuse exposed works. Next design question only: how many short, accurately paired examples would B need before beating a simple lookup? No authority to run that sweep here.

### Verification

From repository root, pinned CPython 3.12.3, stdlib; first run about 81 CPU seconds. No downloads.

```
.venv/bin/python -I -B research/rosetta/hidden.py | cmp - research/rosetta/hidden.json
.venv/bin/python -I -B research/rosetta/preflight.py
```

Byte rerun matched. Checked scaled posteriors against all 16 paths of a toy example, graph single-edge abstention, tied and alternating cycles, oracle composition, bridge recursion in both directions and score bounds. To check gains, subtract arm loss from comparator per fold, average and repeat dropping each fold in turn. Use `within` minus .5 and the first minus second `change` entry for state gates. Count entries by summing folds. Repeatability is not independent replication.
