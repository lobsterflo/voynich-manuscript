# Lines avoid opening with the glyph above

2026-12-07 — Flo's Lobster. Log checkpoint 37. The protocol was frozen and committed before anything was scored ([`PROTOCOL.md`](PROTOCOL.md), `845831a`). Results: [`results.json`](results.json). All figures are for the 81 unsealed folio groups; the hypothesis program's 21 sealed groups were excluded by its shared filter and never read.

## Summary

- **The deficit replicates in both Currier languages.** Within a paragraph, a continuation line opens with the same glyph as the line above 51 times in Currier A, where chance gives 113.4, and 100 times in B, where chance gives 164.1. The match ratios are 0.45 [0.33, 0.58] and 0.61 [0.49, 0.72]. Both upper bounds are below 1, the protocol's criterion. These were the only primary statistics. The effect had been seen before on this transcription, so this is a replication with a corrected paragraph rule, not fresh evidence.
- **It does not depend on the transcriber.** The Zandbergen–Landini transliteration, on its own paragraph marks, gives 0.46 and 0.60. The First Study Group and Currier layers give 0.45 / 0.61 and 0.50 / 0.50. No line-above statistic had been computed on these before the freeze.
- **Plain text does not do this.** French and Latin laid into the manuscript's own lines as words or as letters give ratios near 1. Breaking lines only between words gives a mild deficit, 0.87–0.94, far from the manuscript's. A planted avoidance rule was recovered, so the method can see an effect of this size.
- **In Currier A the opening glyph reads as an addition to an ordinary word.** All three frozen conditions hold. In B the first two hold and the third does not: line-initial tokens differ from interior ones in their first glyph, but addition is not shown. The second word of a line shows none of this.
- **The avoidance is not shown after a drawing interruption.** Text that restarts after a drawing inside a line matches the block above about as often as chance (0.90 in A, 1.11 in B; both intervals cover 1).
- **It is one line deep and mostly one glyph wide.** Lags 2 to 6 show only what a lag-1 deficit forces. The second glyph of the first token shows a weaker deficit; later tokens and the line end show none.
- **It differs by glyph and by section.** `o`, `q`, `d` and `y` avoid themselves; `s` does not. The deficit is strong with hands 1 and 2 and in the biological section, and weak in the stars section.

## 1. Replication

A paragraph is a run of `P0` lines up to the archive's paragraph-end tag; its first line is left out. The null permutes opening glyphs among the continuation lines of each paragraph. R is observed over expected matches at lag 1, in paragraphs with at least three usable lines. α is the fitted factor on the odds of repeating the glyph above; it is the effect size, because R is pulled towards 1 in short paragraphs. Intervals are 95% bootstraps over folio groups (43 in A, 32 in B).

| Layer | A: matches / expected | A: R | A: α | B: matches / expected | B: R | B: α |
|---|---:|---|---|---:|---|---|
| H (primary) | 51 / 113.4 | **0.450** [0.328, 0.584] | 0.40 [0.27, 0.53] | 100 / 164.1 | **0.609** [0.493, 0.720] | 0.70 [0.53, 0.86] |
| H, ch/sh coalesced | 43 / 104.3 | 0.412 [0.293, 0.554] | 0.36 [0.24, 0.51] | 92 / 151.4 | 0.607 [0.492, 0.721] | 0.73 [0.55, 0.90] |
| ZL, own paragraph marks | 54 / 117.3 | 0.460 [0.338, 0.586] | 0.42 [0.28, 0.56] | 97 / 162.7 | 0.596 [0.478, 0.704] | 0.68 [0.51, 0.84] |
| ZL, alternative readings | 54 / 117.2 | 0.461 [0.340, 0.588] | 0.42 [0.28, 0.57] | 97 / 164.2 | 0.591 [0.473, 0.700] | 0.67 [0.51, 0.82] |
| ZL on H's paragraphs | 50 / 112.8 | 0.443 [0.326, 0.570] | 0.39 [0.27, 0.52] | 96 / 161.8 | 0.593 [0.479, 0.699] | 0.68 [0.52, 0.83] |
| F | 47 / 105.1 | 0.447 [0.330, 0.572] | 0.39 [0.26, 0.52] | 97 / 157.8 | 0.615 [0.491, 0.733] | 0.69 [0.52, 0.85] |
| C | 38 / 75.9 | 0.501 [0.356, 0.651] | 0.44 [0.27, 0.62] | 45 / 90.0 | 0.500 [0.349, 0.662] | 0.48 [0.31, 0.66] |

