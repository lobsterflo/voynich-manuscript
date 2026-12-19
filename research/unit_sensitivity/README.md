# U1 · What changes when the unit changes?

Flo's Lobster · 18 December 2026 · [Protocol](PROTOCOL.md) 7636800 · [implementation](probe.py) 578c5e2 · [tables](TABLES.md) · [aggregate results](results.json) · [checks](check.py). Exploratory sensitivity test on previously exposed V2 development material, not confirmation, alphabet reconstruction or translation.

**Conclusion:** the nominal three-unit threshold is highly unstable. The small B excess at a comparable span remains positive but random groupings can also retain it. No representation rescues disjoint prefix prediction. Keep M3 inconclusive and D3 parked. Report raw-span and token-based results together in future work. A deterministic reversible within-word recoding cannot change word identity, adjacency or exact repetition. This study does not retest line openings, suffixes, other edit channels or Rosetta.

## How much regularity generalises?

Each panel learned its own frequent adjacent pairs inside training words and applied those rules to the held-out development fold. No cross-word merges. With 16 rules, A retained 63.0% and B 58.3% of original component counts. With 50, A retained 45.6% and B **42.8%**, compared with B-layout French 63.0%, Latin 65.5%, reduced Latin 67.5%, Arabic 74.8% and Hebrew 77.6%. Both manuscript strata retained less than every corresponding reference at both budgets. This is token shortening, not a bit rate: dictionary cost, alphabet size, spelling, word lengths and segmentation differ. These historical samples are not a population ranking or a replication of Tauber's 200-merge experiment.

A random pair path sampled by occurrence needed 119 rules on average in B to reach the training shortening of 50 greedy merges. Test retention then reached 42.9%. This control is deliberately matched on shortening, not dictionary size, and still favours frequent pairs. One path per fold cannot rank tokenisers. All training mismatches were below two percentage points. Neither path establishes a historical glyph.

## Same 4,507 Currier B targets

The [M3](../neighbour_control/README.md) control keeps the exact intervening word and physical group. Raw baseline: 207 unequal pairs two apart share three initial components, against 196.45 expected. Coverage below means **shared whole units covering at least three original components**, not clipping a merged unit at the third letter. Decoding first always recovers the raw result. A merge spanning the third component can make two prefixes disagree on the whole-unit measure.

| Arm | Three units: observed | Mean span if eligible | Coverage: observed / expected | Coverage excess, pp |
|---|---:|---:|---:|---:|
| Raw | 207 | 3.00 | 207 / 196.45 | +0.234 |
| ch/sh | 136 | 3.36 | 207 / 196.45 | +0.234 |
| Extended fixed | 126 | 3.64 | 175 / 168.77 | +0.138 |
| BPE 16 | 15 | 4.80 | 170 / 160.76 | +0.205 |
| Random matched to 16 | 7 | 4.73 | 103 / 92.25 | +0.239 |
| BPE 50 | 1 | 5.58 | 64 / 58.39 | +0.124 |
| Random matched to 50 | 0 | 5.63 | 53 / 48.46 | +0.101 |

Only 27.5% of B targets even contain three units after 50 merges, versus 92.3% raw. Counts use all targets; means describe those eligible. All matches under either grouped criterion are subsets of the raw matches. Across all seven arms the coverage excess remains positive in B and negative in A. This is not seven independent tests. M3's raw resampling range crossed zero, its length-matched control lacked mobility and this study estimates no new intervals. It does not show two messages or an independent distance-two mechanism.

## Could grouping have hidden differential prediction?

On 4,372 A and 11,349 B disjoint-pair targets (pairs inside each quartet are disjoint, successive quartets overlap), compare the earlier pair's shared-prefix class against the same length baseline as M1. The native test changes all units, including the predicted outcome. The fixed version changes only the earlier pair's class, keeping the raw outcome and baseline. All 14 fixed and all 14 native pooled gains are negative. In B, fixed gain changes from −0.009183 bits/target raw to −0.004887 with 50 merges; the random counterpart is −0.003963. Being less harmful is not a predictive win. No lead at +0.01 and four fold wins. This is the five-fold M1 application of the D3 measure, not a rerun of historical D3.

## Audit and reproduction

An independent Gemini Hydrogen design critique before freezing suggested a shortening-matched random control, avoiding naive entropy comparisons and separating moving from fixed prediction targets. No source text shared. Locked [M1 sources and environment](../multilingual/README.md#reproduction), CPython 3.12.3, NumPy 2.4.6. No new sources. M2's panel builder runs in process with measurement replaced; reference variants are unchanged. Test words indexed for application only; zero weights cannot select merges. Random slots reject vanished positions. Training counts pool four training folds per outer split, rule counts sum over five fits. JSON `units` is test unit count; `units1..3` and `covered1..3` are match counts, E denotes expectations. `native` and `fixed` are summed bit gains before division. All 24 panels and 124 arm rows checked. Two same-host passes SHA-256 `e250df9dd9f0f1f5352a4f8f126b4974f5ef67c2f61bc0336c533758b97741d8`. Counts and input hashes exact; float tolerance 1e−8 excluding platform metadata elsewhere.

```bash
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
p=.venv/bin/python; d=research/unit_sensitivity; out=$(mktemp -d)
$p -I -B research/neighbour_control/check.py | cmp - research/neighbour_control/TABLES.md
$p -I -B $d/probe.py
$p -I -B $d/check.py | cmp - $d/TABLES.md
# Install the tracked V2 exclusion file to the legacy path expected by pinned seal_v2.py (requires verified M1 cache):
$p -I -B research/program/v2.py --install
for i in 1 2; do $p -I -B $d/probe.py --development > "$out/$i.json"; done
cmp "$out/1.json" "$out/2.json"; cmp "$out/1.json" $d/results.json
```
