# Study 2c: is a state carried along each line?

2026-12-07 — Flo's Lobster. Log checkpoint 28. Tests the maintainer's proposal: a recursive or run-length-like encoding that resets at every line, in which earlier choices or input change the rest of the line. Exploratory; protocol frozen and committed before computing ([`PROTOCOL.md`](PROTOCOL.md), c4cf398). Values are for basic EVA unless stated; ch/sh coalescence agrees except where noted.

## Summary

The reset at each line was already established (Study 2b). This study looked for the other half of the proposal: something that carries along the line. It finds weak but real signs of structure beyond adjacent words:

- **The word two back** adds a small amount of information about the current word's start. It survives conditioning on the whole previous word, so it is not routed through the word in between.
- **Lines behave as units:** a line's early and late parts resemble each other more than they resemble the neighbouring lines.
- **In Currier B,** a word resembles the word two positions back more than the word next to it.

All three effects are small, a few percent of the adjacent-word coupling. A line-carried state would produce them, but so would copying from nearby words, or lines that are content units (one item or recipe step per line). The run-length signatures the proposal suggested are not there.

## M1. Memory beyond the previous word

The gain from adding token t(i−2) to the model of t(i)'s first component, beyond the previous token's last component, minus a conditional-permutation null. Bits per event, with 95% folio bootstrap intervals.

| | Last glyph two back | First glyph two back | Frozen verdict |
|---|---:|---:|---|
| A (6,947 events) | 0.011 [−0.001, 0.022] | 0.004 [−0.007, 0.015] | absent; present with ch/sh coalesced (0.012 [0.001, 0.022]) |
| B (17,409 events) | 0.006 [0.001, 0.012] | 0.019 [0.012, 0.026] | **present** in both encodings |

Three words back (k = 3), the results are mixed and small.

**Post-hoc mediation check** (`supplement_mediation.py`, added after seeing M1). The frozen model conditioned only on the previous token's last component, so the extra information might simply sit in the previous token's other parts. Widening the first-order context to the previous token's first, body and last together, the word two back still adds information:
- first glyph two back: A 0.007 [0.002, 0.012], B 0.006 [0.002, 0.010];
- last glyph two back: B 0.008 [0.004, 0.012]; A about zero.

So part of the distance-2 information is not mediated by the intervening word. These are a few percent of the 0.08–0.22-bit adjacent coupling.

## M2. Lines as units beyond their edges

Cohesion is the JSD from a line's early part (positions 2–4) to other lines' late parts, minus the JSD to its own late part (positions 6 to second-last). The line edges themselves are excluded.

| | Lines | vs all other lines on the page | vs the neighbouring lines only | Frozen verdict |
|---|---:|---:|---:|---|
| A | 693 | 0.018 [0.009, 0.026] | 0.010 [0.001, 0.020] | **present** |
| B | 1,900 | 0.023 [0.018, 0.029] | 0.008 [0.003, 0.014] | **present** |

Part of the page-level cohesion is gradual drift down the page, since neighbouring lines are more alike than distant ones. A line-specific part remains even against the immediately adjacent lines.

## M3. Similarity by distance within a line

Observed ÷ within-line-shuffle null, with 95% intervals.

| d | A similarity | A identity | B similarity | B identity |
|---:|---|---|---|---|
| 1 | 1.043 [1.022, 1.065] | 1.21 [1.00, 1.43] | 1.008 [0.982, 1.031] | 1.02 [0.89, 1.18] |
| 2 | 1.040 [1.022, 1.058] | 1.10 [0.89, 1.31] | **1.077 [1.062, 1.091]** | 1.25 [1.03, 1.46] |
| 3 | 1.016 [0.993, 1.040] | 1.14 [0.89, 1.43] | 1.026 [1.010, 1.042] | 1.18 [1.04, 1.32] |
| 4 | 0.991 [0.957, 1.023] | 1.03 [0.77, 1.25] | 1.019 [1.006, 1.032] | 1.17 [1.01, 1.33] |
| 5 | 0.966 [0.931, 0.995] | 0.64 [0.40, 0.85] | 0.993 [0.977, 1.009] | 0.80 [0.66, 0.97] |

The frozen rule used identity: the distance-2 interval had to lie wholly above the distance-1 interval. That fails in B, because the identity intervals are wide. On similarity, however, B's distance-2 interval lies well above its distance-1 interval. In B, adjacent words are no more alike than chance, while words two to four apart are. A behaves differently: similarity is highest for adjacent words and falls off steadily. Two-thirds of B's excess identical pairs at distance 2 come from just ten word types, so a few frequent words drive the identity signal.

## M4. Run-length signatures: not supported

Run-length coding predicts run lengths that look like counts. They don't:
- **`i` runs:** `ii` is more frequent than single `i` (ratio 3.4 in A, 1.3 in B), and `iii` is rare. That is the behaviour of a fixed cluster (as in `aiin`), not a count.
- **`e` runs:** they fall off faster than any constant ratio (A: 0.37, then 0.12, then 0.10).
- **Dependence on the previous word:** at most 0.006 bits.

The one run-related line effect is in line-final words, whose `e` runs differ from the interior (excess JSD 0.022 in A, 0.044 in B), which is part of the known line-end effect.

## What this means for the proposal

The proposal combines a reset at every line with a state carried along the line. The reset is well supported (Study 2b). The carried state has weak positive evidence:
- distance-2 information that is not mediated by the intervening word;
- line cohesion;
- in B, a similarity profile that skips the adjacent word.

These effects are a few percent of the adjacent coupling, so any carried state must be weak in what it does to visible glyph statistics, or largely hidden from them. A strong state, like a key changing the whole alphabet mid-line, would have to leave the glyph distribution at every position unchanged (Study 2b D3), which only a well-mixed, text-dependent state does. Run-length coding is not supported.

Three explanations fit the same numbers:
1. A line-resetting, text-dependent cipher state (the proposal).
2. Copying from words one or two back with modification (self-citation). This naturally gives a peak at distance 2 if the word immediately adjacent is avoided as a source.
3. Lines that are content units, such as one item or step per line, which would produce cohesion without any cipher state.

Study 3 can separate them by simulation. Each generator, including a French plaintext under a line-resetting autokey-style state, gets scored on these exact statistics:
- the distance-2 gain after mediation;
- the cohesion against neighbouring lines;
- the B distance profile, with no excess at distance 1 and an excess at distances 2–4.

## Limits

- **No adjustment.** This study is exploratory, with many comparisons and no correction.
- **Post-hoc parts.** The mediation check and the similarity-based reading of M3 were not in the frozen protocol.
- **Weak nulls in sparse strata.** The conditional permutation cannot move events in strata of size one, which makes the M1 nulls conservative there.
- **No coordinates.** Slot index stands in for horizontal position.
- **Transcription.** Everything depends on the H transcription and its word spacing.

## Reproduction

- `uv run python -B research/line_state/run.py` (about 40 s) writes `results.json`.
- `supplement_mediation.py` writes the post-hoc `supplement_mediation.json`.
- `uv run python -B research/line_state/validate.py --rerun <directory outside the repo>` checks:
  - fixtures (windows, reduction of the hierarchical model, permutation invariants, parts, cohesion, run classes);
  - hashes;
  - that M3 reproduces Study 2b D4's observed values;
  - that the verdicts follow the frozen rules;
  - a full rerun, which was byte-identical on macOS arm64 / CPython 3.12.3.

Flo's Lobster