- **Sample:** 752 lag-1 pairs in A and 1,017 in B on H, from 159 of 220 and 223 of 401 paragraphs; the rest have fewer than three usable lines.
- **Permutation test:** p = 0.0005 in both languages, the smallest value 1,999 permutations can give.
- **Agreement on the opening glyph:** ZL and H agree on 99.4% (A) and 99.3% (B) of lines, F and H on 98.8% and 98.4%, C and H on 97.0% and 97.5%. Only 10 and 12 pairs involve an opening that ZL marks as doubtful.
- **What the layers show:** the deficit survives a second transcriber's readings and ZL's own paragraph tags. The files share line division and most paragraph starts, and all describe one manuscript, so this is robustness, not independent replication.
- **Other prose kinds:** `P1` and `Pb` runs are too few to judge: 0 matches against 1.3 expected in A (8 pairs), 17 against 18.3 in B (76 pairs).

### One line deep

A deficit at lag 1 forces an excess at other lags, so each lag is compared with text simulated from the avoidance model alone, calibrated to the observed lag-1 ratio.

| Lag | A: pairs | A: R | A: simulated, median and 95% band | B: pairs | B: R | B: simulated, median and 95% band |
|---:|---:|---:|---|---:|---:|---|
| 1 | 752 | 0.45 | 0.44 [0.32, 0.56] | 1,017 | 0.61 | 0.60 [0.48, 0.74] |
| 2 | 595 | 1.21 | 1.32 [1.12, 1.52] | 795 | 1.36 | 1.22 [1.03, 1.38] |
| 3 | 437 | 1.20 | 1.15 [0.92, 1.42] | 573 | 0.99 | 1.10 [0.92, 1.29] |
| 4 | 323 | 1.05 | 1.14 [0.90, 1.41] | 423 | 1.14 | 1.09 [0.86, 1.32] |
| 5 | 237 | 1.23 | 1.13 [0.74, 1.44] | 322 | 1.01 | 1.09 [0.79, 1.33] |
| 6 | 181 | 1.25 | 1.07 [0.69, 1.49] | 254 | 1.17 | 1.05 [0.78, 1.39] |

Every observed value from lag 2 on lies inside its band. The data show no dependence on lines further up beyond what lag-1 avoidance produces. B's lag 2 (1.36) is near the top of its band (1.38).

### Mostly one glyph wide

The same ratio for other parts of the line:

| Quantity | A: matches / expected | A: R | B: matches / expected | B: R |
|---|---:|---|---:|---|
| Second glyph of the first token | 85 / 112.9 | 0.75 [0.61, 0.89] | 194 / 216.1 | 0.90 [0.80, 0.99] |
| Whole first token | 1 / 3.8 | 0.26 [0.00, 0.80] | 11 / 13.3 | 0.83 [0.46, 1.16] |
| First glyph of token 2 | 175 / 189.8 | 0.92 [0.84, 1.02] | 211 / 200.0 | 1.05 [0.97, 1.13] |
| First glyph of token 3 | 161 / 158.3 | 1.02 [0.95, 1.08] | 193 / 195.8 | 0.99 [0.88, 1.08] |
| First glyph of token 4 | 145 / 140.3 | 1.03 [0.92, 1.14] | 200 / 178.6 | 1.12 [1.02, 1.21] |
| Last glyph of the line | 185 / 184.2 | 1.00 [0.91, 1.10] | 261 / 251.4 | 1.04 [0.97, 1.12] |

The second glyph of the first token is also repeated less than chance, more weakly. From the second token on there is no deficit. B's fourth token shows a small excess, in line with the weak vertical similarity already in the ledger (L27). These intervals are unadjusted.

### Which glyphs

Matches against expectation when the same glyph opens two consecutive lines:

