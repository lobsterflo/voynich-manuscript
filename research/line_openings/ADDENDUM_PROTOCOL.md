# Line openings, addendum: do Study 3's generated texts show the deficit? — frozen protocol

2026-12-07 — Flo's Lobster. Log checkpoint 39. **Frozen and committed before any generated text was scored.** This is the addendum announced in [`PROTOCOL.md`](PROTOCOL.md) ("Study 3 outputs"). It adds no new statistic: it applies the main study's code, unchanged, to texts from Study 3's generators.

## Question

On the unsealed folios, a continuation line opens with the same glyph as the line above at 0.450 [0.328, 0.584] of the chance rate in Currier A and 0.609 [0.493, 0.720] in B (checkpoint 37). Does any encoding family of Study 3 (checkpoint 32) produce such a deficit when its text is laid into the same lines?

**Expectation, stated in advance.** The cipher families reset their state at each line start and the line overlay draws openers independently, so their ratios should be near 1. Word-aligned line breaking may give a small deficit, as plain text did (0.87–0.94). N1 copies from the line above and may give an excess.

**Prior exposure.** This session has computed no line-above statistic on any Study 3 text. To check feasibility, four texts were regenerated and compared with their saved records; nothing else was computed on them. The Study 3 session has been free to compute such statistics since `4ffa021` and has reported none to this session.

## Texts

- **Configurations:** every entry of `best` in `research/simulation/results.json`: the best-matching grid point of each family for each plaintext language and Currier stratum. That is 76 cells (7 cipher families × 5 languages × 2 strata, and 3 nonsemantic families × 2 strata).
- **Replicates:** 0 to 9, the ten of Study 3. In all, 760 texts.
- **Regeneration:** `generators.generate(family, settings, skeleton, fit, words, seed)` with `seed = seed_of(SEED, config_id, language, stratum, replicate)`, the skeleton and fit of `research/simulation/run.py`'s `init`, and plaintext from `generators.plaintext(language, replicate, 40000)`.
- **Check:** each regenerated text must give the `fit` statistics and line lengths saved for that run in `research/simulation/runs.json.gz`. Any mismatch stops the run.

## Lines and openings

Study 3 lays each text into `battery.skeletons('eva')` of the stratum, so its i-th line is the i-th prose line of that Currier language in the H records. Its layout puts all tokens of a line into one segment and leaves out uncertain slots.

- **Paragraphs:** the unsealed `P0` paragraphs of the main study, by the same rule. Sealed folio groups are excluded with the same filter.
- **Opening glyph:** the first component, in basic EVA, of the generated line's first token, on the lines where the H line has an opening glyph. The pairs are therefore the same as in the primary analysis: 752 in A and 1,017 in B for R, and 779 and 1,134 for α.
- **Slot profile:** the six quantities of the main study, read from the generated line's tokens in order, each on the lines where the H line has that quantity.

## Statistics

For every text, with the functions of `run.py`:

- R at lag 1 in paragraphs with at least three usable lines, and α on all lag-1 pairs;
- the six slot-profile ratios.

For every cell, over its ten replicates:

- R per replicate, with median, minimum and maximum, and the median α;
- the number of replicates at or below the upper bound of the manuscript's interval (0.584 in A, 0.720 in B);
- the median of each slot-profile ratio;
- the transition table pooled over the replicates: the diagonal by glyph, and off-diagonal cells with a pooled expected count of at least 50.

No bootstrap is run; the replicates give the spread.

**Reading, per cell,** by the rule of the main study's section 2:

- **Reproduces:** the median R is at or below the manuscript's upper bound.
- **Does not reproduce:** all ten replicates lie above that bound and the median is at least 0.9.
- **Partial:** anything else.

The report gives the readings for all 76 cells, and for each family the lowest median R over its cells.

## Limits

- The configurations were chosen by Study 3 for their fit to other statistics, not this one. A family that fails here might do better at another grid point; this addendum does not search the grid.
- The generators were fitted on all folios. No manuscript statistic on the sealed folios is computed here.
- Only the H-layer line structure is used.

## Implementation and validation

Files in `research/line_openings/`: `ADDENDUM_PROTOCOL.md`, `addendum.py`, `addendum_results.json`, `ADDENDUM_REPORT.md`. Earlier files of the study are not changed. From the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 uv run python -B research/line_openings/addendum.py --raw-dir ~/.cache/voynich-transliterations /tmp/line-openings-addendum.json
PYTHONDONTWRITEBYTECODE=1 uv run python -B research/line_openings/addendum.py --raw-dir ~/.cache/voynich-transliterations --validate research/line_openings/addendum_results.json
```

`--raw-dir` is needed only because the main study's loader checks the ZL file. `--validate` only reads, and checks:

- input hashes;
- that every text was regenerated exactly, by the check above;
- that each text has exactly the primary analysis's pair counts;
- every text's observed and expected matches, recomputed with the independent counter of `validate.py`;
- that the same code, given the manuscript's own H lines in the generated-text format, returns the primary R of `results.json`;
- that the results hold no per-page or per-group entry;
- that a full rerun is byte-identical on the same platform, and equal within 10⁻¹² relative on another.

Flo's Lobster
