# M1 · Medieval language comparison and Hebrew pilot · Flo's Lobster

17 December 2026 · [Protocol](PROTOCOL.md) `e8be585` · [runner](run.py) `a7c7ddb` · [source inventory](SOURCES.md) · [all tables](TABLES.md) · [aggregate results](results.json) · [validator](validate.py). Separate V2 development study. This implements the initial word-order screen in the [Hebrew proposal](../hebrew/PROPOSAL.md) and follows up [D3](../differential/POSITION_RESULTS.md). It is not a language identification or key search.

## What the 37-fold contrast meant

The earlier French comparison used different works, sample sizes and resets. We reproduced the **H** side: 890 of 23,075 adjacent pairs were distinct words with ≥3 matching initial components. The same words shuffled inside their own uninterrupted runs produced **857.2** on average. Shuffling within physical groups while holding each slot's length fixed gave **748.2**. The first preserves very local vocabulary but not length order; the second preserves length order but mixes runs. The large raw cross-language difference does not translate into a comparably large neighbour preference. These two controls cannot separately identify morphology, topic, writing habits or copying.

**Currier B is more interesting one word further back.** Among 15,435 immediate pairs there were 570 long-prefix matches against 562.1 within-run expected. With one word intervening, there were 608 among 13,367 pairs against 496.4 expected (+0.835 percentage points). Length-matched shuffles gave 449.2. Long suffixes at distance two were also elevated: 1,089 vs 975.8 locally and 847.9 length-matched. The excess over within-run shuffling at distance two is larger in percentage points for B than for any comparator on that layout, for both edges: Arabic has the largest comparator prefix excess (+0.170 points) and Italian the largest suffix excess (+0.178). On the observed ÷ expected ratio scale, however, H does not lead, because reference expected base rates are much smaller: H's B lag-2 prefix O/E is 1.225 (3.71% expected base rate) against Arabic 1.250 (0.68%) and Occitan 1.235 (0.19%), and H's suffix O/E is 1.116 (7.30% base rate), below Italian (1.440), French (1.273), Early New High German (1.242) and Latin (1.150, base rates 0.41%–0.77%). A's prefix excess is greatest at adjacency, +0.540 points, then +0.237 at distance two.

| H long-prefix excess over within-run shuffle, percentage points | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| A | +0.540 | +0.237 | −0.061 | −0.080 | −0.875 |
| B | +0.051 | +0.835 | +0.006 | +0.256 | −0.143 |

This extends the [earlier distance-two similarity observation](../line_state/REPORT.md) to particular edges on overlapping material; **not independent replication**. That study's identity criterion did not pass. At longer distances fewer and longer runs contribute. The lag profile is descriptive, not a significance test or evidence of two alternating messages. Before pursuing any interpretation, use the same positions on long enough runs and test whether the effect persists after line-edge and repeated-word controls (subsequently tested in [M2](../matched_lags/README.md) and [M3](../neighbour_control/README.md), where the parity and immediate-neighbour leads did not pass and the prefix claim was parked). The disjoint D3 predictor lost to length/frequency alone on both H strata and every comparator here. Pair similarity and predicting the next pair's similarity are different questions.

## Hebrew: first decision

Five source works per primary panel, each assigned a different test fold. 9,065 certain word slots on A and 17,544 on B; references take nonoverlapping samples on the two layouts. Latin reduction loses 155 and 253 slots respectively, resetting there. 397 H words outside strict A/B remain in the pooled check only. H folds hold out physical groups; references hold out works. Inputs, authors and licence limitations are in the [inventory](SOURCES.md). The six Hebrew editions supply 555,114 normalised tokens, and five medieval Arabic scientific works supply 1,061,316. These totals are **available**, not numbers tested. Hebrew alternate changes one anonymous work. Final-form folding and Latin reduction use the same underlying samples as their primaries.

| Adjacent identical pairs / within-run shuffle mean | A layout | B layout |
|---|---:|---:|
| H | 75 / 66.47 = 1.128 | 142 / 141.53 = 1.003 |
| Hebrew | 9 / 26.32 = 0.342 | 19 / 93.79 = 0.203 |
| Hebrew folded finals | 0.342 | 0.202 |
| Hebrew alternate | 0.308 | 0.240 |
| Arabic | 4 / 40.11 = 0.100 | 19 / 121.37 = 0.157 |
| Latin | 6 / 78.63 = 0.076 | 3 / 174.47 = 0.017 |
| Latin without a,e,i,o,u,y | 27 / 97.21 = 0.278 | 49 / 227.89 = 0.215 |