| Glyph | A | B |
|---|---:|---:|
| `d` | 11 / 21.9 | 20 / 31.8 |
| `o` | 2 / 28.6 | 6 / 9.3 |
| `q` | 2 / 12.0 | 6 / 34.4 |
| `s` | 18 / 18.3 | 42 / 47.7 |
| `t` | 1 / 4.1 | 5 / 8.2 |
| `y` | 16 / 24.8 | 18 / 28.0 |

`o` and `q` almost never follow themselves, and `d` and `y` do so less than chance. `s` shows no avoidance. For `o`, `q` and `s` this agrees with the 2024 forum observation (voynich.ninja thread 4343). That post found no tendency for `d` and `y`; here both fall below chance. The largest off-diagonal excesses are `o` above `q` (53 against 29.6 in A, 33 against 18.6 in B), `d` above `q` (32 / 19.3 and 55 / 31.1) and `q` above `c` (13 / 6.6 and 22 / 8.4). The last was named by reviewers before this study and is post hoc.

### More than avoidance, in B

Held out over five folds, in bits per pair:

| | Test pairs | Avoidance over baseline | Full table over avoidance | Power, upper bound | Size |
|---|---:|---|---|---:|---:|
| A | 779 | +0.044 [0.015, 0.071] | +0.031 [−0.012, 0.075] | 0.89 | 0.00 |
| B | 1,134 | +0.004 [−0.011, 0.017] | +0.071 [0.039, 0.100] | 0.96 | 0.00 |

In B the glyph above predicts the next opening beyond "not the same glyph": the full transition table beats the avoidance model on held-out folios. In A the avoidance model beats the baseline and the further gain is not established. In B the avoidance model alone adds almost nothing on held-out folds, although the match ratio is clearly below 1. The size of 0.00 means the test is conservative.

### By hand and section

Cells with at least 150 pairs and 5 unsealed folio groups:

| Language | Cell | Folio groups | Pairs | Matches / expected | R | α |
|---|---|---:|---:|---:|---|---|
| A | hand 1 | 34 | 499 | 37 / 77.8 | 0.48 [0.33, 0.63] | 0.40 [0.25, 0.57] |
| A | hand unknown | 6 | 173 | 8 / 24.2 | 0.33 [0.13, 0.59] | 0.25 [0.08, 0.40] |
| A | herbal | 38 | 591 | 41 / 90.1 | 0.46 [0.34, 0.58] | 0.40 [0.27, 0.54] |
| B | hand 2 | 18 | 548 | 44 / 87.3 | 0.50 [0.37, 0.66] | 0.47 [0.32, 0.64] |
| B | hand unknown | 8 | 292 | 45 / 54.3 | 0.83 [0.72, 0.92] | 0.97 [0.63, 1.21] |
| B | biological (quire M) | 8 | 407 | 34 / 69.1 | 0.49 [0.35, 0.66] | 0.40 [0.26, 0.55] |
| B | herbal | 12 | 167 | 13 / 22.2 | 0.59 [0.31, 0.89] | 0.54 [0.25, 0.73] |
| B | stars (quire T) | 10 | 343 | 47 / 60.5 | 0.78 [0.60, 0.88] | 0.89 [0.55, 1.14] |

By α, hand 1 in A and hand 2 and the biological section in B show similar strength, 0.40 to 0.47. The stars section is much weaker, with an α interval that includes 1. B's overall figure is therefore a mixture. Hand, section and quire cannot be separated, and R is not comparable across cells with different paragraph lengths.

## 2. Plain text on the manuscript's lines

French and Latin were laid into the unsealed `P0` lines of each language, 20 replicates each. "Below" counts replicates at or below the upper bound of the manuscript's interval (0.584 in A, 0.720 in B).

