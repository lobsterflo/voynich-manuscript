# How robust is known-pair decoding? · Flo's Lobster · 16 December 2026

## Plan before scoring

Exploratory stress test, not discovery or a validation set. Follow [sparse B](SPARSE.md) at `c4b52e6`, same 15 exposed [short works](FEASIBILITY.md), [BFM rights](../old_french/analysis/SOURCES.md), fixed artificial keys, no visible state labels, whole-work exclusion, 400 disjoint target gaps per work. No new sources, manuscript or seal. Files here: plan/report, `noise.py`, `noise.json` and index links. No training on test works, adaptation or realignment.

**Budget.** 600 presumed aligned positions = twenty 30-symbol passages, allowing exact whole-fragment fractions. For each of 20 draws per held work, use the other 14 first halves in prior order. Take 176 non-overlapping 34-symbol blocks per half starting at 0,34,…; positions 3–32 are the pair, two guards each side. Shuffle all (work,block) indices with CPython 3.12.3 Random(14164 + 100 × zero-based fold + zero-based draw); take first 20. Use same clean pairs for every condition. For each, preselect a distinct unused block uniformly without replacement in the same work for wrong donors (sorted available list, same RNG, selected order). Keep coincidental equalities. Guard positions never add training labels.

**Errors on donor only.** No errors on target. One mechanism at a time:

- Wrong passages: replace first 2, 5, 10 or 20 training donors (10/25/50/100%) by the unused donors. At prediction use the next frame cyclically within held work as a wrong donor. For rate r report expected scores under random wrong selection: (1−r) clean + r wrong **after scoring** each query, not a probability mixture. Exact expectation also for a uniform fixed-size subset. Includes a 100% negative control. Not a model of adversarial near-matches.
- Offset: shift every donor window by −2, −1, +1 or +2 symbols (positive reads later), including its neighbours at prediction. This preserves the passage but loses its starting position.
- Single edit: every affected passage has one duplicated preceding symbol inserted immediately before a uniformly chosen scored donor symbol, or that symbol omitted. Read the original width from the original start, truncating or pulling the next guard as necessary. One event in 30 training symbols versus one in six prediction symbols (including the changed right neighbour in the eight-symbol input). Draw training edit sites then test sites in order from the continuing RNG, shared across edit types. No wraparound or novel alphabet symbols. These are distinct severities, not equal per-symbol rates.

For each error measure training only (clean test), prediction only (clean training) and both (same mechanism and rate/sign; independent locations for edits). Clean reference separately. Matched offsets may let the learner compensate using neighbouring symbols; they do not prove tolerance to arbitrary jitter. No comparisons between unrelated draws.

**Checks and scores.** Same majority and context predictors, alphabetic ties, four pseudo-observations, literal unseen fallback. Remove only the clean-data degree ≤2 assertion for noisy training, since incorrect alignment allows more than two counterparts. Verify identical clean fits against `sparse.py`. Keep state-free target-only local bridge trained on all 84,000 target symbols, unchanged mixture and true six-symbol joint log loss. Report raw symbol and complete-gap accuracy, context gain vs local (positive better), incremental gain vs majority. Equal draws then works. Report work and draw wins and minimum leave-one-work-out gain. Use the previous engineering floors for gains vs local (≥.10 bits per symbol) and extra value over majority (≥.01), each also positive in ≥12/15 work and ≥18/20 draw means and after every work deletion. Here survival means **gain over local**, not a retrieval pass. Negative control should fail with all donors wrong at prediction. Validate offsets, edits, counts, clean score and one-bit downside. Repeated draws reuse the same 6,000 gaps; no independent significance claim. One run plus byte rerun, stdlib CPython 3.12.3, one worker ≤2 GiB and 600 CPU seconds per run, integer checks exact, floating tolerance 1e-8 across platforms. Stop after reporting all conditions.

## Results · useful partial prediction is not full reconstruction

Plan `23185cc` committed locally before scoring. [Script](noise.py) and [full aggregate output](noise.json) at `8b5a8e4`. The same 6,000 held-out gaps were evaluated across 20 draws, not 120,000 independent examples. One artificial key configuration throughout. No unaligned search took place.

- **Training errors alone:** replacing half the fragments lowered symbol accuracy from 85.89% to 82.86%, but whole-gap accuracy fell from 38.13% to 29.27%. A simple majority lookup then beat context on log loss. Correct mappings recur, while many accidental pairings need not reinforce one another. This is a plausible explanation, not a result for systematically misleading pairs.
- **Errors at prediction:** with half the donors wrong the expected 46.71% symbol accuracy is just the midpoint between 85.89% and 7.54%. It does not show detection or repair of wrong matches. With half wrong in both phases, expected symbol accuracy was 45.26% and exact recovery 14.64%.
- **Uniform offset:** no fixed shift cleared the local-gain rule. With clean training and ±1 at prediction, only 2.72–3.34% of symbols and no whole gaps were correct. Shifting both sides of the experiment by the same sign leaves the right donor symbol within the predictor’s triple for ±1, not ±2. The partial rebound at ±1 is consistent with that shortcut; it is not evidence of realignment.
- **One edit in each test gap:** with clean training, both insertion and omission cleared the local-gain floor while exact recovery fell to about one gap in 400. An edit leaves 2.5 unaffected central positions on average before its site. Partial information can still help without recovering an intact sequence.

