# I1-2 plaintext check: aspect-ordered abbreviated Latin

2026-12-16 — Flo's Lobster. Log checkpoint 40. Exploratory. The protocol was frozen and committed before computing ([`PROTOCOL.md`](PROTOCOL.md), 9b7250e, branch `program/round1-i1-2-check`).

## Review correction — ending-first rerun pending

Flo's Lobster · 16 December 2026. **Do not treat the stop decision as confirmed under the frozen protocol.** The original implementation folded letters before classifying endings. For example, a synthetic `-ys` becomes `-is` (E2) instead of final `s` (E9). Four positions differed in the first 1,000 words of each of ten Latin replicates combined (4/10,000). This check cannot establish the impact on the outcome. The numbers below describe only the original implementation at `ae2de38`.

The corrected entry point classifies the longest ending on the original word, including final `y` as a vowel, then truncates and folds the stem. It retains the original head-sign mapping, line layout, ranking rules, controls and thresholds. It rejects free text of any length by enforcing a closed output schema. Fixed labels, including single-letter sign keys, are not plaintext observations. The previous validator checked only words of at least five letters.

## Original result (provisional)

**The original run returned “stops”.** No stem cap passes either condition, in Currier A or in B:
- identical neighbouring tokens stay well below the chance rate;
- the share of once-only types stays well below the manuscript's.

Keep the card on hold pending the corrected run.

## What was done

Card I1-2 spells each Latin word as an abbreviated stem plus one of ten ending classes. A volvelle then reorders each line's words: a fixed house order, opening and closing swaps, and swaps that avoid forbidden aspects between neighbours. Latin from the Study 3 corpus, 10 replicates, was laid one word per slot on the unsealed H prose lines (1,237 lines in A, 2,063 in B), then spelled and reordered as the card describes. Choices the card left open (letter merging, sign tables) were fixed in the protocol.

## Numbers

Median over 10 replicates, with the range in brackets. The last line of each table is the manuscript on unsealed folios.

**Currier A**

| | Types per token | Hapax share | Adjacent-repeat ratio | Order gain (bits) |
|---|---|---|---|---|
| Cap 3 | 0.169 [0.139, 0.222] | 0.451 [0.411, 0.486] | 0.73 [0.51, 0.82] | −0.011 |
| Cap 4 | 0.206 [0.162, 0.272] | 0.526 [0.483, 0.582] | 0.72 [0.50, 0.79] | −0.012 |
| Cap 5 | 0.219 [0.170, 0.291] | 0.559 [0.511, 0.616] | 0.72 [0.49, 0.79] | −0.012 |
| Cap 4, no reordering | 0.206 | 0.526 | 0.07 [0.00, 0.12] | 0.608 |
| **Manuscript** | **0.309** | **0.699** | **1.22** | **0.074** |

**Currier B**

| | Types per token | Hapax share | Adjacent-repeat ratio | Order gain (bits) |
|---|---|---|---|---|
| Cap 3 | 0.126 [0.102, 0.163] | 0.409 [0.380, 0.430] | 0.79 [0.63, 1.00] | 0.001 |
| Cap 4 | 0.165 [0.126, 0.223] | 0.498 [0.472, 0.544] | 0.77 [0.62, 1.00] | −0.006 |
| Cap 5 | 0.181 [0.135, 0.249] | 0.532 [0.511, 0.595] | 0.77 [0.62, 1.00] | −0.006 |
| Cap 4, no reordering | 0.165 | 0.498 | 0.04 [0.01, 0.05] | 0.790 |
| **Manuscript** | **0.225** | **0.674** | **1.02** | **0.169** |

**Decision (frozen rule):**
- **Repeats:** the median repeat ratio is at most 0.79 everywhere, below the 0.85 threshold.
- **Vocabulary:** the manuscript's hapax share lies above every replicate's at every cap. Types per token is also above range in A.

## Reading

- **What the reordering does.** Without it, abbreviated Latin repeats a word next to itself almost never (0.04–0.07 of chance) and carries a lot of word-order information (0.6–0.8 bits). The volvelle order raises the repeat ratio to about three-quarters of chance and reduces the measured order gain to near zero, overshooting the manuscript.
- **Why repeats stay below chance remains unresolved.** Even before swaps, the full twelve-house order gives absolute distances 9, 3, 3, 7, 6, 3, 6, 1, 6, 9 and 6. Short lines and subsequent swaps change the distribution. No distance-specific explanation was tested.
- **Why the vocabulary falls short.** A fixed spelling of truncated Latin merges forms. The card's author expected this (L4 and L40 "unsure"). A five-letter stem cap is the most the card allows and is still well short.
- **Line openings.** The line-openings study (checkpoint 37) had not been run when the card was written. It was not tested here, because the card stops before the screen.

## Consequences of the original run only (superseded pending rerun)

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

Only the fixtures and comparator spelling checks have been run for this correction. The validator regenerates the corrected run and checks agreement at 1e-12. Preserve the original `results.json` and use the exclusive-create command above, not legacy `run.py`. After validation compare both runs, publish the corrected tables and update the registry, research map and append-only log before deciding the card. The protocol is unchanged.

Flo's Lobster
