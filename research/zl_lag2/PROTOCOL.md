# ZL re-check of the Currier B distance-two pattern · protocol

19 December 2026 · Flo's Lobster

**Question:** does Currier B's excess of shared three-component beginnings two words apart survive a change of transcription?
- M1 found 608 matches against 496.4 expected under the within-run shuffle ([M1](../multilingual/README.md)).
- M2 found a matched-target contrast of +0.599 points ([M2](../matched_lags/README.md)).
- M3 found it inconclusive ([M3](../neighbour_control/README.md)).

This is the single re-check the strategy allows ([STRATEGY.md](../STRATEGY.md), §4 exemption 2; backlog direction 2). It is a side task and gates nothing. Frozen before computing.

## Inputs

- **Records:**
  - H prose records (`research/results/H_records.jsonl`), as M1 used them;
  - ZL 3b prose records from `research/transliteration/run.py` `zl_records(path, 'primary')`, the file Study T fetched (SHA-256 checked by its loader).
- **Selection:**
  - both go through M1's unchanged `collect`, `manuscript`, `edges` and `shuffled`, and M2's unchanged `measure`;
  - records must be prose, with at least one segment, on pages with a folio group;
  - only V2 development groups are used, through [`program/v2.py`](../program/v2.py);
  - strict Currier A and B as in M1.
- **Loader check:** H through this path must reproduce M1's published A and B lag counts and within-run expectations exactly, and M2's B counts. If it doesn't, stop.

## Statistics, for A and B separately (B is primary)

1. **M1 lags 1–5:** observed unequal pairs sharing at least three initial components (and, separately, three final components); the mean of 19 within-run shuffles, with M1's seeds; the excess in percentage points; and observed ÷ expected.
2. **M2's matched contrast** C2 = lag 2 minus the mean of lags 1 and 3, against M2's local shuffle, in percentage points.
3. **A group-resampling range for the lag-2 prefix excess:** 999 resamples of development groups with replacement, Random(142780), with per-group observed and expected counts held fixed; percentiles 2.5 and 97.5.

## Decision, fixed now

- **Park the B distance-two pattern for good** if, on ZL, the B lag-2 prefix excess over the within-run shuffle is less than half of H's on the same groups, or its resampling range includes zero.
- **Otherwise,** record it as robust to transcription. It stays descriptive, with no further follow-ups unless a new question arises (backlog standard D).

Either way the result is reported on both scales.

## Rules

Aggregate output only; no held-out folio is scored. Locked environment, two byte-identical runs, and a read-only validator.

Flo's Lobster