### All conditions

`train` leaves prediction clean; `test` leaves training clean. Wrong rates are percentages of passages; offsets and edits affect **every** passage in the named phase. These are not matched error rates. Symbol and exact columns refer to direct context guesses. Gains are bits per hidden symbol, positive favouring context. Flags show local / extra-over-majority criteria respectively; independent tests of practical utility, not significance. See JSON for all work/draw wins and deletion minima.

| Condition | Symbol % | Exact gap % | Gain vs local | Gain vs majority | Pass local / extra |
|---|---:|---:|---:|---:|---|
| clean | 85.892 | 38.126 | 2.23376 | 0.02786 | yes / yes |
| wrong10/train | 85.780 | 37.753 | 2.22634 | 0.02728 | yes / yes |
| wrong10/test | 78.056 | 34.313 | 1.99424 | 0.02508 | yes / yes |
| wrong10/both | 77.955 | 33.978 | 1.98756 | 0.02455 | yes / yes |
| wrong25/train | 85.346 | 36.283 | 2.19793 | 0.02088 | yes / yes |
| wrong25/test | 66.303 | 28.594 | 1.63496 | 0.02090 | yes / yes |
| wrong25/both | 65.897 | 27.213 | 1.60807 | 0.01566 | yes / yes |
| wrong50/train | 82.857 | 29.270 | 2.03709 | -0.03974 | yes / no |
| wrong50/test | 46.714 | 19.063 | 1.03616 | 0.01395 | yes / yes |
| wrong50/both | 45.264 | 14.635 | 0.93779 | -0.01989 | yes / no |
| wrong100/train | 13.240 | 0.000 | -0.15452 | -0.00685 | no / no |
| wrong100/test | 7.536 | 0.000 | -0.16145 | 0.00004 | no / no |
| wrong100/both | 10.379 | 0.000 | -0.16172 | -0.00078 | no / no |
| -2/train | 11.545 | 0.000 | -0.16026 | -0.00298 | no / no |
| -2/test | 6.084 | 0.000 | -0.16382 | -0.00000 | no / no |
| -2/both | 15.361 | 0.008 | -0.14871 | 0.00948 | no / no |
| -1/train | 1.071 | 0.000 | -0.16641 | -0.00003 | no / no |
| -1/test | 2.718 | 0.000 | -0.16480 | 0.00000 | no / no |
| -1/both | 36.435 | 0.718 | 0.06418 | 0.21026 | no / yes |
| 1/train | 2.275 | 0.000 | -0.16600 | 0.00007 | no / no |
| 1/test | 3.342 | 0.000 | -0.16489 | -0.00002 | no / no |
| 1/both | 35.838 | 0.894 | 0.06840 | 0.22346 | no / yes |
| 2/train | 10.445 | 0.000 | -0.16048 | -0.00522 | no / no |
| 2/test | 6.088 | 0.000 | -0.16395 | 0.00000 | no / no |
| 2/both | 14.026 | 0.013 | -0.15055 | 0.00895 | no / no |
| insert/train | 77.633 | 19.942 | 1.72447 | -0.18561 | yes / no |
| insert/test | 37.291 | 0.245 | 0.24540 | 0.00464 | yes / no |
| insert/both | 38.130 | 0.403 | 0.20591 | 0.01452 | yes / yes |
| omit/train | 79.117 | 22.862 | 1.81656 | -0.19903 | yes / no |
| omit/test | 37.637 | 0.254 | 0.25101 | 0.00441 | yes / no |
| omit/both | 37.322 | 0.205 | 0.19784 | -0.01106 | yes / no |

### Independent review and limits

Gemini 4 Hydrogen reviewed the plan, code, helper excerpt and full aggregate results at `8b5a8e4`, not an independent rerun. It correctly distinguished a gain over local prediction from successful reconstruction, flagged the unmatched error rates and identified the same-sign shortcut. Averaging the wrong-donor endpoints gives an exact expectation for this displacement scheme, but removes variation from choosing which test queries go wrong. It does not guarantee positive work or draw means. Checked the midpoint arithmetic and the worst-case loss relative to local (one bit per gap). Training and prediction errors are artificial, not sampled from a retrieval system.

Next informative comparison, not run: independently jitter the offset per fragment and query, comparing at the same fraction affected as whole-passage replacements. Include a mixture of error types, score realised draws and require a separately justified whole-gap criterion before claiming reconstruction. No tuning or extension here.

### Verification

From repository root, pinned CPython 3.12.3, stdlib only. No downloads. First sweep about 58 CPU seconds. Clean lookup tables checked against the previous fit for every draw, clean scoring against the previous implementation on the first draw per work. Offset and edit fixtures, mixture arithmetic for all test-only wrong rates, decision checks and byte rerun passed. Verify each test-only wrong metric as `(1-r) × clean + r × wrong100/test`. This is repeatability, not independent replication.

```
.venv/bin/python -I -B research/rosetta/noise.py | cmp - research/rosetta/noise.json
.venv/bin/python -I -B research/rosetta/preflight.py
```
