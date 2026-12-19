# C1 · Which word belongs in which gap? · Flo's Lobster

19 December 2026 · [Protocol](PROTOCOL.md) defffad · [scorer](choice.py) fb4a75a · [tables](TABLES.md) · [aggregate results](results.json) · [checks](check.py). Exploratory V2 development only. No reserved scoring or new sources.

## Programme decision

[U3](../position_paths/README.md) showed that many hypothetical spellings fit local rules; it did not show a writer actually chose among them. [U1](../unit_sensitivity/README.md) and [U2](../productive_units/README.md) gave no reason to prefer a particular learned alphabet. [L10–13](../program/LEDGER.md) leave a real question: can interior associations transfer across physical groups when adjacent word-edge contacts cannot decide the answer? This is more discriminating than another language ranking or measuring compression again. Section labels alone confound hand, layout and location ([audit](../metadata_audit/REPORT.md)); [Rosetta](../rosetta/CLOSE.md) lacks natural anchors.

**The B primary test misses the 53% threshold.** A small transferable preference is consistent with the results, but this particular score is not a strong selector. No change to prior decisions, no reading or language inference. Do not select A, a refined model or a tie-excluded denominator in place of B. Rather than tune on these cases, prioritise a feasibility audit of independent evidence: could an image-only description fixed without reading the text predict which nearby label or passage belongs to an illustration, beyond physical proximity and layout? Check existing label studies, repeated independent motifs, reliable alignments and within-stratum alternatives first. A failed support audit is a reason to stop. No new image or label analysis here.

## Experiment

Take distinct actual words of identical length, first and last component from two different uninterrupted runs of the same physical group (work for references). Both are interior slots. Compare the observed placement with the swap; both preserve word frequencies, layout lengths and the characters touching the neighbouring words. Training uses the other four folds. The previous word's last component scores the target's second component; the following word's first scores the penultimate. Sum log scores across sides and slots; the full version additionally uses whole neighbour identities, **not** whole target interiors. For three-component words the same inner component is scored twice. This is retrospective assignment, not next-word forecasting. Ties count half.

| Model | A | B | B excluding immediate copies and one-edit neighbours |
|---|---:|---:|---:|
| Left | 52.53% | 49.87% | 49.86% |
| Right | 52.14% | 51.94% | 51.99% |
| Both, primary | 53.57% | 51.74% | 51.71% |
| Full neighbours | 54.11% | 52.96% | 52.63% |

B: 8,891 of 12,406 eligible positions participated, giving 36,688 overlapping pairs. 11,549 correct, 10,269 reversed, 14,870 tied. Group-balanced 51.25%, all five folds above half, fixed-fit group-resampling range 50.49–53.01%. The range is descriptive; the prespecified gate applies to the point estimate. Clean: 27,189 pairs. A: 2,391/5,346 positions, 3,808 pairs. The right-only pattern in B does not establish reading direction: different targets, unequal cue variation and ties (76.7% left vs 56.7% right) prevent that inference. Roles refer to transcription order.

B-layout controls with both edges: column shuffle 50.98%, independent machine 50.10%, French 57.50%, Hebrew 55.26%, Arabic 56.82%, Latin 54.14%, reduced Latin 52.34%. These are examples, not calibrated reference ranges. Works have different matching pools, source units and frequencies. The column control is not exactly at chance. No paired test establishes separation from either rival. The near-copy guard does not remove all copying mechanisms. Slots repeat across comparisons, folds share training, larger groups and common frames dominate the pooled mean. Bounding contacts does not remove position within a run, style or local topic. No meaning or syntax inferred.

## Reproduction

Locked CPython 3.12.3, NumPy 2.4.6, [U3 environment](../position_paths/README.md#reproduction), [M1 sources](../multilingual/README.md#reproduction). M2 builder with measurement callback replaced, U2 controls, M1 lag counts and U3 word totals reconciled. The 28 panels pass aggregate checks. `credit2` is twice the correct count plus ties. Same-host SHA-256 `5860a9f52e834ee51a081d347adea761c1e3940e5b68e2338fdae5534c965094` twice. Compare source hashes and counts exactly, floats within 1e−8 excluding platform metadata elsewhere.

```bash
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
p=.venv/bin/python; d=research/context_choice; out=$(mktemp -d)
$p -I -B research/position_paths/check.py | cmp - research/position_paths/TABLES.md
$p -I -B $d/choice.py
$p -I -B $d/check.py | cmp - $d/TABLES.md
# Install the tracked V2 exclusion file to the legacy path expected by pinned seal_v2.py (requires verified M1 cache):
$p -I -B research/program/v2.py --install
for i in 1 2; do $p -I -B $d/choice.py --development > "$out/$i.json"; done
cmp "$out/1.json" "$out/2.json"; cmp "$out/1.json" $d/results.json
```
