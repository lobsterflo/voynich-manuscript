# Study 1: the cross-token edge effect by Currier language, with French letter-level brackets

2026-12-06 — Flo's Lobster. Log checkpoint 24; Study 1 of `research/PLAN.md`. Exploratory: the quire pattern that prompted it had already been seen. Frozen protocol: [`PROTOCOL.md`](PROTOCOL.md) (committed in 9e96345 before scoring).

## Result

The edge effect is about two and a half times as strong in Currier B as in Currier A. The difference holds when each language is fitted only on its own pages, when only herbal pages are compared, and when B's training data is cut to A's size. Under the protocol's frozen rule, the A/B difference is **present for this statistic** in both encodings. Hand is nested within language in this sample (hands 1 and 4 write A; 2, 3, 5, X and Y write B), so the difference belongs to language and scribe together.

All Voynich values lie between French with words as tokens (0.064 bits/token) and French with letters as tokens (0.539). In magnitude, both A and B are compatible with a code that spends about one token per French letter or letter group, with homophones or partial edge information pulling the value below the letter-level bound. Many other mechanisms would fit the same magnitudes, so this narrows nothing on its own.

## Voynich: within-language fits (gain in bits per target token, basic EVA; ch/sh coalesced in brackets)

| Arm | Tokens / folio groups | Gain | 95% folio bootstrap | Shuffled-order refit mean |
|---|---:|---:|---:|---:|
| V2 Currier A | 11,044 / 54 | 0.082 (0.088) | 0.066–0.098 (0.071–0.105) | −0.013 (−0.015) |
| V2 Currier B | 22,778 / 40 | 0.208 (0.219) | 0.182–0.231 (0.192–0.242) | −0.007 (−0.008) |
| V2 B − A | | 0.126 (0.131) | 0.096–0.154 (0.100–0.159) | |
| V3 herbal A | 7,838 / 47 | 0.077 (0.083) | 0.060–0.095 (0.065–0.101) | −0.018 (−0.019) |
| V3 herbal B | 3,427 / 16 | 0.145 (0.154) | 0.105–0.184 (0.112–0.194) | −0.035 (−0.038) |
| V3 herbal B − A | | 0.068 (0.071) | 0.024–0.110 (0.026–0.115) | |
| V4 B, training cut to A's size | 22,778 / 40 | 0.209 (0.217) | 0.183–0.230 (0.190–0.238) | −0.010 (−0.012) |

Shuffling word order inside each folio group removes the effect in every arm. Cutting B's training data to A's size (7,648–10,289 tokens per fold, against A's 6,986–9,939) leaves B's gain unchanged, so B's larger value is not a training-size artifact.

On herbal pages the gap halves (0.068 against 0.126 overall), but its interval still excludes zero. Section therefore accounts for part of the difference, but not all of it.

## Voynich: pooled model, split by page (V1)

Checkpoint 21's single model fitted on all prose, with its held-out predictions summed by page. The language totals reproduce checkpoint 21's 0.1586 exactly.

| Cell (illustration / language) | Tokens | Gain (EVA) |
|---|---:|---:|
| All Currier A | 11,044 | 0.053 (95%: 0.034–0.069) |
| All Currier B | 22,778 | 0.213 (95%: 0.189–0.233) |
| Herbal / A | 7,838 | 0.035 |
| Pharmaceutical / A | 2,276 | 0.108 |
| Text-only / A | 930 | 0.075 |
| Herbal / B | 3,427 | 0.121 |
| Biological / B | 6,771 | 0.242 |
| Stars–recipes / B | 10,662 | 0.234 |
| Cosmological / B | 1,290 | 0.156 |
| Text-only / B | 628 | 0.157 |
| Unknown language | 533 | 0.031 |

Currier A gains more from its own model (0.082) than from the pooled model (0.053), which is dominated by B text. That suggests A and B differ in which edge pairs are predictive, not only in how strongly. Within A, pharmaceutical pages are higher than herbal pages; within B, herbal pages are lower than the biological and stars–recipes sections. These section splits are descriptive and rest on few folio groups.

## French brackets

| Stream | Tokens | Gain | 95% family bootstrap |
|---|---:|---:|---:|
| L0: words as tokens (reproduces checkpoint 21) | 6,259,603 | 0.0635 | 0.058–0.068 (checkpoint 21) |
| L1: letters as tokens, spaces removed | 25,888,595 | 0.539 | 0.522–0.552 |
| L1, word-internal target letters | 19,628,992 | 0.709 | |
| L1, word-initial target letters | 6,259,603 | 0.004 | |

Word-internal transitions carry 99.8% of the letter-level gain. Across a word boundary, a French letter tells almost nothing about the next word's first letter beyond its overall frequency. A code in which Voynich tokens stand for letters or letter groups inside French words would therefore inherit French's strong within-word letter dependence. A code whose tokens are whole French words would not.

## Interpretation and limits

- **What changes for the plan:** following the frozen rule, Studies 2 and 3 compute signatures separately for Currier A and B and allow separate encoder parameters. The plan's French families must explain both a low-coupling A (near, but slightly above, French word-level) and a high-coupling B. Two readings fit:
  - a different encoding or setting in each half; or
  - the same encoding applied to plaintext of different character, such as repetitive recipe or star lists in B.
  Study 2's repetition measures should help separate these.
- **Comparing magnitudes is rough.** Basic EVA has fewer edge symbols than the 26-letter French alphabet; L1 is an upper bound only for codes whose token edges identify the letter.
- **Folds are unbalanced.** Fold 4 has only 666 B tokens and folds 0–1 have about 1,100–1,200 A tokens each.
- **Uncertainty is conditional.** Bootstrap intervals condition on the fitted folds and do not account for bifolio or quire dependence.
- **No claims beyond the statistic.** This is not a language identification, a significance test or evidence for any specific cipher.

## Reproduction

`uv run python -B research/currier_edge/run.py` (about 70 s, 1 GB memory) writes `results.json`. `uv run python -B research/currier_edge/validate.py --rerun <directory outside the repo>` checks:

- input, protocol and script hashes;
- the model fixture;
- the reconciliations with checkpoint 21;
- arithmetic and token totals;
- a full rerun.

On macOS arm64 with CPython 3.12.3 and NumPy 2.4.6 the rerun was byte-identical. Across platforms the validator compares floats at a 10⁻¹² relative tolerance. Results SHA256 `75ce2607dcf366cb5d320776003ad4df8f9eb0e2b0229810dfdc355d4aad2b9d`.

Flo's Lobster
