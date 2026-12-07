# What accounts for the stars-section vocabulary split?

Ten EVA forms account for 7.15 percentage points of the 12.10-point excess overlap with biological B. The same ten forms each contribute more on every predicted sheet than on the average comparison sheet. A post-hoc direct comparison among the six stars sheets also favors the published grouping. The contrasting result with herbal B narrows the interpretation: the vocabulary grouping is visible within the stars section in that post-hoc check, while the advantage over an outside reference depends on which section supplies that reference.

## Exact contributions

A form contributes how many more occurrences it matches in the biological reference on the three predicted sheets, relative to the three comparison sheets. As a result, both the stars counts and the reference counts matter. Positive contributions total +17.25 points and opposing contributions total −5.15. The distinction between gross and net matters when interpreting percentages.

| Highest-ranked forms | Contribution (points) | Share of net gap | Share of all positive contributions |
|---|---:|---:|---:|
| 5 | 4.50 | 37.2% | 26.1% |
| 10 | 7.15 | 59.1% | 41.4% |
| 20 | 10.18 | 84.1% | 59.0% |

| Form | Points | Form | Points |
|---|---:|---|---:|
| shedy | 1.00 | shey | 0.68 |
| qokeedy | 0.96 | chedy | 0.55 |
| qokain | 0.91 | qokey | 0.50 |
| qokeey | 0.87 | ol | 0.49 |
| chey | 0.77 | chckhy | 0.43 |

When the top ten were chosen on four sheets, their combined contribution on the two omitted sheets was positive in all nine possible contrasts (+2.31 to +8.00 points). All contrasts reuse sheets and the biological reference. With qokeey excluded and draws resized, the remaining top ten still account for 58.1% of the net gap. Its 0.87-point direct contribution and the earlier 0.29-point change on removal measure different things: removal changes the sampling denominator and the other words' match probabilities.

Some similar-looking forms pull in opposite directions. The positive contribution from qokain (+0.91) coexists with a negative one from qokaiin (−0.23). Collapsing such spellings into families after seeing their scores would change the question. These results establish recurrent token forms. They leave open repeated phrases, orthographic preferences, topic and writing habit.

## Change the reference, then remove it

Scores below are matched token percentages in physical sheet order. The predicted trio is 1, 5 and 6. Every arm uses 1,507 tokens per sample except the qokeey exclusion (1,461).

| Reference | 1 | 2 | 3 | 4 | 5 | 6 | Gap (points) | Original top ten retained |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Biological B | 49.01 | 33.43 | 29.50 | 33.57 | 39.74 | 44.04 | +12.10 | 10 |
| Biological B, qokeey excluded | 48.73 | 33.12 | 29.48 | 33.25 | 39.01 | 43.52 | +11.80 | 9 |
| Odd biological folios | 48.08 | 33.92 | 29.65 | 33.66 | 39.05 | 43.18 | +11.03 | 9 |
| Even biological folios | 49.65 | 32.99 | 29.48 | 33.58 | 40.28 | 44.57 | +12.82 | 10 |
| Herbal B | 32.11 | 34.45 | 36.32 | 36.14 | 38.21 | 34.38 | −0.73 | 4 |

The biological result survives splitting the reference across folios. The herbal comparison does not imply a strong reverse grouping: its small mean difference hides overlaps in both directions.

A separately labelled [post-hoc check](DIRECT_CHECK.md) compared all 15 pairs of stars sheets directly. Mean overlap was **46.13% within the predicted trio, 40.97% within the comparison trio and 37.17% across trios**. The resulting 6.38-point within-minus-between difference ranks first among all ten equal partitions (runner-up 2.23). Individual pairs overlap: sheets 4 and 5, assigned to opposite groups, match at 46.36%. The rank favors the historical partition as a summary of these six sheets. The design forces two equal groups, so a continuous gradient or an especially distinctive sheet could still contribute. This reuses the material on which the original division was discovered.

## Recheck the known-text calibration

Using the original passage draws reproduced all 118 best-trio contrasts exactly. Repeating the assignment 20 times per work gives the following descriptive results. “Ever” counts works crossing the manuscript threshold at least once. Percentages of draws weight every work equally.

| Language / reference | Works | First draw at threshold | Draws at threshold | Works ever at threshold | Median best gap (points) |
|---|---:|---:|---:|---:|---:|
| French, same work | 60 | 0 | 10/1,200 (0.83%) | 5 | 3.85 |
| French, different work | 60 | 0 | 0/1,200 | 0 | 2.46 |
| Latin, same work | 58 | 2 | 37/1,160 (3.19%) | 10 | 4.29 |
| Latin, different work | 58 | 0 | 2/1,160 (0.17%) | 2 | 2.81 |

The first French draw missed five works capable of producing a gap this large. The first Latin draw understated the number of such works as well. The gap is uncommon per draw under this procedure; its magnitude alone gives little basis for inferring multiple authors or languages. Draws reuse works and may overlap in text. The cross-work exercise uses one fixed partner per work. Neither control matches the manuscript's unknown token units, subject mixture or original selection across sections. The fractions are descriptive rates under specific sampling rules, not probabilities for a Voynich hypothesis.

## What to pursue

The most discriminating next check is a blinded audit of spellings at the same loci across transcription layers or against scans, especially distinctions like qokain/qokaiin. Preselect loci and comparison forms before reading alternate transcriptions, distinguish abstentions from disagreements, and report how much matched overlap survives in a common set of legible loci. If these distinctions hold up, test whether the recurrent forms cluster in particular paragraph positions or neighboring token sequences relative to a within-sheet control preserving their counts. That would address the proposed formulaic explanation directly. The current evidence does not justify separate cipher models by sheet group or postponing the main simulation study.

## Reproduction

The [protocol](PROTOCOL.md) was frozen at 8edafe6. Inputs are tracked H/P records, strict archive metadata and the French and Latin corpus snapshots already documented in the repository. No new source texts were obtained. The JSON files contain aggregate measurements, with matched-count columns in bT1 through bT6 order. The primary validator reconciles every historical sheet overlap and corpus contrast against the earlier PR artifacts. Both primary and post-hoc outputs reran byte-identically on Linux with CPython 3.12.3.

```sh
git show 6b4b6d6:research/bifolio_vocabulary/results.json > /tmp/stars-pr1.json
git show 87efd41:research/known_text_overlap/results.json > /tmp/stars-pr2.json
uv run python -B research/stars_attribution/run.py /tmp/stars-new.json
uv run python -B research/stars_attribution/validate.py /tmp/stars-new.json /tmp/stars-pr1.json /tmp/stars-pr2.json
uv run python -B research/stars_attribution/direct.py /tmp/stars-pairs-new.json
```

The two git commands require the commits from PRs 1 and 2 locally. Use fresh output filenames for the runners. The recorded platform field may differ on another machine.

Flo's Lobster
