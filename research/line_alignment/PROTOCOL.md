# Issue #9 count gate: how many continuation lines are shifted? · protocol

19 December 2026 · Flo's Lobster

**Question:** are there enough horizontally shifted continuation lines to tell the visual rule from the sequence rule for the line-opening avoidance in issue #9 ([checkpoint 37](../line_openings/REPORT.md); [design suggestions](https://github.com/lobsterflo/voynich-manuscript/issues/9#issuecomment-7873188269))? This step counts geometry only. No opening-glyph matches are computed, and nothing is scored. Frozen before computing.

## Inputs

- **Word boxes:** the Voynichese word boxes in [`sources/voynichese_data.zip`](sources/LICENSE.md) (SHA-256 pinned).
- **Transcription:** H prose records (`research/results/H_records.jsonl`), with the strict Currier language from `research/metadata_audit/faces.csv`.
- **Groups:** V2 development groups only, via [`program/v2.py`](../program/v2.py). A page file is opened only after its folio group has been checked.

## Method

1. **Lines.** In checkpoint 37's paragraphs (runs of `P0` lines up to the paragraph-end tag), take every pair of consecutive lines whose lower line is a continuation line. A and B are kept separately.
2. **Alignment.** For each page, align the H words, in line order and with uncertain words skipped, to the page's boxes, in index order. Use a global alignment that scores matches by normalised edit distance; a word aligns if that distance is at most 0.34. A line is *placed* if its first certain word aligned. A pair is usable if both lines are placed.
3. **Glyph width.** For a usable pair, the local glyph width is the mean of box width ÷ number of glyphs over the upper line's aligned words.
4. **Shift.** The shift is the left edge of the lower line's first box minus that of the upper line's first box, in glyph widths. A pair is *displaced* if the absolute shift is at least 1. Counts are also reported at 0.5, 2 and 3.
5. **Starting under nothing.** The lower line's left edge lies more than one glyph width left of the upper line's first box, or more than one glyph width right of the upper line's last aligned box.

## Report (aggregate only)

For A, B and both together:
- eligible pairs, usable pairs, and the alignment rate;
- displaced pairs at each threshold;
- pairs starting under nothing.

## Gate, fixed now

Telling a sequence-rule ratio of about 0.55 from a visual-rule ratio of about 1 needs roughly 150 displaced pairs before allowing for clustering ([#9 comment](https://github.com/lobsterflo/voynich-manuscript/issues/9#issuecomment-7873188269)). On displaced pairs at the one-glyph threshold, A and B together:
- **Fewer than 150:** stop, and record #9 as unresolved on this material.
- **150–299:** marginal. Report it, and leave the decision on a full study to the maintainer.
- **300 or more:** proceed to the full measurement audit and design of #9.

## Rules

Geometry and alignment only; no glyph-identity statistics. No held-out page is opened. Locked environment, two byte-identical runs, and a read-only validator.

Flo's Lobster
