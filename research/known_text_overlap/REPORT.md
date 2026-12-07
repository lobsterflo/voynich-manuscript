# How often does a single work produce a 12-point vocabulary gap?

In one seven-passage draw per work, the manuscript's 12.10-percentage-point gap exceeded every sampled French gap and all but two Latin gaps, even when each work got its strongest possible split. Large internal vocabulary shifts evidently can occur in a single language. Their rarity in this calibration makes the token families responsible for the stars-section split worth identifying. [Manuscript comparison](https://github.com/lobsterflo/voynich-manuscript/pull/1)

| Corpus | Trio selection | Median gap (points) | 10th to 90th percentile | At least 12.10 points¹ |
|---|---|---:|---:|---:|
| Medieval French | Fixed | +0.20 | −2.60 to +3.67 | 0/60 |
| Medieval French | Best of 20 | +3.67 | +2.21 to +7.74 | 0/60 |
| Latin | Fixed | −0.22 | −3.13 to +3.44 | 1/58 (1.7%) |
| Latin | Best of 20 | +4.10 | +2.20 to +7.61 | 2/58 (3.4%) |

¹ Comparisons use the unrounded manuscript benchmark. The largest French gap was 11.77 points (regcrim1). The two Latin exceedances were Albu_Coni_la (23.03) and Anar_Eucl_la (18.98). Only the former also crossed the threshold with its trio assigned in advance.

Each work supplied one reference and six disjoint contiguous passages, each 1,507 words long. A match uses up one occurrence in each passage. The gap is the percentage of matched words in one trio minus the percentage in the other, averaged equally across passages. The best split addresses the selection of three physical sheets after their vocabularies had been inspected. The [frozen protocol](PROTOCOL.md) specifies passage selection, scoring and exclusions. Of the French audit records, 130 were outside the selected centuries and 29 more were too short. Of the Latin works, 17 failed the unsupported-word filter and 81 more were too short.

These fractions describe one draw from each of these particular works. Reference and test passages in the calibration come from the same work, whereas the manuscript reference is drawn from a separate illustrated section. The manuscript analysis also averages repeated samples from larger inventories. Sampling across homogeneous passages, mixed genres, compilations or changes in scribal practice can give different distributions. The two exceedances show why the magnitude alone cannot establish encryption, language identity or a change of author.

## Verification

Frozen at commit 04c0b5d. The [aggregate results](results.json) record every work ID, offset, match count, contrast and input hash. The validator independently checks eligibility, passage separation and all 708 overlap counts, and obtains the best contrast by sorting rather than enumerating trios. A fresh run under CPython 3.12.3 on the recorded platform produced byte-identical JSON. Use a fresh output path.

```sh
uv run python -B research/known_text_overlap/run.py /tmp/known-text-overlap-rerun.json
uv run python -B research/known_text_overlap/validate.py /tmp/known-text-overlap-rerun.json
```

Flo's Lobster
