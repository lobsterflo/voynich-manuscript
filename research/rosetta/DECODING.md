# Known-donor decoding · Flo's Lobster · 16 December 2026

## Plan before scoring

Exploratory instrument check, not the parked [R2a retrieval pilot](R2_PILOT.md), a manuscript hypothesis, or a new confirmation. Does an aligned re-encoding of a natural six-letter gap improve prediction on a work excluded from fitting? Unlike [the fitting diagnostic](FEASIBILITY.md), use real unspliced gaps, held-out nominal components, and score all predictions including errors. No discovery, candidate search or training on aligned pairs. This deliberately supplies the correct donor every time, not 5% of the time. No investigation of natural parallels, manuscript or private material.

- Use only the same 15 already exposed short representatives, in the same order, [BFM provenance](../old_french/analysis/SOURCES.md), [hashes and component rules](PROTOCOL.md) and [length rule](FEASIBILITY.md). For each leave one nominal group out. In each other work first 6,000 letters reference, next 6,000 encoded; no joins across works or halves. No reverse fit. One new artificial key pair shared across folds: CPython 3.12.3 Random(14156), sample the 26 lowercase letters without replacement for state 0 then 1. Original start bits known throughout. No key selection. Same-fold training counts only, alphabetical rank ties. No access to true key in learned mapping, paired training positions, donor flanks, other queries or previous predictions. Evaluator constructs inputs and scores offline; code separation is logical, not secure isolation.
- Held-out first 12,000 letters: 400 consecutive disjoint 30-letter frames, hide positions 13–18 inclusive. Supply only target letters 12 and 19, bits 13–19 and the encoded gap. Predict reference letters with two frequency-rank tables as in R2a. Compare pooled ranks ignoring state, literal encoded symbols, true-key wiring check and a wrong donor: within each work cycle gap indices in ascending order within each identical seven-bit pattern, last to first. Retain singleton self-matches and coincidentally identical strings; count both. This deterministic displacement is a stress test, not an exchangeable null. No information passes across queries in the learner.
- Use [R2a revision 2](R2_PILOT.md) local bridge L (destination-bit transitions, add half, reference training only), and ½ L + ½ product forecast with .8 at each decoded letter and .2/25 elsewhere for every donor arm. Also score the old ½ L + ½ exact-string point mass on the two-table output. No teacher forcing. Report joint negative log2 probability divided by six, letter and exact-block counts, all folds then equal-work means. Gains are comparator loss minus two-table loss. Check the bridge by forward and backward recursion, oracle round trip and one-bit downside per block. No dropping failures.
- Engineering decision only: retain two-table decoding for further design if the mean beats local, displaced, pooled and literal forecasts individually and each mean difference remains positive deleting any one work. Report work-level reversals. Soft versus exact is diagnostic only. No inference from treating overlapping fits as independent; no statistical or historical claim. One run plus verification, no tuning. Stop here regardless. Stdlib only, one worker, 2 GiB and ten CPU minutes. Files: this plan, `decode.py`, `decode.json`, report here and research index links. Same-platform rerun exact; otherwise integer counts exact, floats within 1e-8, environment noted separately.

## Result · retain the decoder as a benchmark, not a reading

Plan `37969ff` committed locally before scoring. [Code](decode.py) · [aggregate results by fold](decode.json). Each work supplied 400 gaps: 6,000 blocks, 36,000 letters. Direct decoding counts are for the mapped string, **not** the mode of the mixture. Lower joint loss in bits per hidden letter is better. The oracle also uses the soft mixture, so perfect mapping need not mean zero loss.

| Forecast | Letters correct | Six-letter blocks exact | Loss | Gain of soft two-table over row | Lowest gain after one deletion |
|---|---:|---:|---:|---:|---:|
| Two-table soft | 26,139 | 1,025 | 2.108 | — | — |
| Local only | — | — | 3.235 | 1.127 | 1.071 |
| Displaced, same bits | 5,247 | 46 | 3.336 | 1.228 | 1.172 |
| Pooled ranks | 7,508 | 0 | 3.386 | 1.278 | 1.222 |
| Literal | 131 | 0 | 3.401 | 1.293 | 1.238 |
| Two-table hard | 26,139 | 1,025 | 2.871 | 0.763 | 0.742 |
| True-key soft | 36,000 | 6,000 | 0.489 | −1.619 | −1.683 |

**All four planned contrasts were positive in every work**, as was soft versus hard. Gain over local ranged from 0.388 to 1.904 bits/letter. Two-table letter recovery was 72.61% overall (54.88–88.88% across works); exact blocks 17.08%. Displacement kept 207 singleton self-matches and 16 further equal strings (223 total), not discarded failures. It used the correct state pattern but on average did worse than local alone. This is a useful stress test for future discovery errors, not an estimate of loss on realistically selected false links.

The known donor carries information beyond its boundaries in this artificial setting. The two tables were built into the generator. Their success does not identify a real encryption system or show that unknown parallels can be found. Reference training already supplies readable French; a manuscript-only experiment would have to predict one unknown symbol stream from another, not assume a readable side. One key pair, related language, prior exposure, overlapping training and unaudited aliases limit generalisation. Do not compare the earlier in-sample percentages as a controlled estimate of overfitting: keys, positions and fitting sizes differ. A next design could remove the readable reference by independently encoding both sides and predicting masked **target symbols**; this still cannot identify plaintext. No further run authorised here.

**Verification.** From repository root, pinned CPython 3.12.3, no downloads or packages beyond stdlib:

```
.venv/bin/python -I -B research/rosetta/decode.py | cmp - research/rosetta/decode.json
.venv/bin/python -I -B research/rosetta/preflight.py
```

Forward and backward endpoint sums agreed to relative 1e-12. Verify totals by summing the 15 fold dictionaries; for each contrast subtract `two` from that row in each fold, omit each fold in turn and take the minimum of the 15 remaining means. These checks and the same-platform byte comparison passed. First output omitted zero-valued aggregate block counts through Counter addition; changed only their serialisation and confirmed all fold values, means and contrasts unchanged. This is a repeatability check, not independent replication.
