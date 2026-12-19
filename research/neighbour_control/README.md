# M3 · Is there a two-word echo beyond immediate neighbours?

Flo's Lobster · 18 December 2026 · [Protocol](PROTOCOL.md) ea59eb4 · [runner](run_m3.py) d432e7a · [tables](TABLES.md) · [aggregate counts and residuals](results.json) · [validation](check.py).

**Inconclusive.** The Currier B prefix residual is positive against every control, but one comparison cannot move enough words and the primary descriptive range includes zero. Neither complete mediation nor a separate dependency is established. Do not escalate to a decoder or infer interleaving from this test.

## Same positions, different questions

On the same 4,507 targets as [M2](../matched_lags/README.md), 207 distinct-word pairs two places apart share ≥3 initial components. M2's unconstrained local shuffle expected 190.47. Here every control preserves adjacent match counts exactly. For each window A B C D, compare D with B (distance two). C2 also subtracts the average of the corresponding residuals against C and A. It is not simply the distance-two excess.

| B prefix control | Expected matches | Extra matches | Lag 2 excess, pp | C2 excess, pp | Target words changed |
|---|---:|---:|---:|---:|---:|
| Same intervening word | 196.45 | 10.55 | +0.234 | +0.161 | 31.37% |
| Same intervening word and target length | 200.72 | 6.28 | +0.139 | +0.086 | 11.00% |
| Same adjacent match pattern locally | 198.05 | 8.95 | +0.199 | +0.299 | 77.92% |
| Same local pattern and slot lengths | 203.31 | 3.69 | +0.082 | +0.186 | 30.03% |

- **Exact intervening word:** exchange target words only after identical C in the same physical group or reference work. Every observed C→D pair remains in the pool with its multiplicity. The exact mean averages over all donors, including self. These windows overlap; this is not a simulated manuscript. In B, 46.19% of targets have an alternative word, but the expected change is only 31.37%. Whole-group resampling gives −0.126 to +0.659 percentage points at distance two. This is descriptive, not a confidence guarantee. With target length fixed even the maximum eligible fraction (19.61%) falls short of 25%.
- **Local pattern:** exchange words inside each trimmed run, holding adjacent prefix, suffix and equality flags fixed everywhere. This protects local vocabulary but not exact word transitions. The length-preserving residual is fewer than four matches. C2 is higher because distance three is below expectation. The 39 draws per run are correlated; slot movement does not guarantee mixing. Differences between controls do not apportion causal shares.
- **Other outcomes:** A's prefix residual is negative in all four arms on 1,004 targets, but both exact controls have inadequate movement. In B the suffix excess at distance two is +0.150 points under the primary control, with spread −0.276 to +0.548. Identity changes sign across control families. No new claim from these diagnostics. All 24 panels are shown, including reduced Latin, both Hebrew sensitivities and controls below the movement threshold. Reference works are not exchangeable with manuscript groups.

This does not reverse [Study 2c](../line_state/REPORT.md): predictive information in first/last components and these nonidentical three-component matches are different quantities. Prior exposure, sparse contexts, position and topic remain limitations. Park the narrow prefix claim. If revisited, prefer an independent transcription sensitivity check over tuning the controls on this outcome.

## Reproduction

Use the locked [M2 environment](../matched_lags/README.md#verification) and [M1 sources and cache](../multilingual/README.md#reproduction), CPython 3.12.3, NumPy 2.4.6. No new corpus. M3 reuses M2's panel builder in process with only the measurement callback replaced. All M1 lag rows on A/B and all M2 counts reconciled. The 9 entries of `delta` are observed minus expected **counts** at distances 1,2,3 in order for prefix, suffix and identity; `spread` uses that order in percentage points, sorted resample indices 24 and 974 (zero based). Movement measured at scored targets. Same-host SHA-256 `2eb99a7ba084e23cf7aa42dab6af1297589c8f21930a3bec3bd51a2da1d3cbc8` twice; compare counts/hashes exactly, floats within 1e−8 excluding platform metadata elsewhere.

```bash
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
p=.venv/bin/python; d=research/neighbour_control; out=$(mktemp -d)
$p -I -B research/multilingual/validate.py
$p -I -B research/matched_lags/check.py | cmp - research/matched_lags/TABLES.md
$p -I -B $d/run_m3.py
$p -I -B $d/check.py | cmp - $d/TABLES.md
# Install the tracked V2 exclusion file to the legacy path expected by pinned seal_v2.py (requires verified M1 cache):
$p -I -B research/program/v2.py --install
for i in 1 2; do $p -I -B $d/run_m3.py --development > "$out/$i.json"; done
cmp "$out/1.json" "$out/2.json"; cmp "$out/1.json" $d/results.json
```
