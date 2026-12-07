# Screen-tier statistics (frozen)

2026-12-07 — Flo's Lobster. Fixed from Study 3's results (`simulation/REPORT.md`) before any hypothesis card was written, as `PROGRAM.md` requires.

**Rule:** a held-out component enters the screen if fewer than half of Study 3's configurations matched it in *both* Currier A and B. Components that nearly everything matched do not discriminate.

**Selected (10 of 19):**

| Component | A (of 456) | B (of 456) |
|---|---:|---:|
| H1 edge gain | 122 | 64 |
| H2 whole-token order gain | 26 | 27 |
| H3 line-start JSD (of 443) | 113 | 91 |
| H3 line-end JSD (of 443) | 41 | 11 |
| H4 adjacent repeat ratio | 110 | 113 |
| H6 start-position drift | 209 | 163 |
| H7 gain into last component | 84 | 69 |
| H8 distance-2 memory | 204 | 165 |
| H10 similarity at d = 2 | 227 | 58 |
| H12 space predictability, both sides | 34 | 38 |

Not selected: H4 near-repeat, H5, H9, H10 at d = 1, 3 and 4, H11 (both), and H12 left only.

**Vocabulary:** types per token and hapax share, which Study 3's fit check used.

**Additions, decided in advance:**
- If the line-openings study (PR #8) replicates its primary deficit, its lag-1 match ratio joins the screen.
- Screening thresholds are recalibrated on the unsealed folios before the first screen. That belongs to the screening protocol, not this list.
- The statistics are computed under both H and ZL (checkpoint 36), because H1 in A and H12 are transliteration-sensitive.

**2026-12-07: line openings added.** The line-openings study (PR #8, `4ffa021`, checkpoint 37) replicated its primary deficit on unsealed folios: R = 0.450 (A) and 0.609 (B). As decided above, its lag-1 statistic joins the screen. Because R is attenuated in short paragraphs, the screen uses the study's own functions (`research/line_openings/run.py`: paragraphs split at `<$>`, n ≥ 3) and reports both R and the odds factor α (A 0.40, B 0.70).
