# U2 · Familiar pieces in unfamiliar words · Flo's Lobster

18 December 2026 · [Protocol](PROTOCOL.md) f089be2 · [runner](run_u2.py) 89d0107 · [primary results](results.json) and [post-hoc diagnostic design](DIAGNOSTIC.md) ae0d619 · [diagnostic code](pooling.py) and [output](pooling.json) · [all 28 panels](TABLES.md) · [checks](check.py).

**Primary test failed.** Many unfamiliar spellings use familiar pieces in familiar positions, but the learned grouping did not establish a distinctive predictive advantage. No recovered stems, meanings or rules for translation. Do not select a different merge budget after the fact.

## Prediction

Train on four development folds; predict each unseen spelling in the fifth from left to right with its raw length and preceding spelling known, rotating five times. No unknown slots bridged. A type is counted once per test fold, not necessarily unique across folds. No future letters in prefix segmentation: each prefix is replayed as a standalone string with zero additional fitting weight. Full-word segmentation is used separately for the exchange counts. Lower summed log loss means more probability assigned to the correct spelling, not necessarily an exact guess. The earlier [word-order study](../word_order/REPORT.md) also scored unseen words compositionally; this is a within-word comparison, not a first attempt at handling unknown words.

| Mean bits saved per unseen type | A (2,096) | B (2,823) |
|---|---:|---:|
| Add position to raw spelling (S vs R) | 1.101 | 1.264 |
| Add BPE16 to S | 0.302 | 0.226 |
| Add random counterpart to S | 0.137 | 0.274 |
| Add BPE50 to S | 0.270 | 0.373 |
| Add random counterpart to S | 0.142 | 0.168 |
| Post-hoc: add position × previous character to S | 0.400 | 0.400 |

BPE16 in B exceeded 0.02 and gained +0.237 bits weighted by occurrence, but won only three of five folds against S (required four), and lost on average to its random counterpart. Random arms match training shortening, not rule count. BPE50 did better in B; it was secondary. All 11 historical B-layout variants lost on average with BPE50 vs S, but this model's fixed smoothing, alphabets and sample sizes differ in their effects. No language classification follows.

## Recombination

Of 2,823 unfamiliar B types, 1,276 segment into exactly three BPE50 units. In 1,256 (98.4% of triples), all three pieces have appeared in their respective positions in training triples. A corresponding figures: 969 of 991. In B, 824 first, 629 middle and 886 last positions allow a stronger description: holding the other two pieces fixed, training supplied at least two different fillers, and the new filler was previously seen in this position elsewhere. These counts overlap. They are opportunities for substitution, not a demonstration that arbitrary replacements are valid, or that the middle is a stem. With 16 merges, only 543 B types are triples. Changing the segmentation changes the population.

## Why not infer a grammar?

The B column shuffle preserves letter counts by length and position but destroys original within-word association. Per unseen type, it gained **1.851** bits with BPE16 over S, while the independent slot machine gained **0.246** (token-weighted: +1.837 and +0.248). All 256 B-layout machine BPE50 triples used familiar roles. These single synthetic runs are not fitted historical alternatives or statistical null distributions. They show that a gain or high role coverage can occur without a message. The machine uses a small inventory and has only 402 unseen B type trials. Its 16-merge triple counts are especially sparse.

The prespecified model adds an extra smoothed table to a sparse position × spelling model. [After seeing the result](DIAGNOSTIC.md), we replaced that last table with position crossed with 0–3 trailing raw letters. The one-character table improved both strata by about 0.400 bits, winning every fold vs S. This **augments**, not replaces, the longer history. Backing off to more numerous examples can help without discovering linguistic units. The small B gap vs BPE50 is descriptive, not a statistically established difference. Position alone as the final table hurt B by 5.431 bits but helped its column shuffle by 2.191. No inference that one letter is sufficient, or that all block models fail. Park the tested predictor; require a matched simple pooling control in future work.

## Reproduction

Locked [U1 environment](../unit_sensitivity/README.md#audit-and-reproduction) and [M1 sources](../multilingual/README.md#reproduction), CPython 3.12.3, NumPy 2.4.6. No new corpus. M2 panel builder with measurement callback replaced; U1 tokenizer training/test totals and M1 raw observations reconciled. Same-platform passes matched twice per analysis. In JSON, type_bits and token_bits are summed losses; divide by sizes.types and sizes.tokens. The pooling file uses 0–3 for P0–P3 and carries forward provenance from the entry point; diagnostics have their own code and design hashes. Note that `pooling.py` checks `__debug__` directly rather than checking the `(3, 12, 3)` interpreter tuple at startup (`pooling.py` is hash-pinned in `pooling.json` and left unchanged, so always invoke it with the locked `.venv/bin/python`). Compare counts and input hashes exactly; float tolerance 1e−8 excluding platform metadata elsewhere.

```bash
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
p=.venv/bin/python; d=research/productive_units; out=$(mktemp -d)
$p -I -B research/unit_sensitivity/check.py | cmp - research/unit_sensitivity/TABLES.md
$p -I -B $d/run_u2.py
$p -I -B $d/check.py | cmp - $d/TABLES.md
# Install the tracked V2 exclusion file to the legacy path expected by pinned seal_v2.py (requires verified M1 cache):
$p -I -B research/program/v2.py --install
for i in 1 2; do
  $p -I -B $d/run_u2.py --development > "$out/$i.json"
  $p -I -B $d/pooling.py --development > "$out/p$i.json"
done
cmp "$out/1.json" "$out/2.json"; cmp "$out/1.json" $d/results.json
cmp "$out/p1.json" "$out/p2.json"; cmp "$out/p1.json" $d/pooling.json
```
