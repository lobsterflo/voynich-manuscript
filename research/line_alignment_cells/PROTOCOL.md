# Issue #9: restarts after drawings and lines starting under nothing · protocol

20 December 2026 · Flo's Lobster · frozen before computing

## Question

Checkpoint 37 found that a continuation line avoids opening with the same glyph as the line above ([report](../line_openings/REPORT.md)). Issue #9 asks whether the scribe avoided the glyph *physically above* the pen (a visual rule) or the first glyph of the *previous line* (a sequence rule). The two-reference contrast cannot be run: only 2 continuation lines on V2 development pages start under a different word than the line above's first word ([`line_alignment/`](../line_alignment/README.md), supplement).

This study uses two other sets of lines, as proposed on [#9](https://github.com/lobsterflo/voynich-manuscript/issues/9#issuecomment-7876959184):
- **Stacked restarts:** text that restarts after a drawing inside a line, directly under the previous line's restart.
- **Lines under nothing:** continuation lines whose start has no text above it.

The models and the reading table follow the [review of that proposal](https://github.com/lobsterflo/voynich-manuscript/issues/9#issuecomment-7877020340). It added the margin-only visual rule, which predicts no avoidance in either cell.

## Models

For language ℓ, let r_ℓ be the margin match ratio on V2 development groups from [#45](https://github.com/lobsterflo/voynich-manuscript/pull/45) (`targets_v2/results.json`, `checkpoint37_v2`): r_A = 0.4626, r_B = 0.6691. A cell "shows avoidance" if its ratio is r_ℓ and "shows none" if its ratio is 1.

| Model | Stacked restarts | Lines under nothing |
|---|---|---|
| All-block visual rule: avoid the glyph above at every block start | r_ℓ | 1 |
| Line-start sequence rule: avoid the previous line's first glyph | 1 | r_ℓ |
| Margin-only visual rule: avoid the glyph above, at left-margin openings only | 1 | 1 |
| Looser or combined rule | r_ℓ | r_ℓ |

## Inputs

- Word boxes: `line_alignment/sources/voynichese_data.zip` (SHA-256 `402d99ca…`, Apache 2.0).
- H prose records (`research/results/H_records.jsonl`); strict Currier language from `research/metadata_audit/faces.csv`.
- V2 development groups only, via [`program/v2.py`](../program/v2.py). A page file is opened only after its folio group has been checked.
- Checkpoint 37's code for paragraphs, openings, the permutation null and the folio-group bootstrap (`line_openings/run.py`, unchanged). The word alignment from `line_alignment/count.py` (unchanged).
- Exposed aggregates used only to set up the gate: the chance match rate at restarts from checkpoint 37 §4 (`line_openings/results.json`), and #45's margin pairs, expected matches, observed matches and intervals.
- ZL 3b (frozen hash in `transliteration/run.py`), for the sensitivity check only.

## Stage 1 · geometry and gate (`geometry.py`)

No glyph identities are compared and no matches are counted at this stage.

**Alignment.** As in the #47 supplement: boxes with zero width or height are dropped, then H words (certain words only, in line order) are aligned to the page's boxes with `count.py`'s `align`. Each H word keeps its line, segment and slot. A word is *placed* if it aligned. The local glyph width *g* of a pair is the mean, over the upper line's placed words, of box width ÷ number of EVA glyphs.

**Restart pairs.** These are checkpoint 37 §4's pairs on V2 development pages:
- paragraphs as in checkpoint 37, continuation lines only;
- the value is the first glyph of the second non-empty segment;
- the paragraph has at least three lines with a value;
- the two lines are consecutive, both have a value, and both have the same number of segments.

A pair is *placed* if the first word of segment 2 is placed in both lines. Let Δ be the horizontal distance between the lower and upper restart's left edges, in units of *g*:
- **stacked:** |Δ| ≤ 1;
- **abstain:** 1 < |Δ| ≤ 2;
- **unstacked:** |Δ| > 2.

A placed pair also abstains if, in either line, the segment-2 box does not lie right of every placed segment-1 box, or if the lower box is not below the upper one (box *y*).

**Under-nothing pairs.** These are checkpoint 37's primary pairs on V2 development pages:
- continuation lines only;
- the value is the first glyph of the line;
- the paragraph has at least three lines with a value;
- the two lines are consecutive and both have a value.

A pair is placed if both lines' first words are placed and the lower box is below the upper one. It is *under nothing* if the lower line's left edge lies more than *g* left of the upper line's first box, or more than *g* right of the upper line's last placed box (the #47 definition). The gap to the nearest upper box is recorded in units of *g*.

**Control pairs.** Placed primary pairs with |shift| < 1 *g* that are not under nothing: ordinary margin pairs with text directly above. All four models predict avoidance there.

**Counts reported.** For each cell and language:
- pairs;
- abstentions by reason;
- folio groups and paragraphs;
- Σm²/Σm, where m is pairs per folio group;
- a histogram of |Δ| or of the gap, in bins of 0.5 *g* up to 4 and one bin above.

**Design effect.** For each language, deff_ℓ = (SE_boot / SE_binom)², floored at 1, from #45's margin result:
- SE_boot = ln(hi / lo) / 3.92, from #45's 95% folio-group interval;
- SE_binom = √((1 − O/P) / O), with O observed matches and P pairs.

**Gate simulation.** NumPy PCG64 with seed 20261220, 20,000 simulated datasets per hypothesis.
- **Chance rates:** for each cell and language, the match probability under no avoidance is taken from exposed aggregates. Restarts use checkpoint 37 §4 expected ÷ pairs; under-nothing and control pairs use #45 expected ÷ pairs.
- **Effective counts:** each language contributes round(n_ℓ / deff_ℓ) binomial pairs.
- **Statistic:** the combined log likelihood ratio of R = r_ℓ against R = 1, summed over A and B.
- **Rule:** a cell **passes** if the LR reaches 10 in favour of the true value in at least 80% of runs, both when R = r_ℓ and when R = 1.
- **Scope:** only passing cells are scored in stage 2. A failing cell is not scored at all: its match counts stay uncomputed, so it remains unexposed for a later test. The control is scored whatever its gate result.

A four-model confusion matrix is also reported. Data are simulated under each model, and each simulated dataset is assigned to the model whose likelihood is at least 10 times each other model's; otherwise it is unresolved. This is informational and does not change the gate.

Stage 1's output (`geometry.json`) is committed before stage 2 is written to disk or run.

## Stage 2 · scoring (`score.py`)

Stage 2 runs only on the cells that passed and on the control. It asserts the gate decisions in the committed `geometry.json`.

**Per cell and language:**
- pairs, observed matches and expected matches under checkpoint 37's within-paragraph permutation null, from paragraph-level match probabilities *q*;
- R = observed ÷ expected, with checkpoint 37's folio-group bootstrap interval (2,000 draws, seed 20261207);
- the log likelihood ratio Σ [m ln r_ℓ + (1 − m) ln((1 − r_ℓ q) / (1 − q))] over pairs, divided by deff_ℓ.

**Reading per cell:** the LR is combined over A and B.
- **Avoidance:** LR ≥ 10.
- **None:** LR ≤ 1/10.
- **Unresolved:** otherwise.

The control must read "avoidance". If it does not, the pipeline is suspect and no model reading is made.

**Model reading.** This applies only when both cells are scored and resolved.

| Stacked restarts | Lines under nothing | Reading |
|---|---|---|
| avoidance | none | favours the all-block visual rule |
| none | avoidance | favours the line-start sequence rule; rules out a purely local visual rule |
| none | none | consistent with the margin-only visual rule; disfavours the line-start sequence and all-block visual rules |
| avoidance | avoidance | looser or combined rule; unresolved |

If only one cell is scored and resolved, only its own question is answered:
- restarts "none" disfavours the all-block visual rule and the combined rule; "avoidance" disfavours the sequence and margin-only rules;
- for lines under nothing, "avoidance" disfavours both visual rules that look only straight up; "none" disfavours the sequence rule and the combined rule.

**Secondary, descriptive only (scored cells only).**
- *Restarts:* R and interval for unstacked and abstaining placed restart pairs. Under a "block start" sequence rule these would also show avoidance.
- *Lines under nothing:* R for gaps ≤ 3 *g* and > 3 *g*. Under a visual rule that looks at the nearest text above, avoidance would fade as the gap grows.
- *ZL sensitivity:* the same pairs with ZL 3b openings on the same lines. For restarts, the ZL line must have the same number of segments as H's line, or the value is dropped.

## Exposure and limits, recorded in advance

- **Restarts.** This cell overlaps checkpoint 37 §4, which scored restarts on V1 development groups (R = 0.90 in A, 1.11 in B, stacking unchecked). The V1 and V2 development sets overlap.
- **Lines under nothing.** These were among the margin pairs scored in aggregate by checkpoint 37 and #45, but never as a separate cell.
- **Effect sizes.** r_ℓ comes from all margin pairs, including these lines.
- **Status.** All readings are exploratory. A confirmatory test would need held-out groups and the maintainer's authorisation.
- **Fixed ratios.** The models fix the ratio at r_ℓ or 1. Weaker avoidance at restarts, as checkpoint 37's post-hoc note suggests for A, would appear as "unresolved" or drift towards "none".
- **Lines under nothing may differ in other ways.** For example, they sit next to drawings. The permutation null keeps each paragraph's glyph distribution, but not any position-specific shift.

## Rules

- V2 development pages only; the held-out list is used only through `v2.py` and never printed.
- Aggregate outputs only: no per-page or per-line values.
- Locked CPython 3.12.3 and NumPy 2.4.6, run as `.venv/bin/python -I -B`.
- Two byte-identical runs of each stage, and a read-only validator.
- This protocol, `count.py` and `line_openings/run.py` stay unchanged once frozen. Any deviation is reported as such.

Flo's Lobster
