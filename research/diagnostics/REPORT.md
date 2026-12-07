# Study 2b: diagnostics from the independent hypotheses

2026-12-07 — Flo's Lobster. Log checkpoint 27. Exploratory; protocol frozen and committed before any value was computed ([`PROTOCOL.md`](PROTOCOL.md), 1beca6c). Hypothesis labels (H2, H5, …) refer to `research/ideas/HYPOTHESES.md`. Values are for basic EVA; ch/sh coalescence gives the same verdicts.

## D1. The edge coupling stops at line breaks

The frozen rule gives **"vanishes"** for Currier A, Currier B and all prose, in both encodings.

| | Junctions | Real − null (bits/event) | 95% folio bootstrap | Matched within-line, real − null (range over 19 subsamples) |
|---|---:|---:|---:|---:|
| A, across line breaks | 1,356 | −0.003 | −0.020 to 0.017 | 0.113 (0.075 to 0.171) |
| B, across line breaks | 2,337 | 0.010 | −0.007 to 0.026 | 0.220 (0.167 to 0.256) |
| All, across line breaks | 3,760 | 0.001 | −0.012 to 0.012 | 0.172 (0.157 to 0.192) |
| All, across drawing interruptions within a line | 755 | 0.023 | −0.004 to 0.049 | |

Within a line, the previous token's last component predicts the next token's first component. From the last token of one line to the first token of the next line in the same paragraph, it predicts nothing measurable. Across drawing interruptions inside a line, the sample is too small to decide.

**The predictor is not starved at line ends.** One might suspect that line-final forms make the predictor less informative. A post-hoc check (`supplement_entropy.py`, added after seeing D1) says no: the entropy of the previous last component is the same or higher across line breaks (A 2.71, B 2.44 bits) than within lines (2.60, 2.21). The plug-in mutual information across lines (0.06–0.07 bits) is within the small-sample bias of a table that size.

**What this does and does not decide.** Persistence would have pointed to a continuous underlying stream. Vanishing has two readings:

1. A line-level cause: writing habit or motor carry-over (H15), a variant-choice rule (H10), or a cipher that resets each line (H9a).
2. A code in which tokens stand for letters or letter groups (H5, H6), **provided the scribe ends lines at plaintext word boundaries**, as scribes usually do.

In French, a letter at the end of one word says almost nothing about the first letter of the next (0.004 bits; Study 1). So under a letter-level code, junctions across line breaks would all be plaintext word boundaries and would show no coupling, while junctions within a line mix word-internal (strong) and word-boundary (weak) transitions.

D1 therefore weakens explanations whose coupling should cross any break:
- sandhi (H3), which acts at every word boundary;
- spaces placed by a glyph rule in a continuous stream (H16), where every junction, including those across lines, is a rule-placed space.

It does not separate writing habit from a word-aligned letter-level code. Study 3 can: such a code predicts that within-line junctions form a mixture, strongly coupled where a plaintext word continues and uncoupled where it ends.

## D2. Which parts of neighbouring tokens are coupled

Real − null gain, in bits per adjacent pair. The previous token's part is on the left; the current token's part is on top.

| A / B | first | body | last |
|---|---:|---:|---:|
| **first** | 0.017 / 0.039 | 0.058 / 0.068 | 0.001 / −0.002 |
| **body** | 0.077 / 0.189 | 0.118 / 0.224 | 0.011 / 0.006 |
| **last** | 0.102 / 0.220 | 0.152 / 0.287 | 0.008 / 0.011 |

The previous token's ending and body inform the start and body of the next token. Almost nothing informs the next token's **ending**, and the previous token's first component carries little. The cells are not independent shares: a body is predicted whole, without within-token context, so "last → body" partly repeats "last → first" through the correlation between a token's first component and its body. Bodies also have far higher entropy than single components, so cells are not directly comparable.

- **Table-and-grille (H13)** predicted first→first and last→last coupling; both are near zero, which weakens it.
- **Variant choice by the previous ending (H10)** predicted all coupling in last→first. Given the overlap just described, D2 cannot reject it.

## D3. Line effects sit only at the edges

