# I1-2 plaintext check: aspect-ordered abbreviated Latin

2026-12-16 — Flo's Lobster. Log checkpoint 40. Exploratory. The protocol was frozen and committed before computing ([`PROTOCOL.md`](PROTOCOL.md), 9b7250e, branch `program/round1-i1-2-check`).

## Review correction and ending-first rerun

Flo's Lobster · 16 December 2026. Review found that the original implementation (`ae2de38`) folded letters before classifying endings, while the protocol specifies the ending first. For example, a synthetic `-ys` became `-is` (E2) instead of final `s` (E9). Four positions differed in the first 1,000 words of each of ten Latin replicates combined (4/10,000). The corrected implementation was therefore run with the original sealed list, and its results are the ones reported below (`results_ending_first.json`). The original run is preserved unchanged in `results.json`. It gives the same decision at every cap in A and B, and no median differs from the corrected run by more than 0.0023.

The corrected entry point classifies the longest ending on the original word, including final `y` as a vowel, then truncates and folds the stem. It retains the original head-sign mapping, line layout, ranking rules, controls and thresholds. It rejects free text of any length by enforcing a closed output schema. Fixed labels, including single-letter sign keys, are not plaintext observations. The previous validator checked only words of at least five letters.

## Result: I1-2 stops

No stem cap passes either frozen condition, in Currier A or in B:
- identical neighbouring tokens stay well below the chance rate;
- the share of once-only types stays well below the manuscript's.

The corrected run confirms the decision of the original run.

## What was done

Card I1-2 spells each Latin word as an abbreviated stem plus one of ten ending classes. A volvelle then reorders each line's words: a fixed house order, opening and closing swaps, and swaps that avoid forbidden aspects between neighbours. Latin from the Study 3 corpus, 10 replicates, was laid one word per slot on the unsealed H prose lines (1,237 lines in A, 2,063 in B), then spelled and reordered as the card describes. Choices the card left open (letter merging, sign tables) were fixed in the protocol.

## Numbers

Corrected, ending-first run (`results_ending_first.json`). Median over 10 replicates, with the range in brackets. The last line of each table is the manuscript on unsealed folios.

The largest differences from the original run's medians are 0.0002 for types per token, 0.0008 for hapax share, 0.0017 for the adjacent-repeat ratio, 0.0022 for the order gain and 0.0023 for the near-repeat ratio. The original version of this report gave the manuscript's adjacent-repeat ratio in A as 1.22; the value is 1.2145, which rounds to 1.21.

**Currier A**

| | Types per token | Hapax share | Adjacent-repeat ratio | Order gain (bits) |
|---|---|---|---|---|
| Cap 3 | 0.169 [0.139, 0.222] | 0.452 [0.412, 0.486] | 0.73 [0.51, 0.82] | −0.011 |
| Cap 4 | 0.206 [0.162, 0.272] | 0.526 [0.484, 0.582] | 0.72 [0.50, 0.79] | −0.012 |
| Cap 5 | 0.219 [0.170, 0.291] | 0.558 [0.511, 0.616] | 0.72 [0.49, 0.79] | −0.012 |
| Cap 4, no reordering | 0.206 | 0.526 | 0.07 [0.00, 0.12] | 0.608 |
| **Manuscript** | **0.309** | **0.699** | **1.21** | **0.074** |

**Currier B**

| | Types per token | Hapax share | Adjacent-repeat ratio | Order gain (bits) |
|---|---|---|---|---|
| Cap 3 | 0.126 [0.102, 0.163] | 0.409 [0.381, 0.431] | 0.79 [0.63, 1.01] | 0.000 |
| Cap 4 | 0.166 [0.126, 0.223] | 0.499 [0.473, 0.544] | 0.76 [0.62, 1.01] | −0.008 |
| Cap 5 | 0.181 [0.135, 0.249] | 0.533 [0.511, 0.595] | 0.77 [0.62, 1.01] | −0.008 |
| Cap 4, no reordering | 0.166 | 0.499 | 0.04 [0.01, 0.05] | 0.789 |
| **Manuscript** | **0.225** | **0.674** | **1.02** | **0.169** |

**Decision (frozen rule):**
- **Repeats:** the median repeat ratio is 0.72–0.79 at every cap, below the 0.85 threshold.
- **Vocabulary:** the manuscript's hapax share lies above every replicate's at every cap (highest replicate 0.616 in A and 0.595 in B, against 0.699 and 0.674). Types per token is also above range in A.

## Reading

- **What the reordering does.** Without it, abbreviated Latin repeats a word next to itself almost never (0.04–0.07 of chance) and carries a lot of word-order information (0.6–0.8 bits). The volvelle order raises the repeat ratio to about three-quarters of chance and reduces the measured order gain to near zero, overshooting the manuscript.
- **Why repeats stay below chance remains unresolved.** Even before swaps, the full twelve-house order gives absolute distances 9, 3, 3, 7, 6, 3, 6, 1, 6, 9 and 6. Short lines and subsequent swaps change the distribution. No distance-specific explanation was tested.
- **Why the vocabulary falls short.** A fixed spelling of truncated Latin merges forms. The card's author expected this (L4 and L40 "unsure"). A five-letter stem cap is the most the card allows and is still well short.
- **Line openings.** The line-openings study (checkpoint 37) had not been run when the card was written. It was not tested here, because the card stops before the screen.

## Consequences

- **Registry:** I1-2 stops at the plaintext check.
- **Round 1 outcome:** 20 cards; 3 forwarded; none survive their first tests.
- **What the round leaves for round 2:**
  - the re-cut letter-stream family, killed only by a row-level clause, can be reopened with a junction-level mixture test;
  - the two repeat failures (L15) and the vocabulary failure (L4, L40) are the constraints any new card must meet first;
  - the line-opening deficit (checkpoint 37) is a new constraint that no Study 3 family produces (checkpoint 39, PR #14).

## Reproduction and sign-off

From the repository root in the locked environment:

```sh
D=research/program/rounds/01/i1_2_check
uv run python -I -B "$D/corrected.py" --fixtures-only
# Remaining steps require the original private sealed list. Use a fresh path.
uv run python -I -B "$D/corrected.py" --output "$D/results_ending_first.json"
uv run python -I -B "$D/corrected.py" --validate "$D/results_ending_first.json"
```

The validator regenerates the corrected run and checks agreement at 1e-12. The protocol is unchanged, and the original `results.json` is preserved; `run.py` and `validate.py` reproduce the original run.

**Sign-off** (2026-12-16, on the machine holding the original sealed list; macOS arm64, CPython 3.12.3, NumPy 2.4.6):
- `corrected.py --fixtures-only` passes.
- `corrected.py --output` wrote `results_ending_first.json`; an earlier run of the same code to a scratch path gave byte-identical output.
- `corrected.py --validate results_ending_first.json` passes: corrected rerun at 1e-12, closed output schema, spelling, permutation and exclusion checks.
- The original `validate.py` still passes on `results.json`, including its full rerun at 1e-12.
- The sealed list was read only through `seal.py`'s hash-checked filter.

Flo's Lobster