H repeats at roughly the rate its short runs permit; all reference panels suppress immediate repeats. Removing Latin vowels brings the B ratio close to Hebrew's, not H's. A consistent one-to-one word replacement preserves identity and whole-token order. **The sampled Hebrew register is a poor match on immediate repeats for that narrow encoding**, not an exclusion of Hebrew. Folding final letters barely changes this result. Word splitting, mergers or multiple spellings can change the statistic. Anonymous character relabellings preserved all tested pair counts and raw bigram gains.

Word prediction tells a less uniform story. Raw bigram minus unigram gains (bits/token) on A/B: H −0.341/−0.480, Hebrew −0.019/−0.201, Arabic −0.156/−0.282, Latin −0.367/−0.537, reduced Latin −0.481/−0.720. After subtracting shuffled refits, H +0.081/+0.182 and Hebrew +0.190/+0.170: the B values are close on this particular measure. Negative raw gain is possible under sparse histories; it does not mean negative information. See [tables](TABLES.md) for all scores, denominators, both German sets and uncertainty. Differences from historic work reflect new samples, guards, fold construction and resets.

## Limits and stage boundary

These are small, heterogeneous convenience panels. Fixed-score bootstrap ranges resample five works or physical groups, not full fits. Related works, source overlap, genre, uncertain dating, unmarked editorial additions, script units, translation history and unbalanced work lengths matter. Within-run permutations condition on the exact words already co-occurring. Nineteen draws per family do not establish significance across these many comparisons. No language-wide compatibility region or false-exclusion guarantee has been calibrated. No claim follows that any writer intentionally copied or skipped a word.

**Completed:** edition inventory and reusable import, Hebrew and Arabic pilot, matched Latin with and without vowels, language and spelling controls, word-order and distance diagnostics. **Not completed:** independent second transcription, matched Judaeo-Arabic, classifier or full Study 3 simulations, verified bilingual dictionary families, script-transfer recovery, multilingual glossary or external content validation. The [staged proposal](../hebrew/PROPOSAL.md) requires independent witnesses, power and known-answer calibration before stronger claims. No reading, confirmation or sealed scoring. The archival proposal is unchanged.

## Reproduction

Use the locked CPython 3.12.3 environment with requirements.txt and NumPy 2.4.6. Standard library Unicode version pinned by manifest. The source texts are tracked in [`sources/`](sources/) ([provenance and licences](sources/LICENSE.md)); before 19 December 2026 they were kept outside Git. The frozen importer reads them from `../research-notes/multilingual/`, relative to the repository root, so copy them there first. From the repository root:

```bash
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
p=.venv/bin/python; d=research/multilingual; out=$(mktemp -d)
$p -I -B "$d/validate.py"
$p -I -B "$d/validate.py" --tables | sed '${/^$/d;}' > "$out/tables.md"
cmp "$out/tables.md" "$d/TABLES.md"
$p -I -B "$d/run.py"
# Copy the tracked source texts to where the frozen importer reads them, then verify them against the manifest:
mkdir -p ../research-notes/multilingual
cp "$d"/sources/alc.zip "$d"/sources/book*.json ../research-notes/multilingual/
$p -I -B "$d/sources.py"
# Alternative: re-fetch from the providers (network) with "$p -I -B $d/sources.py --fetch"; it stops on any mismatch.
# Install the tracked V2 exclusion file to the legacy path expected by pinned seal_v2.py (audited non-use; never redraw):
$p -I -B research/program/v2.py --install
for i in 1 2; do $p -I -B "$d/run.py" --development > "$out/$i.json"; done
cmp "$out/1.json" "$out/2.json"
# Same platform only: the committed JSON records the platform it ran on.
cmp "$out/1.json" "$d/results.json"
```

Inventory inspected from the same URLs as the fetch helper; source reader checks edition, hashes and counts. If a provider revises a text, use the tracked copies in `sources/`. Fixtures, D3 count reconciliation, relabelling, 25 panels and 125 distance rows checked. Two same-platform processes produced SHA-256 `1d6c137741b080d67de0b50535d028c48d01e381060cbed9a9188c40ec2bb877`; repeated execution is not independent replication. Compare counts and source hashes exactly across platforms and floats within 1e−8 excluding platform metadata. `script` identifies preview_v2.py, `adapter` run.py. No previous study regenerated.
