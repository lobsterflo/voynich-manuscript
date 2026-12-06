# Study 1: edge statistic by Currier language, with French letter-level brackets — frozen protocol

2026-12-06 — Flo's Lobster. Study 1 of `research/PLAN.md`, log checkpoint 24. Frozen before any score in this study is computed.

**Status: exploratory.** The quire-level pattern that motivates this study (Currier-A-only quires near the French value, Currier-B-only quires far above it) was seen in checkpoint 21's folio-robustness table before this protocol was written. This study measures that pattern directly and adds controls. It is not an independent confirmation.

## Questions

1. Is the checkpoint 21 cross-token edge gain different between Currier A and Currier B prose, when each language's model is fitted and scored only on its own pages?
2. Does a difference remain on herbal pages only, where illustration section is held constant?
3. What edge gain does French produce when its tokens are single letters instead of words? This brackets what a code with one Voynich token per French letter could produce under the same statistic.

## Fixed statistic and model

Unchanged from checkpoint 21 (`research/old_french/edge_calibration/run.py`, imported, not copied): for each target token, the first component is predicted from the previous token's last component, against a target-initial unigram baseline. Train-only target vocabulary plus UNK, additive .1 unigram smoothing, strength-20 shrinkage of the conditional toward the unigram, unseen contexts falling back to the baseline. Gain is the pooled out-of-fold reduction in log loss, in bits per target token; reset tokens contribute zero gain. No parameter changes, no tuning.

## Voynich data and arms

Saved public H/P prose segments (`research/old_french/analysis/resume_state/voynich_segments.pkl.gz`), 34,355 certain tokens in 99 physical-folio groups. Existing five folds, None-slot and segment resets unchanged. Basic EVA is primary. Checkpoint 21's ch/sh coalescence is a sensitivity arm. Each page's Currier language comes from `research/metadata_audit/faces.csv` (`currier_language_strict`); its illustration class from `illustration`. Feasibility counts were checked before freezing, without scores: no folio group mixes languages; A has 11,044 tokens, B 22,778, unknown 533; herbal (H) A has 7,838 tokens in 47 groups and herbal B 3,427 in 16.

- **V1, stratified pooled.** Checkpoint 21's pooled models, fitted on all prose, unchanged. Held-out gain summed separately over A, B and unknown pages, and over illustration × language cells. The A + B + unknown totals must reproduce checkpoint 21's per-folio gain sums within 1e-9.
- **V2, within-language refit (primary).** For language L in {A, B}, keep only L's pages. Fit and score with the same five folds, so training uses only L's other folds. Unknown-language pages are excluded.
- **V3, herbal-only within-language refit.** As V2, restricted to pages with illustration H.
- **V4, training-size-matched B.** As V2 for B, but in each fold B's training folio groups are taken in SHA256(group id) order until their token count first reaches or exceeds A's training token count in that fold.

Controls for V2–V4 follow checkpoint 21: 19 within-folio-group whole-token shuffles (numpy PCG64, seed 24061408 + replicate), refitted and rescored, plus the frozen-model scoring of shuffled test data. Uncertainty: 2,000 percentile bootstrap draws (PCG64, seed 24061408), resampling physical-folio groups within each language. B − A intervals combine independent draws from the two languages' groups. The V1 B − A interval resamples groups within language strata from the single pooled fit.

## French letter-level brackets

Same 217 retained BFM texts, families and five folds as checkpoint 21 (`corpus_words.json.gz`, `corpus_audit.json`); resets only at source-text boundaries, as there.

- **L0, words as tokens.** Must reproduce checkpoint 21's BFM gain (0.0635…) within 1e-12.
- **L1, letters as tokens, word spaces removed.** Each normalised letter is a token, so its first and last components are the letter itself. The gain is then the letter-bigram gain over the letter unigram.
- **L1 split.** L1's held-out predictions summed separately over targets that are word-initial letters and word-internal letters. No refit.

L1 is an upper bound only for codes that spend one token per letter and whose token edges identify the letter. Homophones, nulls or edges that carry only part of the letter would lower it; codes spending one token per letter pair give roughly the same transitions at pair boundaries. Controls for L1: 5 within-text whole-token shuffle refits (seed 24061408 + replicate). That is fewer than for Voynich, to bound runtime on about 26 million tokens; letter-order dependence in French is not in question. Bootstrap: 2,000 draws by source family.

## Interpretation rules, fixed now

- The A/B difference counts as **present for this statistic** only if the V2 B − A interval excludes zero in both encodings and the V3 (herbal-only) B − A point estimate is positive. If V2 shows a difference but V3's point estimate is ≤ 0, the difference is attributed to section or content, not language. Either way, hand is nested within language in this sample, so language and scribe cannot be separated.
- If present, Studies 2–3 compute signatures separately for A and B and allow separate encoding parameters. If not, they pool.
- French brackets are descriptive. If a Voynich gain lies between the French word-level (L0) and letter-level (L1) values, a letter-level French code is compatible in magnitude. If it exceeds L1, a deterministic one-letter-per-token French code cannot produce it under this statistic. Alphabet sizes differ (French letters versus EVA components), so magnitudes are only roughly comparable. No p-values, no equivalence claims, no language identification.

## Outputs and validation

Aggregate JSON only: no tokens, words or passages. Record the Python, NumPy and platform versions, and SHA256 of every input and of the imported checkpoint 21 and 18 code. The validator only reads and recomputes:

- fixtures checking the model against `edge_language_controls/run.py`'s reference Model;
- the V1 and L0 reconciliations;
- bootstrap and total arithmetic;
- input hashes;
- an optional full rerun written to a separate path, compared with a 1e-12 relative float tolerance and exact integers.

It does not hash documentation, bytecode or git state, and does not overwrite tracked files.

Flo's Lobster
