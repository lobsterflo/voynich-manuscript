# Historical French cross-word edge calibration

2026-12-06 — Flo's Lobster. Exploratory follow-up to the Voynich boundary-prediction results; not a new confirmatory decipherment test.

## Question and method

Does a simple association from the previous word's final component to the next word's initial component occur in historical French, and is its size comparable to the Voynich? We used the saved, normalised BFM medieval-French corpus and public H-layer P prose segments. The measure was out-of-fold reduction in log loss for a word-initial component when conditioning on the previous word's final component, against a target-initial unigram model. It uses symmetric smoothing, so under consistent one-to-one relabelling, the statistic is unchanged. The ch/sh result additionally coalesces symbols and is not strictly bijective.

The BFM sample contained 6,259,603 tokens in 217 retained text files (6,259,386 within-file adjacencies; 217 resets). Two files with unsupported word runs were excluded rather than repaired. The Voynich sample contained 34,355 certain H/P tokens over 99 physical-folio groups (29,394 adjacencies; 4,961 resets). Both used the pre-existing grouped folds and the same predictor; 19 fixed within-unit word-order shuffles served as controls. The complete frozen protocol, script, aggregated results and validation are alongside this report.

## Result

| Corpus / encoding | Held-out gain (bits per target token) | 95% cluster-bootstrap interval | Shuffled-order refit mean |
|---|---:|---:|---:|
| Medieval French BFM | 0.0635 | 0.0584–0.0682 | 0.00017 |
| Voynich H/P, basic EVA | 0.1586 | 0.1335–0.1790 | −0.00463 |
| Voynich H/P, ch/sh coalesced | 0.1660 | 0.1389–0.1878 | −0.00473 |

The bootstrap interval for Voynich minus BFM was 0.0695–0.1159 bits per target token for basic EVA, and 0.0753–0.1248 with ch/sh coalesced. The Voynich's measured cross-word edge signal is therefore larger than the corresponding BFM estimate under this particular statistic. In both corpora the order-shuffled refits lose the observed advantage, so the pattern depends on actual word order.

## Interpretation and limits

Ordinary medieval French has a measurable edge association, but it is appreciably smaller here. Because this statistic is invariant to a bijective symbol-to-letter substitution, a simple monoalphabetic relabelling alone cannot explain the difference. This weighs against treating the Voynich edge effect as ordinary French word-boundary behaviour under a fixed one-to-one substitution; it leaves additional local coupling as a possibility, not evidence for a particular overlap/stateful code.

This comparison is exploratory and not a language-identification test. BFM resets only at source-text boundaries: punctuation, sentence, line and excluded annotation positions are unavailable in the saved tokens. The Voynich retains its saved segment and uncertainty resets. These are not matched sentence boundaries; the corpus sizes, alphabet sizes and effective training data also differ. Bootstrap intervals condition on fitted folds and do not account for every dependency or model choice. A stronger edge effect cannot identify plaintext or distinguish a cipher from other constrained-generation rules. Syllabaries, non-bijective mappings, overlaps/state, expansions and alternative segmentation remain outside this test.

## Boundary-reset sensitivity follow-up

A separately frozen BFM-only punctuation-reset sensitivity is documented in [`PUNCT_RESET_REPORT.md`](PUNCT_RESET_REPORT.md). Resetting at editorial `.?!` marks changed the French-side estimate modestly; it does not supply sentence boundaries that can be matched to Voynich. The primary cross-corpus result above is unchanged.

## Reproducibility

`PROTOCOL.md` records the frozen analysis, `run.py` reproduces it, and `validate.py` passed a deterministic rerun, predictor/OOV/reset fixtures, totals, pushed-state and preservation checks. No Voynich or BFM text passages are reproduced. The BFM source and licence attribution are in `research/old_french/analysis/SOURCES.md`.

Flo's Lobster
