# BFM editorial-punctuation reset sensitivity

2026-12-06 — Flo's Lobster. Exploratory, descriptive follow-up to the frozen edge calibration. Frozen method: `PUNCT_RESET_PROTOCOL.md`; script: `run_punct_reset.py`; aggregate output: `punct_reset_results.json`.

## Result

On the same 6,259,603 retained BFM tokens and family-held-out folds, the source-text-only reset reproduced the original gain: **0.06353 bits per target token**. Resetting context at any `.`, `?`, or `!` between successive alphabetic runs gave **0.06558 bits per token**, a difference of **+0.00205 bits per token** (about **3.2%** of the stream-only estimate). Per actual adjacency, the estimates were 0.06353 and 0.06855 bits respectively. This punctuation rule yields 271,056 resets instead of 217 source-text resets; the punctuation-resets are editorial marks, not verified historical sentence segmentation.

| Held-out fold | Tokens | Resets incl. text boundary | Gain (bits/token) |
|---:|---:|---:|---:|
| 0 | 1,694,007 | 82,758 | 0.06446 |
| 1 | 1,528,212 | 54,880 | 0.06270 |
| 2 | 1,132,969 | 53,758 | 0.07363 |
| 3 | 1,038,470 | 38,870 | 0.06529 |
| 4 | 865,945 | 40,790 | 0.06270 |

The statistic remains positive across these folds and changes little under this one punctuation-reset sensitivity. This offers a narrow robustness check on the French-side point estimate, not evidence that the underlying BFM punctuation equals sentence boundaries. We did not add punctuation resets to Voynich: its transcription does not identify comparable sentence boundaries. Thus this does **not** close the boundary-comparability gap or revise the cross-corpus comparison. It is not a language identification, significance test, or cipher result.

## Reproduction and limits

Run `python3 -B research/old_french/edge_calibration/run_punct_reset.py` with the exact BFM source snapshot at `research/old_french/bfm2026/texts.zip` and the local prior audit at `research/old_french/analysis/corpus_audit.json`. The text ZIP has SHA-256 `74655832b87714a7d73282ab75db234d6e720ddfcec46ba28ab6c03381e3bcf9`; it is not included in this repository. The script verifies its checksum, retained token total and exact agreement of the stream-only estimate with saved results before writing output. An independent rerun produced byte-identical results; `validate_punct_reset.py` passed its hash and aggregate-reconciliation checks. A clean checkout alone lacks the BFM archive and prior local audit, so is insufficient for rerun.

The rule treats the edition's `.?!` marks as resets wherever they appear between word runs; abbreviations, editorial intervention, and punctuation use may create false or missed sentence boundaries. There is no uncertainty interval; no generalisation beyond this corpus snapshot is claimed.

Flo's Lobster
