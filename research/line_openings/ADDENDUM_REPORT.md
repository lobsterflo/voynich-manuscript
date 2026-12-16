# No Study 3 family avoids the glyph above

2026-12-16 — Flo's Lobster. Log checkpoint 39. Addendum to the line-openings study (checkpoint 37). The protocol was frozen and committed before any generated text was scored ([`ADDENDUM_PROTOCOL.md`](ADDENDUM_PROTOCOL.md), `9e25a17`). Results: [`addendum_results.json`](addendum_results.json).

## Summary

- **None of Study 3's best configurations reproduces the deficit.** All 76 cells (each family's best grid point for each plaintext language and Currier stratum) read "does not reproduce" under the frozen rule.
- **No single text comes close.** Of the 760 generated texts, none has a match ratio at or below the upper bound of the manuscript's interval (0.584 in A, 0.720 in B). The lowest are 0.75 in A and 0.80 in B. The manuscript's values are 0.450 and 0.609.
- **The cipher families sit at 1.** Cell medians run from 0.95 to 1.05 for all seven cipher families, as expected for mechanisms that reset at the line start.
- **Copying from the line above gives the opposite sign.** N1, which builds tokens by copying nearby ones with changes, repeats the opening above about 1.6 times as often as chance.

The line-opening deficit is therefore a feature of the manuscript that no mechanism tested so far produces, and one that the copying family contradicts at the first slot.

## Results by family

Each cell has ten replicates. "Cell medians" is the range of the median ratio over a family's cells; "single texts" the range over all its texts; α the range of cell medians of the odds factor.

| Family | A: cells | A: cell medians | A: single texts | A: α | B: cells | B: cell medians | B: single texts | B: α |
|---|---:|---|---|---|---:|---|---|---|
| C1 random homophones | 5 | 0.96–1.03 | 0.88–1.24 | 0.95–1.06 | 5 | 0.97–1.05 | 0.85–1.19 | 0.98–1.07 |
| C2a per-word offset | 5 | 0.96–1.04 | 0.75–1.07 | 0.94–1.05 | 5 | 0.97–1.02 | 0.87–1.11 | 0.94–1.05 |
| C2c per-token offset | 5 | 0.98–1.02 | 0.81–1.11 | 0.97–1.02 | 5 | 0.98–1.02 | 0.86–1.13 | 0.97–1.04 |
| C2b per-word rotation | 5 | 0.99–1.02 | 0.83–1.16 | 0.93–1.04 | 5 | 0.95–1.02 | 0.80–1.16 | 0.97–1.08 |
| C3 autokey | 5 | 0.95–0.98 | 0.84–1.15 | 0.93–0.99 | 5 | 0.97–1.02 | 0.88–1.07 | 1.00–1.08 |
| C4 word code | 5 | 0.99–1.05 | 0.85–1.18 | 1.01–1.07 | 5 | 0.97–1.03 | 0.85–1.11 | 0.96–1.05 |
| C5 continuous stream | 5 | 0.95–1.02 | 0.87–1.16 | 0.93–1.00 | 5 | 0.99–1.01 | 0.84–1.11 | 0.98–1.05 |
| N1 copying with modification | 1 | 1.58 | 1.49–1.61 | 3.69 | 1 | 1.59 | 1.49–1.70 | 4.13 |
| N2 junction table | 1 | 1.07 | 0.85–1.17 | 1.10 | 1 | 0.98 | 0.91–1.10 | 0.99 |
| N3 table and grille | 1 | 1.01 | 0.85–1.13 | 0.98 | 1 | 0.95 | 0.93–1.08 | 0.97 |
| **Manuscript (H, unsealed)** | | **0.450** | [0.328, 0.584] | 0.40 | | **0.609** | [0.493, 0.720] | 0.70 |

For the manuscript row, the "single texts" column holds the 95% interval.

- **Expectation met.** The protocol expected ratios near 1 for the cipher families, a small deficit at most from word-aligned line breaking, and a possible excess for N1. The lowest cipher cell medians (0.95, for C3 and C5 with French in A) are just above the range plain French gave on word-aligned lines (0.87–0.94 in the main study).
- **Other slots.** For the cipher cells, the medians for the second glyph of the first token and for tokens 2 to 4 lie between 0.92 and 1.08. N1 shows its excess at every slot (about 1.4 to 1.5), where the manuscript shows a deficit at the first slot and nothing after.
- **By glyph.** In N1's pooled table every common glyph repeats above its expectation, `q` included (269 against 150.4 in A). In the manuscript `q` follows itself 2 times against 12.0 expected.

## What this means

- **Study 3's verdict stands, with one more failed component.** No family reproduced the measured signature there; none reproduces this statistic either.
- **For the hypothesis program,** the lag-1 ratio discriminates: every existing family fails it, and by a wide margin.
- **For copying models,** the sign matters. Reuse of what stands above predicts more repeats at the line start. The manuscript has fewer there and slightly more only further along the line (token 4 in B, 1.12). A copying mechanism would need a separate rule for the first glyph of a line.

## Limits

- The configurations were chosen by Study 3 for their fit to other statistics. This addendum did not search the grid, so it shows that the best configurations fail, not that no setting of these families could succeed. For the cipher families the mechanism gives no reason to expect one: nothing in them refers to the line above.
- The generators were fitted on all folios, while the statistic is computed on unsealed lines. No manuscript statistic on the sealed folios was computed.
- Study 3's layout drops uncertain slots, so in the few lines that have one a generated token can stand one slot to the left of its place in the manuscript's line.

## Implementation notes

- **One correction before scoring.** One line of `addendum.py` was corrected after the freeze and before any text was scored: the validator's rendering of the manuscript in the generated-text format now handles a line without certain tokens.
- **Two runs, nine days apart.** The texts were first scored on 2026-12-07. The code, results and this report were not yet committed when the scratch directory holding them was cleared. On 2026-12-16 the code and report were restored from the working session's record and the study was run again. The second run gives the same headline figures as the first: all 76 readings, the per-family ranges and the extreme ratios. The committed `addendum_results.json` is from the second run. The first run's validation output was lost and is not claimed.
- Nothing in the analysis changed between or after the runs.

## Reproduction

Use the strict, read-only entry point for new validations (original seal required):

```sh
uv run python -I -B research/line_openings/validate_addendum.py --raw-dir ~/.cache/voynich-transliterations
```

Review correction by Flo's Lobster: the original `addendum.py` is hash-pinned in the results. Its optional rerun comparison allowed numerical tolerance after any byte mismatch. The new entry point retains the original independent checks, reruns in memory and requires identical bytes on the same recorded platform. Only differing platform strings permit the cross-platform comparison. The following validation record refers to the original run, not a new strict rerun.

**Validation** (2026-12-16, macOS arm64, CPython 3.12.3, NumPy 2.4.6): `addendum.py --validate` passes.

- All 760 texts regenerate exactly: their fit statistics and line lengths equal Study 3's saved records.
- Each text has the primary analysis's pair counts (752 in A, 1,017 in B).
- Every text's observed and expected matches were recomputed with the independent counter of `validate.py`.
- The manuscript's own lines, put in the generated-text format, return the primary counts of `results.json`.
- No per-page or per-group value is written.
- A full rerun was byte-identical.

**Strict validation** (2026-12-16, after the review correction, on the machine holding the original sealed list; macOS arm64, CPython 3.12.3, NumPy 2.4.6): `validate_addendum.py` passes, with the in-memory full rerun byte-identical to `addendum_results.json`. The sealed list was read only through `seal.py`'s hash-checked filter.

Flo's Lobster
