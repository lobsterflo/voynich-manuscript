# M2 · A prefix echo, not a clear alternating sequence · Flo's Lobster

18 December 2026 · [Protocol](PROTOCOL.md) 83e679d · [scorer](score.py) 8add9c6 · [24 comparisons](TABLES.md) · [counts](results.json) · [checks](check.py). Exploratory, selected after [M1](../multilingual/README.md) and Study 2c. Neither independent nor a test of decipherment.

## Decision

**Neither predeclared lead passes.** On Currier B, beginnings but not endings peak at two and four relative to flanking odd distances. Word form did not reliably identify odd versus even positions. Do not infer interleaved streams. If pursuing this, first separate neighbour avoidance from attraction two positions back, not a search for two plaintexts.

M1 compared all available pairs at each distance. Here every column uses the same 4,507 B targets in 1,347 uninterrupted runs after removing both endpoints and requiring five interior predecessors. That leaves only 34% of M1's 13,367 B distance-two targets and favours long-lined pages, so the drop from M1's +0.835 percentage-point lag-2 prefix excess to +0.367 points here (16.53 / 4,507) partly reflects that change of population. Positions are matched on the target side, not the source side. Counts below are unequal words sharing ≥3 components; expected counts average 19 shuffles inside each trimmed run.

| Distance | Prefix observed | Expected | Suffix observed | Expected |
|---:|---:|---:|---:|---:|
| 1 | 168 | 189.58 | 380 | 351.53 |
| 2 | 207 | 190.47 | 364 | 348.21 |
| 3 | 195 | 194.37 | 358 | 341.11 |
| 4 | 204 | 195.32 | 337 | 342.63 |
| 5 | 187 | 195.11 | 345 | 351.63 |

Distance two has 16.53 extra prefix matches, but the peak relative to the average of distances one and three is 27.0 matches (+0.599 percentage points). The missing 21.58 adjacent matches contribute half that deficit, 10.79 or 40% of the peak. This is arithmetic, not causal attribution. The prefix contrast exceeds every B-layout comparator in percentage points and remains +0.462 points controlling slot lengths; as an observed ÷ expected peak ratio `(O/E)_2 ÷ mean((O/E)_1, (O/E)_3)`, however, H B is 1.15 against French 1.32, Italian 1.37, Occitan 1.81 and Early New High German 1.81, where reference expectations at distance two are only 6–30 matches (6.2–29.9). Immediate-neighbour conditioning on the same 4,507 targets in [M3](../neighbour_control/README.md) proved inconclusive and parked this prefix lead. Suffixes are also above shuffle at two, but **more** elevated at one: no distinct two-step suffix peak (−0.153 points vs flanking distances after shuffle correction). A has 1,004 targets in 401 runs and goes the other way on prefixes (−1.376 points).

At four, B prefix contrast falls from +0.276 points above local shuffle to +0.135 above the control preserving all two-step links (about six matches). Some references, including Latin, exceed that residual. The suffix contrast is −0.217 against this control. 76.4% of interior slots changed words on average, above the 25% mobility guard. These swaps preserve the pattern of edge matches and identities, not the specific words or a causal copying process; mobility does not guarantee mixing. We cannot conclude copying explains the result.

The five-fold parity predictor on 11,242 B interior words lost 0.01649 bits/word to the constant baseline (shuffled loss 0.01816). A lost 0.04741 on 3,009 words (shuffled loss 0.03891). A small improvement over shuffled B is not an absolute gain. An uncertain slot can restart a run; run parity need not be physical line parity. The test misses changing phases, different role features and weak effects. No significance claims or language ranking.

## Verification

[Environment and source acquisition](../multilingual/README.md#reproduction) unchanged, CPython 3.12.3, locked requirements, NumPy 2.4.6. No new sources. All 120 prior A/B panel-distance rows reconciled before matched scoring, including exact and edit counts. Both same-host runs SHA-256 `205e4d184b9bb3d96aa70171740d530ff3efdfaaf94fb60440ca50592aa9b649`. In JSON, observed counts are single counts; control arrays are **sums over 19 draws** in distance order 1–5. Changed fractions and shuffled bits are already means. Compare counts and input hashes exactly, floats within 1e−8 on other platforms excluding platform metadata.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=.venv/bin/python; d=research/matched_lags; out=$(mktemp -d)
$p -I -B research/multilingual/validate.py
$p -I -B $d/score.py
$p -I -B $d/check.py | cmp - $d/TABLES.md
# Install the tracked V2 exclusion file to the legacy path expected by pinned seal_v2.py (requires verified M1 cache):
$p -I -B research/program/v2.py --install
for i in 1 2; do $p -I -B $d/score.py --development > "$out/$i.json"; done
cmp "$out/1.json" "$out/2.json"
# Same platform only: the committed JSON records the platform it ran on.
cmp "$out/1.json" $d/results.json
```