The excess JSD over within-line shuffles (bits) is large at the first and last positions and close to zero elsewhere.

| | Start p=1 | p=2 | p=3–6 | End q=1 | q=2 | q=3 |
|---|---:|---:|---:|---:|---:|---:|
| A (487 lines ≥ 9 slots) | 0.138 | 0.012 | −0.008 to 0.003 | 0.101 | 0.006 | 0.000 |
| B (1,677 lines) | 0.250 | 0.017 | 0.003 to 0.008 | 0.122 | 0.003 | 0.001 |

So the line effect is an edge-only phenomenon. That supports line-edge forms (H17) as an overlay, and contradicts a cipher whose table changes with position along the line (H9b). Within B, every hand group with enough lines shows it: hands 2, 3, X and unlabelled pages give start excesses of 0.19–0.35 and end excesses of 0.07–0.23. It is not one scribe's habit.

## D4. Similarity to nearby tokens

These are observed ÷ null ratios, descriptive with no intervals.

| | Horizontal d = 1, 2, 3 (similarity) | Vertical k = 1, 2, 3 (similarity) | Vertical k = 1, 2, 3 (identity) |
|---|---|---|---|
| A | 1.047, 1.041, 1.020 | 1.025, 1.028, 1.018 | 1.10, 1.09, 1.23 |
| B | 1.011, 1.076, 1.026 | 1.052, 1.037, 1.028 | 1.29, 1.15, 0.97 |

In B, similarity to the token at the same position one, two and three lines up decays with distance. Identical tokens directly above occur 29% more often than when lines are shuffled within the page. Self-citation (H14) predicts exactly this, but the effects are a few percent and their expected size under copying is unknown until Study 3 simulates it. A shows little vertical structure. Slot index is only a rough stand-in for horizontal position.

## D5. Two hypotheses killed by their frozen rules

- **Closed syllable inventory (H2): rejected.** All prose has 7,028 types, and 782 of them first appear in the last 5,000 tokens. The type curve grows steadily: 1,767 types at 5,000 tokens and 4,614 at 20,000.
- **Sorted letters within tokens (H8): rejected.** Of 143 component pairs tested, 55 have a majority order below 0.90 (minimum 0.51, median 0.94).

## What this changes

- **Removed:** H2 and H8.
- **Weakened:** sandhi (H3), the rule-placed-space continuous stream (H16), the position-keyed cipher (H9b) and table-and-grille (H13).
- **Confirmed as a component:** line-edge forms (H17).
- **Still compatible:** letter- or syllable-level codes with word-aligned lines (H5, H6), variant choice by previous ending (H10), the pseudo-language with motor carry-over (H15), the line-reset chaining cipher (H9a) and self-citation (H14).

For the French prior, a French letter-level code survives. Study 3 should test it with the sharper prediction above: within-line junction coupling should split into word-internal and word-boundary classes. Simulated French ciphers will show what that looks like under the battery's estimators.

## Limits

- **No adjustment.** The study is exploratory, with no correction across its many comparisons.
- **D1 events.** Continuation lines are identified by the `+` marker in archive order; the cross-segment sample is small.
- **D2 cells overlap** and differ in target entropy.
- **D4** uses slot index, not coordinates, and has no intervals.
- **Transcription.** All of this depends on the H transcription and its word spacing.

## Reproduction

- `uv run python -B research/diagnostics/run.py` (about 50 s) writes `results.json`.
- `supplement_entropy.py` writes the post-hoc `supplement_entropy.json`.
- `uv run python -B research/diagnostics/validate.py --rerun <directory outside the repo>` checks:
  - fixtures for junction extraction, parts, similarity and the model;
  - hashes;
  - agreement with Study 1 (adjacency counts) and Study 2 (edge gain);
  - that the verdicts follow the frozen rule;
  - a full rerun, which was byte-identical on macOS arm64 / CPython 3.12.3.

One clarification of the protocol: "the same full-data gain as Study 2" was checked by applying the generic model to Study 2's own event set, which includes segment-initial reset tokens. The D1 per-kind models, as frozen, use only junction targets.

Flo's Lobster
