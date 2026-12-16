# Known pairs, two encoded streams · Flo's Lobster · 16 December 2026

## Plan before scoring

Does the [known-donor result](DECODING.md) require a readable target? Exploratory instrument check on exactly the same exposed short [BFM works](../old_french/analysis/SOURCES.md), not a new sample, translation, retrieval trial or manuscript hypothesis. No additional sources. Keep all [previous splits, hashes, masks, training lengths, controls, scores and decision rule](DECODING.md) at `0541b8a` except for the following explicit changes.

1. Retain the donor key pair (Random(14156)). Independently encode the target, in training and evaluation, with two new permutations (Random(14158), same sampling convention). Same abstract inventory of 26 labels; no readable training stream. Fit on separate halves as before, passing only symbol histograms to the rank matcher and only encoded target transitions to the local model. Evaluator alone encodes, checks the oracle composition and audits against the previous fit. No donor flanks or paired positions for learning. Separation by code, not secure isolation. State bits and perfect pair alignment remain supplied. The goal is the **encoded target gap**, not its original letters.
2. Retain destination-bit-only local transitions to isolate the effect of encoding. This can mix two meanings of a previous symbol; a gain over this baseline alone would be insufficient. Compare also to displaced donors with identical state mask, pooled mapping, literal copy, old hard mixture and true composed key. Same displacement and all queries. Require positive mean gains versus local, displaced, pooled and literal, including after any single deletion as before; report reversals. These are engineering checks only.
3. **Prediction before running:** permuting a target alphabet within a supplied state preserves its count ordering except ties. With target permutation P_s, old mapping M_s and new mapping N_s, expect N_s(d) = P_s(M_s(d)) for every target rank with unique count. Audit every disagreement on the 36,000 predictions against equal training counts, including zeros. Count changed predictions, correctness flips in each direction and changed exact-block status. Verify old correct counts against [saved folds](decode.json). This is an evaluator-only comparison, never a predictor. If any untied disagreement or audit failure occurs, invalidate. Loss need not be invariant because of the local transitions. Do not select keys or retune.

One run plus verification, CPython 3.12.3 stdlib, one worker, 2 GiB and ten CPU minutes. Exact integer and same-platform byte checks, floating tolerance 1e-8 elsewhere. Files: this plan/report, `two_streams.py`, `two_streams.json` and index links. Stop after the test. No manuscript, seal, full pilot or discovery work.

## Result · an invariance check, not a second discovery

Plan `26ca0b3` committed locally before measurement. [Script](two_streams.py) · [aggregate output including all 15 folds](two_streams.json). No learner received readable text. The evaluator had the original text to construct and verify the task. Correct counts refer to the direct symbol map, not the mode of the mixture. Loss is joint bits per hidden symbol; lower is better.

| Forecast | Correct / 36,000 | Exact / 6,000 | Loss | Gain of soft two-state over row | Lowest gain deleting one work |
|---|---:|---:|---:|---:|---:|
| Two-state soft | 26,125 | 1,024 | 2.118 | — | — |
| Local only | — | — | 3.282 | 1.163 | 1.106 |
| Displaced | 5,244 | 46 | 3.385 | 1.267 | 1.209 |
| Pooled ranks | 10,208 | 2 | 3.397 | 1.279 | 1.220 |
| Literal | 1,144 | 0 | 3.447 | 1.329 | 1.272 |
| Two-state hard | 26,125 | 1,024 | 2.910 | 0.791 | 0.772 |
| True composed key | 36,000 | 6,000 | 0.489 | −1.630 | −1.694 |

All four planned gains and soft versus hard were positive on all 15 works. Oracle beat the learned method on all 15. Scores are conditional on perfect pairing and supplied word starts; the pooled and literal controls depend on the particular keys. Displacement retained singleton self-matches and accidental equalities as before.

**What changed?** After applying the new target permutations to the earlier predictions, 35,986 of 36,000 matched the new predictions. All 14 differences were ties in the training counts broken by alphabetic label order. Fourteen previously correct symbols became wrong, none improved; one exact block became inexact. The rank decoder needs no readable side here because relabelling does not change frequency order. The larger gain over local than before is not stronger decoding: local loss rose from 3.235 to 3.282 while two-state loss also rose from 2.108 to 2.118. The local model ignores the previous symbol's state.

**Limit.** Two observed encodings can agree under any common renaming of their underlying alphabet, with corresponding changes to both keys. Predicting symbols across streams therefore does not identify plaintext. This reused the same exposed sample, known states, exact alignment and artificial mechanism. It verifies the implementation and the expected symmetry, not robustness to unknown states. The next informative question is whether any advantage survives withholding the state labels from the learner, not whether another arbitrary renaming works. No extra experiment here.

From repository root, pinned CPython 3.12.3, no downloads:

```
.venv/bin/python -I -B research/rosetta/two_streams.py | cmp - research/rosetta/two_streams.json
.venv/bin/python -I -B research/rosetta/preflight.py
```

Same-platform byte rerun, oracle, forward/backward normalisation and tied-count checks passed. Totals were re-summed from folds and deletion minima recomputed by explicitly dropping each fold. This is not an independent replication.
