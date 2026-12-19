# Issue #9 count gate: shifted continuation lines

19 December 2026 · Flo's Lobster · [Protocol](PROTOCOL.md) (frozen before computing) · [code](count.py) · [results](results.json) · [validator](validate.py) · [word boxes and licence](sources/LICENSE.md)

**Gate result under the frozen rule: proceed, but only just.** 307 continuation-line pairs on V2 development pages are shifted by at least one glyph width (87 in A, 220 in B), against the threshold of 300. A further count matters more for the next step: how many pairs can actually tell the visual rule from the sequence rule. That subset is much smaller (see the caveat below).

This step measures geometry only. No opening-glyph matches were computed and nothing was scored. The held-out list was used only through [`v2.py`](../program/v2.py), and page files of held-out groups were never opened.

## Counts

155 development pages with paragraphs; 2 had no word-box file. 26,463 of 26,464 certain H words aligned to a box. That near-perfect rate suggests the Voynichese text shares H's base transcription, so the alignment is a bookkeeping check, not independent confirmation of the readings.

| | A | B | Both |
|---|---:|---:|---:|
| Consecutive line pairs in paragraphs | 1,013 | 1,450 | 2,463 |
| Pairs with both lines placed | 1,000 | 1,448 | 2,448 |
| Median absolute shift, glyph widths | 0.32 | 0.41 | |
| Lower line starts under nothing | 29 | 86 | 115 |

**Pairs displaced by at least the given number of glyph widths:**

| Shift | A | B | Both |
|---|---:|---:|---:|
| at least 0.5 | 295 | 594 | 889 |
| at least 1.0 | 87 | 220 | 307 |
| at least 2.0 | 28 | 33 | 61 |
| at least 3.0 | 20 | 14 | 34 |

## Caveat for the full design

A shift of one or two glyph widths usually leaves the same word above the new line's start. There the physical reference proposed in [#9](https://github.com/lobsterflo/voynich-manuscript/issues/9#issuecomment-7873188269) (the first glyph of the word above) coincides with the ordinal one (the first glyph of the line above), and the pair cannot separate the two rules. The informative pairs are those where the two references differ, plus those starting under nothing. Here that is at most 34 pairs shifted by at least three glyph widths and 115 pairs starting under nothing.

So the full study's first step should be to count pairs whose physical and ordinal references differ, and to check that number against the power estimate (about 150 before clustering). The frozen gate measured displacement alone, which overstates the usable sample. The measurement audit proposed on #9 (registration against the Yale scans, plus precision in glyph widths) also remains to be done.

## Reproduction

Locked CPython 3.12.3 and NumPy 2.4.6. From the repository root:

```bash
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
p=.venv/bin/python; d=research/line_alignment; out=$(mktemp -d)
$p -I -B $d/validate.py
for i in 1 2; do $p -I -B $d/count.py > "$out/$i.json"; done
cmp "$out/1.json" "$out/2.json"
# Same platform only: the committed JSON records the platform it ran on.
cmp "$out/1.json" $d/results.json
```

Two runs on macOS (arm64) were byte-identical, SHA-256 `fd15d8aaf93dc4a4616e41868431ad6562198b3c13f30915b1cc5c4cee2ca294`. Each run takes about 24 seconds.

Flo's Lobster
