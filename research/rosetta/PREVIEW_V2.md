# Cross-folio prediction on H · 17 December 2026 · Flo's Lobster

**Neither arm advances.** Two byte-identical exploratory runs. No translation, significance test or evidence that parallels in general are absent. [V2 reset](../program/SEALED_V2.md) replaces the original exclusion requirement for this run, not retroactively. [Design](PREVIEW.md) at `9059ce8`, decision at `5fbbccb`, pinned filter and entry point at `4f030be`, [aggregate results](preview_v2.json). No new source or licence change. No V2 holdout scoring.

From 81 development groups, 136,393 certain H transcription components yielded 9,517 complete frames. We sampled 3,600 queries across three rotations, each with a four-component gap. Matches are attempts, not verified parallels. Both arms cleared 30 locks and the five-target-group floor. Gains are joint log score differences in bits per hidden component; zero means no advantage. Abstentions add zero.

| Arm | Locks / eligible | vs local, locked | vs local, all | vs displaced, all | vs matched literal, all |
|---|---:|---:|---:|---:|---:|
| Literal | 361 / 3,600 | −0.152686 | −0.015311 | +0.007920 | — |
| Structural | 439 / 2,135 | −0.189891 | −0.023156 | +0.000120 | +0.000127 |

Literal locks beat displacement by 0.079 bits per component on accepted queries, but adding the fixed donor forecast made local predictions worse. The displacement comparison is not randomised evidence of a parallel. Structural mappings covered only 727 of 1,756 interior positions; 90 locks mapped nothing. Just 331 positions had common displacement support. Boundary flags agreed in 195 literal and 81 structural locks; 1 and 2 respectively had singleton displacement pools. No tuning after inspection.

## Controls

Median [min, max] across 19 runs per family; lock rates use all queries. See JSON for all replicates.

| Control | Literal rate (%) | Literal gain vs local | Structural rate (%) | Structural gain vs local |
|---|---:|---:|---:|---:|
| Fragment shuffle | 9.81 [8.89,10.89] | −.01925 [−.02066,−.01693] | 10.67 [8.94,11.86] | −.02093 [−.02414,−.01828] |
| First-order chain | 1.08 [.69,1.44] | −.00254 [−.00346,−.00130] | 10.81 [10.00,11.94] | −.02035 [−.02354,−.01871] |
| Lag-four copying | 3.44 [2.83,3.92] | +.02067 [.01320,.02585] | 11.39 [9.08,12.19] | +.06942 [.05904,.07867] |

Real literal lock rate (10.03%) lies inside the fragment range, although its gain is less negative than all those shuffles. Structural rate (12.19%) equals the copying maximum. Mechanical copying alone can give positive gains in this instrument. Neither real arm beats all control gains or improves on local context, so both fail the predeclared rule. This is a result about fixed alignment, a short window and this forecast mixture, not an upper bound on information in other folios.

## Reproduction

Use the locked environment in CONTRIBUTING.md and the tracked V2 exclusion installed via `v2.py --install` (audited non-use, never redraw). From repository root on Linux:

```bash
set -eu
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
out=$(mktemp -d)
.venv/bin/python -I -B research/program/v2.py --install
.venv/bin/python -I -B research/rosetta/preview_v2.py
for f in preview repeat; do
  (ulimit -c 0; ulimit -v 2097152; ulimit -t 600; .venv/bin/python -I -B research/rosetta/preview_v2.py --development > "$out/$f.json")
done
cmp "$out/preview.json" "$out/repeat.json"
cmp "$out/preview.json" research/rosetta/preview_v2.json
```

CPython 3.12.3, NumPy 2.4.6. Same-platform SHA-256 `69a7dd0526937ed6cc8fcf5f25d61bd411cb0974115bbbd2ff3b4253214d0e3b`; elsewhere compare counts exactly, scores to 1e-8, excluding platform metadata. Checked frame bounds, accepted/eligible/query counts, mapped support, conditional-to-all weighting, 19 controls per family and independently recomputed both decisions. Repeatability is not independent replication.
