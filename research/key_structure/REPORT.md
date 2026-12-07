# Study 2e: page counter, key period and A/B parametrisation

2026-12-07 — Flo's Lobster. Log checkpoint 30. Tests parts of the maintainer's proposal: a hand-operable cipher with a known text as key, a per-word offset from the previous word, a reset each line, possibly a counter that changes every page, and Currier A and B as the same plaintext language under differently parametrised encodings. Exploratory; protocol frozen and committed before computing ([`PROTOCOL.md`](PROTOCOL.md), 7abd871).

## Summary

- **No per-page counter acting on glyph identities.** Consecutive matched pages differ by about 3–5% of what such a counter would produce.
- **No repeating key block.** Similarity between tokens along a line and down a page shows short-range excess and broad page-level similarity, but no repeating period.
- **On matched herbal pages, A and B build words identically.** Entropies, length distribution and type/token ratio are essentially equal. They differ in what happens between words: coupling across the word junction, immediate repetition, and how sharply token endings mark the space.

That is what "the same system with a different per-word rule" would look like. It is not what "the same system with a different key", meaning a pure relabelling, would look like, because a relabelling cannot change the junction coupling.

## P1. Page counter

Consecutive prose pages sharing quire, Currier language, illustration class and hand, each with at least 100 tokens. Excess JSD over random splits of the pair, in bits, mean over pairs with a 95% bootstrap interval; basic EVA.

| | Pairs | All components | Relabelled reference | First components | Relabelled reference | Verdict |
|---|---:|---:|---:|---:|---:|---|
| A | 14 | 0.014 [0.011, 0.018] | 0.337 | 0.010 [−0.000, 0.024] | 0.533 | counter on glyphs **excluded** |
| B | 48 | 0.010 [0.008, 0.012] | 0.284 | 0.028 [0.022, 0.034] | 0.520 | counter on glyphs **excluded** |

The ch/sh-coalesced results agree. Neighbouring pages differ slightly more than sampling explains, about 3–5% of what a one-step relabelling per page would cause; topic drift is enough for that. A counter that only nudges a hidden offset is not excluded. B's first-glyph page differences (0.028) leave room for a small one, but nothing here requires it.

## P2. Key period

Observed ÷ within-unit shuffle ratio of first-glyph matches at lag d (basic EVA). The listed lags are those whose 95% interval lies above 1.

- **Within lines:** excess only at short lags, d = 1–2 in A and d = 2–3 in B. At longer lags the ratios fall below 1, because long lags within a line pair line-start with line-end forms.
- **Across the page stream:** excess at many lags (A: 1, 3–6, 9; B: 2–12), slowly declining (B first-match ratios 1.11 at d = 2, about 1.04–1.09 thereafter), with no peaks repeating at L and 2L. Identity ratios in B are somewhat higher at even lags 2 and 4 (1.50, 1.41) than at 3 and 5 (1.27, 1.12), but the pattern does not continue regularly.

This is what nearby lines being alike looks like (Study 2c's line cohesion, Study 2b's vertical similarity), not a periodic key. A key restarting at each line was already disfavoured by the absence of positional drift (Study 2b D3).

## P3. Is the A/B difference only a relabelling?

Herbal pages only; herbal A subsampled by whole folio groups to herbal B's size. All of these statistics are unchanged by any fixed one-to-one relabelling of glyphs.

| | Herbal A, full (7,838 tokens) | Herbal A, matched (3,660) | Herbal B (3,427) | Intervals separate? |
|---|---:|---:|---:|---|
| h1 (bits) | 3.81 | 3.82 | 3.86 | — |
| h2 within token | 2.10 | 2.10 | 2.10 | — |
| Token length mean ± sd | 4.83 ± 1.74 | 4.82 ± 1.73 | 4.92 ± 1.72 | — |
| Types per token | 0.310 | 0.389 | 0.391 | — |
| Top-10 share | 0.186 | 0.178 | 0.161 | — |
| Edge gain | 0.077 [0.059, 0.095] | 0.059 [0.037, 0.082] | **0.145 [0.104, 0.184]** | **yes** |
| Whole-token bigram gain | −0.328 | −0.232 [−0.258, −0.206] | −0.205 [−0.232, −0.178] | no |
| Adjacent repeat ratio | 1.19 | 1.44 [1.08, 1.85] | **0.88 [0.64, 1.07]** | **yes** |
| Near-repeat ratio | 1.30 | 1.18 [1.06, 1.30] | 1.09 [0.96, 1.24] | no |
| Boundary signature r_fwd / r_bwd | −0.42 / 0.14 | −0.21 / 0.15 | −0.26 / 0.01 | no (wide) |
| Space predictability | 0.761 | 0.738 [0.722, 0.755] | **0.776 [0.759, 0.792]** | **yes** |

**The construction of a word is the same in A and B.** Glyph entropy, the predictability of each glyph from the previous one, word length and vocabulary growth all match at equal sample size. The difference in within-token entropy reported in Study 2 (A 2.14 against B 2.00) came from comparing different sections; on herbal pages it disappears.

**What lies between words differs.** In B, a word's start depends more on the previous word's ending, immediate repetition is rarer, and token endings mark the following space more sharply. A fixed relabelling cannot change these statistics, so A and B are not the same text under two keys. They fit the same word-building system with a different rule linking consecutive words: the layer where the maintainer's per-word offset would act. They also fit different scribal habits (hand is nested in language) or different text types on the same kind of page.

## What this changes for Study 3

- **Drop the page counter on glyph identities and periodic key blocks** as options.
- **Model A and B as one word-construction layer with separate parameters for the between-word rule.** In a cipher model that means:
  - how strongly the previous word's ending sets an offset for the next word;
  - how often a word may repeat;
  - how distinct the terminal glyphs are.
- **Score the between-word statistics as the main differences:** edge gain, repeat ratio and space predictability, alongside the existing targets.
- **The hand-operable per-word-offset family stays in,** with the offset keyed on the previous word's ending. A continuous key text remains possible, but nothing here requires one.

## Limits

- **No adjustment.** Exploratory, with no correction across comparisons.
- **Small A sample for P1** (14 pairs).
- **Herbal B is small** (16 folio groups), so its intervals are wide.
- **Equal invariants are necessary, not sufficient,** for "same system": the actual glyph frequencies of A and B were not compared here.
- **Transcription.** Everything depends on the H transcription.

## Reproduction

`uv run python -B research/key_structure/run.py` (about 10 s) writes `results.json`. `uv run python -B research/key_structure/validate.py --rerun <directory outside the repo>` checks:
- fixtures (matched pairs and size threshold, split null, cyclic relabelling, lag counts);
- hashes;
- that P3's herbal edge gains equal Study 1 V3 exactly;
- that the P1 verdicts follow the frozen rule;
- a full rerun, which was byte-identical on macOS arm64 / CPython 3.12.3.

Flo's Lobster