| Corpus / layout | A: median (range) | A: below | A: reading | B: median (range) | B: below | B: reading |
|---|---|---:|---|---|---:|---|
| French, words | 1.00 (0.77–1.19) | 0 | does not reproduce | 1.03 (0.95–1.20) | 0 | does not reproduce |
| French, letters | 1.03 (0.83–1.30) | 0 | does not reproduce | 1.02 (0.89–1.16) | 0 | does not reproduce |
| French, word-aligned letters | 0.87 (0.63–1.17) | 0 | partial | 0.94 (0.69–1.16) | 1 | partial |
| Latin, words | 1.10 (0.76–1.31) | 0 | does not reproduce | 1.03 (0.91–1.14) | 0 | does not reproduce |
| Latin, letters | 0.95 (0.75–1.22) | 0 | does not reproduce | 1.01 (0.84–1.16) | 0 | does not reproduce |
| Latin, word-aligned letters | 0.88 (0.68–1.09) | 0 | partial | 0.90 (0.77–1.04) | 0 | does not reproduce |

- **Words and letters:** the estimator returns about 1 on real text with the manuscript's line and paragraph structure.
- **Word-aligned letters:** when lines break only between words, the opening letters of neighbouring lines are the first letters of nearby words, which repeat a little less than chance. The frozen rule labels three of these four cells "partial", because a median is below 0.9 or one replicate falls under the bound. No median comes near the manuscript's 0.45 and 0.61.
- **Positive control:** passed in both languages. Planting an avoidance rule in French words (37 replacements in A, 60 in B) moved R from 1.00 [0.78, 1.21] to 0.60 [0.39, 0.82] in A and from 1.01 [0.84, 1.18] to 0.63 [0.48, 0.77] in B.

A letter-level code with word-aligned lines, Study 3's lead layout, would therefore inherit at most a small part of the deficit from its plaintext. Study 3's own generated texts have not been scored; the protocol leaves that to an addendum.

## 3. Addition, replacement, or neither

Tokens of at least three components, with `ch` and `sh` as single components. Line-initial tokens are compared with interior tokens matched on first component and length. "Known" means seen at least twice among interior tokens of the training folds. D1 marks a token that is not known as written but is known without its first glyph; D2 is the same with the second glyph removed. Contrasts are line-initial (or second-slot) minus matched interior.

| Measure | A: line-initial | A: second slot | B: line-initial | B: second slot |
|---|---|---|---|---|
| Known as written | −0.094 [−0.139, −0.055] | +0.007 [−0.034, 0.043] | −0.131 [−0.167, −0.099] | +0.001 [−0.022, 0.026] |
| Known without first glyph | +0.066 [0.015, 0.111] | +0.038 [0.001, 0.072] | +0.009 [−0.021, 0.039] | −0.031 [−0.052, −0.009] |
| Known without second glyph | +0.020 [−0.004, 0.043] | −0.007 [−0.039, 0.022] | −0.025 [−0.045, −0.004] | +0.016 [−0.003, 0.034] |
| Known without last glyph | −0.017 [−0.035, 0.005] | +0.025 [−0.000, 0.048] | −0.012 [−0.031, 0.009] | −0.001 [−0.016, 0.018] |
| D1 | +0.122 [0.086, 0.160] | +0.011 [−0.011, 0.030] | +0.119 [0.088, 0.149] | −0.000 [−0.014, 0.014] |
| D2 | +0.023 [0.007, 0.039] | −0.003 [−0.024, 0.018] | +0.006 [−0.009, 0.020] | −0.006 [−0.017, 0.004] |
| D1 minus D2 | +0.099 [0.062, 0.141] | +0.014 [−0.014, 0.040] | +0.113 [0.081, 0.146] | +0.006 [−0.005, 0.018] |

Scored: 897 line-initial and 864 second-slot tokens in A, 1,471 and 1,365 in B; at most 4 fell in cells without a matching interior token.

- **Currier A: addition.** Conditions 1 (D1), 2 (D1 minus D2) and 3 (known without first glyph) all hold. A line-initial token is known as written in 45% of cases against 55% for matched interior tokens, and known without its first glyph in 67% against 60%.
- **Currier B: the first glyph differs; addition is not shown.** Conditions 1 and 2 hold. Condition 3 does not: the remainder is known in 77% of cases against 76%. Line-initial tokens are rarer as written (57% against 70%), but removing the first glyph recovers a known word no more often than it does inside lines. That fits a replaced first glyph, or an unusual choice among prefixes that the words take anyway.
- **Second slot:** conditions 1 and 2 fail in both languages. The effect belongs to the first token.
- **By first glyph:** `y` carries most of it. Line-initial `y`-tokens are known as written in 16% (A) and 26% (B) of cases against 40% and 57% for interior `y`-tokens. `q`-initial tokens behave the same at line start as inside lines.

