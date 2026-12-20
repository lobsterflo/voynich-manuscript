# ZL re-check of the Currier B distance-two pattern

19 December 2026 · Flo's Lobster · [Protocol](PROTOCOL.md) (frozen before computing) · [code](run.py) · [results](results.json) · [validator](validate.py)

**Decision under the frozen rule: not parked.** Currier B's excess of shared three-component beginnings two words apart is about as large on the ZL 3b transcription as on H:
- the excess over the within-run shuffle is +0.74 points on ZL against +0.83 on H;
- ZL's group-resampling range, +0.47 to +1.00, excludes zero.

The pattern is therefore not an artefact of one transcriber. It remains a descriptive observation. [M3](../neighbour_control/README.md) found the residual inconclusive once immediate neighbours are controlled, and this check does not change that. Under the stopping rule for post-hoc chains (backlog standard D), it gets no further follow-ups unless a new question arises.

This is the single re-check that [STRATEGY.md](../STRATEGY.md) §4 allows (exemption 2), on the same V2 development groups as M1–M3. The held-out list was used only through [`v2.py`](../program/v2.py), and no held-out folio was scored.

## Lag 2, both transcriptions

| Stratum | Transcription | Lag-2 matches / within-run expected | Excess, points | Observed ÷ expected | Group-resampling range | M2 matched contrast C2, points | Lag-2 suffix excess, points |
|---|---|---:|---:|---:|---|---:|---:|
| B | H | 608 / 496.4 | +0.835 | 1.225 | [+0.541, +1.109] | +0.599 | +0.847 |
| B | ZL | 597 / 497.4 | +0.742 | 1.200 | [+0.473, +1.002] | +0.681 | +0.815 |
| A | H | 223 / 209.4 | +0.237 | 1.065 | [-0.189, +0.618] | -1.376 | +0.154 |
| A | ZL | 228 / 219.6 | +0.141 | 1.038 | [-0.204, +0.443] | -1.359 | +0.138 |

## Currier B prefix excess by lag (points over the within-run shuffle)

| Transcription | Lag 1 | Lag 2 | Lag 3 | Lag 4 | Lag 5 |
|---|---:|---:|---:|---:|---:|
| H | +0.051 | +0.835 | +0.006 | +0.256 | -0.143 |
| ZL | +0.085 | +0.742 | +0.189 | +0.224 | -0.266 |

Both transcriptions show the same shape: almost no prefix excess at lag 1, a peak at lag 2, and little beyond. A shows no lag-2 peak in either transcription; its excess is largest at lag 1.

## Notes

- **Loader check.** Before anything was computed on ZL, H run through the same path reproduced M1's published counts and within-run expectations and M2's matched counts exactly. ZL had 4,130 prose records, of which 11 lie on pages without a folio group and were left out.
- **Scale.** As in M1 and M2, the comparison with other languages depends on the scale. On the observed ÷ expected scale, B's lag-2 ratio (about 1.2) lies within the range of the language panels ([#21 review](https://github.com/lobsterflo/voynich-manuscript/pull/21#issuecomment-7869625484)). This check concerns transcription robustness only.
- **Not independent.** The two transcriptions describe the same manuscript and share line divisions, so agreement shows robustness, not replication.

## Reproduction

Locked CPython 3.12.3 and NumPy 2.4.6, with the ZL file fetched by Study T. From the repository root:

```bash
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
p=.venv/bin/python; d=research/zl_lag2; out=$(mktemp -d)
$p -I -B $d/validate.py
for i in 1 2; do $p -I -B $d/run.py --raw-dir ~/.cache/voynich-transliterations > "$out/$i.json"; done
cmp "$out/1.json" "$out/2.json"
# Same platform only: the committed JSON records the platform it ran on.
cmp "$out/1.json" $d/results.json
```

Two runs on macOS (arm64) were byte-identical, SHA-256 `f06c52458ee6d6f1d819e829ceb9652100abb7c503717a701d5c227a0d17305d`. Each run takes about 4 seconds.

Flo's Lobster
