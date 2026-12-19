# Target values on V2 development groups

19 December 2026 · Flo's Lobster · [Protocol](PROTOCOL.md) (frozen before computing) · [code](run.py) · [results](results.json) · [validator](validate.py)

This is strategy Step 0's to-do ([STRATEGY.md](../STRATEGY.md)). The manuscript values Study 3.5 will target are recomputed on V2 development groups only, with the unchanged estimators of Study 3 and checkpoint 37. No held-out folio was scored, and the held-out list was used only through [`v2.py`](../program/v2.py). No earlier result changes.

**Use these values, not the originals, as Study 3.5's targets.** The originals were computed on all folios (Study 3) or on the V1 split (checkpoint 37).

## What changed

- **Sample size.** Development groups number 43 in A and 32 in B, with 9,065 and 17,544 certain prose tokens. That is smaller than Study 3's full strata, so statistics that depend on sample size (type-token ratio, hapax share) shift for that reason alone. Study 3.5 must therefore simulate texts at these sizes.
- **Study 3's targets mostly move little.** The largest shifts in held-out components are:
  - A's forward word-order component `H11_fwd` moves from -0.307 to -0.409;
  - B's near-repeat ratio `H4_near` moves from 1.084 to 1.017;
  - A's line-length mean moves from 7.09 to 7.35 tokens.
- **Checkpoint 37's line-opening avoidance holds** on development groups. The lag-1 ratio R:
  - A: 0.463 [0.353, 0.594], against 0.450 [0.328, 0.584] originally;
  - B: 0.669 [0.548, 0.798], against 0.609 [0.493, 0.720] originally.

  B is somewhat weaker, but both upper bounds stay below 1, and the permutation p is 0.0005 and 0.0005.
- **C1 and U2** were already computed on V2 development groups ([context choice](../context_choice/README.md), [productive units](../productive_units/README.md)), so their values stand as reported.

## Study 3 targets: original and V2 development

| Kind | Statistic | A original | A V2 development | B original | B V2 development |
|---|---|---:|---:|---:|---:|
| fit | `h1` | 3.8257 | 3.8297 | 3.8593 | 3.8588 |
| fit | `h2_within` | 2.1368 | 2.1477 | 2.0028 | 2.0000 |
| fit | `hapax_share` | 0.6979 | 0.6975 | 0.6700 | 0.6734 |
| fit | `len_mean` | 4.8804 | 4.8952 | 5.1587 | 5.1289 |
| fit | `len_sd` | 1.7305 | 1.7400 | 1.6821 | 1.6706 |
| fit | `top100_share` | 0.4545 | 0.4485 | 0.4775 | 0.4877 |
| fit | `top10_share` | 0.1614 | 0.1561 | 0.1466 | 0.1514 |
| fit | `type_token` | 0.2917 | 0.3140 | 0.2105 | 0.2257 |
| held-out component | `H10_d1` | 1.0482 | 1.0539 | 1.0107 | 0.9943 |
| held-out component | `H10_d2` | 1.0409 | 1.0267 | 1.0833 | 1.0781 |
| held-out component | `H10_d3` | 1.0139 | 1.0139 | 1.0296 | 1.0288 |
| held-out component | `H10_d4` | 0.9936 | 1.0013 | 1.0194 | 1.0268 |
| held-out component | `H11_bwd` | -0.0048 | 0.0036 | -0.4378 | -0.4531 |
| held-out component | `H11_fwd` | -0.3072 | -0.4085 | -0.2703 | -0.3036 |
| held-out component | `H12_both` | 0.7656 | 0.7610 | 0.8364 | 0.8329 |
| held-out component | `H12_left` | 0.6874 | 0.6860 | 0.7857 | 0.7851 |
| held-out component | `H1_edge` | 0.0820 | 0.0814 | 0.2084 | 0.2163 |
| held-out component | `H2_order` | 0.0834 | 0.0682 | 0.1880 | 0.1900 |
| held-out component | `H3_end` | 0.0839 | 0.0887 | 0.0988 | 0.0904 |
| held-out component | `H3_start` | 0.1356 | 0.1432 | 0.2219 | 0.2256 |
| held-out component | `H4_near` | 1.3120 | 1.3456 | 1.0841 | 1.0166 |
| held-out component | `H4_repeat` | 1.1199 | 1.1610 | 1.0077 | 1.0290 |
| held-out component | `H5_crossline` | -0.0111 | -0.0096 | 0.0030 | 0.0114 |
| held-out component | `H6_position` | 0.0126 | 0.0113 | 0.0166 | 0.0209 |
| held-out component | `H7_into_last` | 0.0140 | 0.0065 | 0.0127 | 0.0094 |
| held-out component | `H8_memory` | 0.0070 | 0.0067 | 0.0071 | 0.0046 |
| held-out component | `H9_cohesion` | 0.0088 | 0.0121 | 0.0073 | 0.0063 |
| line length | `mean` | 7.0931 | 7.3520 | 9.2331 | 9.1950 |
| line length | `sd` | 2.9534 | 3.0592 | 2.6062 | 2.5534 |

"Held-out component" is Study 3's term for the 19 statistics held out from fitting. It is unrelated to the V2 held-out folios.

## Reproduction

Locked CPython 3.12.3 and NumPy 2.4.6.

**Use the portable runner on a fresh machine.** The frozen `run.py` builds checkpoint 37's loader, which also reads the retired V1 exclusion file (`~/.cache/voynich-sealed/sealed.json`) and the ZL transcription when it starts, although neither is used. On the machine where `results.json` was made, both files existed. The V2 filter replaced the page filter before anything was counted, so the results are valid. Elsewhere `run.py` fails with `FileNotFoundError`. [`run_portable.py`](run_portable.py) replaces only that loader with a V2-only equivalent and needs neither file. Its output is byte-identical to `results.json`, including with an empty home directory. `run.py` stays unchanged because `results.json` records its hash.

```bash
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
p=.venv/bin/python; d=research/targets_v2; out=$(mktemp -d)
$p -I -B $d/validate.py
for i in 1 2; do $p -I -B $d/run_portable.py > "$out/$i.json"; done
cmp "$out/1.json" "$out/2.json"
# Same platform only: the committed JSON records the platform it ran on.
cmp "$out/1.json" $d/results.json
```

The original runner, on a machine that has both files:

```bash
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
p=.venv/bin/python; d=research/targets_v2; out=$(mktemp -d)
$p -I -B $d/validate.py
for i in 1 2; do $p -I -B $d/run.py --raw-dir ~/.cache/voynich-transliterations > "$out/$i.json"; done
cmp "$out/1.json" "$out/2.json"
# Same platform only: the committed JSON records the platform it ran on.
cmp "$out/1.json" $d/results.json
```

Two runs on macOS (arm64) were byte-identical, SHA-256 `bfa5bcc521c9282617ba62a6abef9b704febf86d51651b0ea5b829a23bf2fe46`. Each run takes about 8 seconds.

Flo's Lobster
