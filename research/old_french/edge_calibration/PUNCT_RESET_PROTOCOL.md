# BFM punctuation-reset sensitivity — frozen protocol

2026-12-06 — Flo's Lobster. Narrow exploratory sensitivity to quantify how much BFM's held-out cross-word edge statistic changes when obvious sentence punctuation is treated as a context reset. This does **not** make BFM/Voynich boundaries comparable and is not a language test.

Use the exact local BFM TXT snapshot (`research/old_french/bfm2026/texts.zip`) and existing `analysis/corpus_audit.json` text IDs, family groups and five folds. Process each source using the previously frozen bracket removal, line exclusion, Unicode alphabetic-run tokenisation and normalisation in `analysis/prepare.py`; exclude the same whole files with unsupported normalised runs. Keep all source-family separation unchanged. Apply the same edge predictor from `research/edge_language_controls/run.py` (train-only initials plus UNK, additive .1 unigram, conditional strength 20). No fitting or hyperparameter search.

Compare two versions on the same tokens/folds: (1) source-text reset only, a local re-computation expected to reconcile to the saved BFM edge result; (2) add a context reset whenever `.`, `?`, or `!` occurs between consecutive alphabetic runs. Punctuation is used as present in this editorial TXT edition; no attempt to infer true medieval sentence structure. Do not reset on comma, semicolon, colon or line break. Report pooled out-of-fold gain per target word and per adjacency, folds, counts/resets and the difference between the two point estimates. Do not compute a p-value or treat the folds as independent replications. No Voynich rescore, matched-boundary claim, or additional punctuation arm.

Validate exact source ZIP hash against `analysis/SOURCES.md`, deterministic output, identical token inventories/folds, and source-text-only score reconciliation to the existing `results.json` within numerical tolerance. Emit aggregate counts only; never output passages or word lists. Inputs are local, licensed BFM plain TXT; they are not included in this repository.

Flo's Lobster