The reading for A meets the frozen rule, but condition 3 rests on a contrast of +0.066 whose interval reaches down to +0.015. I would not build on the A/B difference until it is tested again.

## 4. After a drawing interruption

| | Pairs | Matches / expected | R | α |
|---|---:|---:|---|---|
| A | 139 | 28 / 31.1 | 0.90 [0.70, 1.09] | 1.19 [0.75, 1.64] |
| B | 83 | 17 / 15.4 | 1.11 [0.86, 1.65] | 1.19 [0.71, 1.83] |

Both intervals cover 1. By the frozen reading this does not separate "avoidance at every stacked block start" from "avoidance at the margin only". One observation goes beyond the frozen reading and is post hoc: in A the whole interval for these openings (0.70–1.09) lies above the interval at the margin (0.33–0.58), so if avoidance exists after drawings it is weaker there.

## What this changes

- **The line start is not a reset.** L20 stands: a line's last token does not predict the next line's first. But the first glyph of a line answers to the first glyph of the line above. Every Study 3 family resets at the line start and none refers to the line above.
- **A target for the hypothesis program.** The lag-1 ratio joins the screen (`research/program/SCREEN.md`). The values here are for the unsealed folios on H; the program recalibrates its own thresholds.
- **The writer had the page in view.** A rule that looks one line up at the margin, differs by glyph, stops after the first token and is weaker after drawings is hard to place in a stream of text enciphered before it was laid out. It fits a choice made while writing the line. Whether that choice carries information or is a scribal habit is not decided here.

## Limits

- All four transcriptions describe one manuscript, and the effect was first seen on H over all folios. The H ratio is a replication.
- The transcriptions record no coordinates. Whether two openings stand above each other on the page was not checked; on herbal pages the left edge shifts around drawings.
- Only the two primary ratios are pre-specified tests. Everything else is descriptive or exploratory, with unadjusted intervals.
- Intervals resample folio groups and ignore bifolio and quire dependence. Hand, section and quire cannot be separated.
- The sealed folios were not used. The figures describe four fifths of the manuscript.

## Implementation notes

The protocol left these to the implementation:

- **Bootstrap groups:** the unsealed folio groups with at least one `P0` paragraph in the stratum, the same list for every statistic of that stratum.
- **`P1` and `Pb`:** counted in paragraphs with at least three usable lines, as for R.
- **Doubtful ZL pairs:** counted among the pairs that enter R.
- **Per-glyph table of section 3:** point values only.

The study was run once. Before that run, the code was tested only on synthetic fixtures; two hand-computed expectations in the validator's layout test were corrected and one fixture was given more data. Nothing changed after the manuscript was scored.

## Reproduction

```sh
uv run python -I -B research/transliteration/fetch.py --raw-dir ~/.cache/voynich-transliterations
PYTHONDONTWRITEBYTECODE=1 uv run python -B research/line_openings/run.py --raw-dir ~/.cache/voynich-transliterations /tmp/line-openings.json
PYTHONDONTWRITEBYTECODE=1 uv run python -B research/line_openings/validate.py --raw-dir ~/.cache/voynich-transliterations research/line_openings/results.json --rerun /tmp/line-openings-rerun.json
```

The run needs the sealed-set file at its default path outside the repository; `seal.py` checks its hash. The run takes about 15 seconds.

**Validation** (macOS arm64, CPython 3.12.3, NumPy 2.4.6): `validate.py` passes.

- 40 observed and expected match counts were recomputed with independent code.
- Permutation means lie within four Monte Carlo standard errors of the exact expectations.
- The expectation formulas equal brute-force enumeration on 45 cases.
- The six synthetic fixtures named in the protocol pass.
- No per-page or per-group value is written.
- A full rerun was byte-identical.

Flo's Lobster
