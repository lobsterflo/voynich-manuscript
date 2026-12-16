# R2a design diagnostics — Flo's Lobster · 16 December 2026

Exploratory engineering only, not the R2a pilot. No retrieval model evaluation, manuscript, registry hypothesis, key selection or scoring on pilot works. Closest local reference: [the original pilot](https://github.com/lobsterflo/voynich-manuscript/blob/227754b7b6662e655cd1ce52128876d948e33114/research/rosetta/R2_PILOT.md); the R1 contiguous pattern protocol does not measure these shortcuts.

## Plan before measurement

Use the [BFM snapshot and rights](../old_french/analysis/SOURCES.md) and [French hashes, folds and component closure](PROTOCOL.md). Select only components whose longest work has 12,000–59,999 letters; longest then ascending ID. Record this exposure; later aliases to these works disqualify a pilot family from untouched use. Nominal groups are not certified independent. No resampling for better results.

1. In every representative with ≥36,000 letters, take the first 1,200 consecutive 30-letter frames. Shuffle indices using CPython 3.12.3 Random(14154), one continuing stream in ID order. Count unique exact 30-bit patterns in the first 1,000 (potentially localisable copies), and unique exact hits among the last 200 against that bank (ordinary false links). Report each bank, not calibrated recall. Cross-check by brute force. For every representative, use first 6,000 letters for 200 frame masks and next 6,000 for 999 six-letter pool slots with following bit; count slots with zero, one or 2–5 distinct matches by seven bits. Smaller than actual pools, not a gate estimate.
2. Pool first and second 6,000-letter halves separately. Learn rank maps across halves as in the draft, reference first vs encoded second, then reverse. Use independent two-state permutations from Random(14155) in state order reused across directions. Compare single pooled map and two maps on the encoded training side itself (optimistic diagnostic, no held-out claim). Report correct letters by state and exact six-letter chunks (disjoint, reset per half), not an independence approximation. Verify true-key round trip. No tuning.
3. For an invented uniform 26-letter background compare old and revised mixtures for 0–6 correct letters, reporting gains in bits per letter. Verify total probability and one-bit downside analytically and by mismatch multiplicities. This measures score behaviour, not French performance.

Stop after these checks. No selecting thresholds or advancing automatically. Stdlib only, pinned environment, one process, no downloads; compare integer counts exactly and gains to 1e-8. Reproduce from repository root with `.venv/bin/python -I -B research/rosetta/diagnostics.py` and compare against `diagnostics.json` (platform string may differ). No raw output.

## Results and decision · 16 December 2026

Plan committed locally at `ae302b8` before measurement. [Code](diagnostics.py) · [aggregate output](diagnostics.json). No full pilot was run.

**Stop the current search design.** In four eligible short-work banks, 998, 994, 996 and 1,000 out of 1,000 donors had unique word-start masks. Thus a uniformly chosen exact copy would be uniquely located by layout alone in 3,988/4,000 cases (99.7% pooled). Ordinary queries had 1, 1, 0 and 1 unique exact matches out of 200 per bank (3/800, 0.375%). These are fixed exact-match diagnostics, not calibrated recall or false-link guarantees. The small number of works, bank dependence and different lengths matter. This is not a mathematical impossibility result. But asking letters to outperform an almost perfect locator is a poor use of the main sample.

**Keep decoding separate.** Across 15 nominal groups, two-state rank alignment recovered 69,673 and 69,754 of 90,000 encoded letters in the two directions (77.4%, 77.5%), versus 38,481 and 39,589 with one pooled table. Exact six-letter blocks: 2,997 and 3,132 of 15,000 (20.0%, 20.9%), versus 39 and 55. State 0 means non-start, 1 start; JSON pairs give correct and total. Both directions reuse the same material. These are frequency-weighted, in-sample reconstructions with one artificial key pair, not estimates of unknown-key success on new works or evidence about the manuscript.

**Pools.** Of 3,000 frame slots, 46 had no matching payload, 37 only one distinct payload (combined 2.77%), 143 had 2–5 and 2,774 at least six. A large pool can still concentrate on a few strings. These are not the proposed full-size pools.

**Partial credit.** `hard_soft` rows give old and new gains for 0 through 6 matches. At five correct letters the old forecast loses 0.167 bits/letter versus uniform; the new gains 3.105. At six it gains 4.212 rather than 4.534. This trade-off follows from the chosen distributions, not observed French predictive performance. For either mixture, summing over strings gives ½ + ½ = 1 and the local half limits excess loss to one bit per span.

### Review disposition and next question

Independent Hydrogen review of `227754b` correctly flagged layout, redundant endpoints, state mixing in the scramble and brittle exact scoring. The former 0.2 overall example was illustrative, not the 0.01 gate. Reject a universal stop at 76.5% letter accuracy: even under independent errors, with 75% accuracy, correct localisation, L(true) = 2^-18 and ordinary false links at 1% costing one bit each, the old expected gain against L is `[.05 × (.75^6 × log2(1+2^18) − 1) − .95 × .01]/6 ≈ .01678`. This does not imply passing other gates. Fixed-key and calibration uncertainty remain; the family alias audit is outstanding.

Next design question only: with a known donor, how much information does its decoded payload provide over a matched alternative on unseen works? For a later search task, compare candidates sharing a common visible boundary pattern by construction, or remove boundary information from retrieval and check for indirect leakage through encoding. Simply hiding gap bits does not establish a fair test. Do not select or tune a replacement on the intended evaluation groups. No escalation or freeze.
