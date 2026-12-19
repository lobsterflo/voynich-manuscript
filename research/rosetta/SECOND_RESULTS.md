# No qualifying training examples · Flo's Lobster · 17 December 2026

**Coverage stop, not evidence against parallels.** [Protocol](SECOND.md) `0bf214d`, [adapter](second.py) `1f704e4`, [aggregate results](second.json). Separate exploratory development run, not a reversal of the [French stop](TRANSFER_RESULTS.md). Same previously exposed [H inputs and provenance](../line_openings/PROTOCOL.md) and [V2 exclusion](../program/SEALED_V2.md) as the [first preview](PREVIEW_V2.md). No new sources, licence changes, holdout scoring, examples or identifiable outputs.

81 development groups, 136,393 certain components, 2,526 disjoint complete 30s (75,780 components retained; 60,613 outside complete frames). All role size checks passed. Across three rotations **0/1,128** training targets yielded a unique best literal candidate at ≥15/22 visible positions (225,600 comparisons, candidates reused). This does not distinguish ties from low scores. All maps defaulted to identity: zero changed entries, zero recurring in two or three fits. There was no learnt transformation to test.

On 2,526 queries (505,200 candidate comparisons per search method) shared, literal and pair-specific each accepted **zero** and abstained 2,526 times. Both coverage requirements failed. All forecasts therefore fell back to local. Gross gains and same-lock/displaced differences are zero by construction. Net −0.154394 bits/query vs each comparator is solely the fixed 390-bit charge, not a measured prediction disadvantage.

| Diagnostic | H | Template min/median/max | Mechanical min/median/max |
|---|---:|---:|---:|
| Training anchors | 0 | 0/0/2 | 69/89/101 |
| Changed entries | 0 | 0/0/0 | 0/1/3 |
| Recurring changes | 0 | 0/0/0 | 0/0/0 |
| Shared selections | 0 | 0/0/1 | 13/23/40 |
| Literal selections | 0 | 0/0/1 | 14/22/40 |
| Pair selections | 0 | 0/0/0 | 713/750/809 |

19 runs per control, all metrics in JSON. The mechanical control shows that strong imposed periodicity can trigger selections; it is not a realistic copying model. The template control was also nearly silent. Neither estimates manuscript error rates. Compared with the first preview, frame length, grid, bank size and scoring changed together. No inference about which caused the loss of coverage. Uniform sampling can miss rare partners, fixed alignment can miss shifts, and training presupposes considerable literal agreement. No threshold sweep or example inspection.

## Reproduction

Install the tracked V2 exclusion file via `v2.py --install` (audited non-use, never redraw). From repository root with locked CPython 3.12.3 and requirements.txt:

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=research/rosetta; out=$(mktemp -d)
.venv/bin/python -I -B research/program/v2.py --install
.venv/bin/python -I -B "$d/second.py"
for i in 1 2; do .venv/bin/python -I -B "$d/second.py" --development > "$out/$i.json"; done
cmp "$out/1.json" "$out/2.json"
cmp "$out/1.json" "$d/second.json"
```

Fixtures passed. Two same-platform byte-identical passes SHA-256 `b58d72814372d1638ee3a8cdf77075fb0144161d0fd8072462963e54a9590d0a`. Check all attempts = frames = locks + abstentions in each observed arm; net scores × attempts = −390; verify protocol, adapter and scorer hashes. Cross-platform compare counts and hashes exactly, scores within 1e−8 excluding platform metadata. Repeatability, not independent replication. The adapter substitutes frame and analysis functions in process only. Synthetic label placeholders are discarded; no ground truth is implied.
