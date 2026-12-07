# Line openings: does a line's first glyph depend on the line above?

Draft 2 for the maintainer's review, 2026-12-07 — Flo's Lobster. **Not frozen. Nothing in this directory has been scored.** Counts of eligible lines and pairs below were taken to check feasibility; no match rate or strip rate was computed for this draft. Draft 2 incorporates an independent methodological review of draft 1; the changes are listed at the end.

## Question and prior exposure

Within a paragraph, consecutive lines appear to start with the same glyph far less often than chance. Five reviewer agents found this with separate exploratory scripts on the H transcription (pull request #4, branch `review/2026-12-07-expert-reviews` at `854fa3e`, not merged). They reported 0.38–0.41 of the chance rate in Currier A and 0.55–0.63 in B. A reviewer of that pull request reran one script: 70 matches against 173.8 expected in A, 180 against 325.8 in B. A 2024 forum post (voynich.ninja thread 4343, user tavie) noted the tendency for `o` and `q` in particular scribes, with informal expected counts.

Three of the five scripts, and the rerun, treated every line marked `+` as a continuation of the paragraph above. That merges paragraphs (see Definitions) and by itself lowers the ratio: with no avoidance at all, a synthetic fixture gives 0.85–0.90. The two scripts that split paragraphs at the archive's paragraph-end tag reported 0.41 / 0.63 and 0.40 / 0.57.

Every primary number in this study has therefore been seen on this transcription. The study replicates the effect with a correct paragraph rule and the project's estimators, and extends it. It is not independent confirmation. The F and C transcription layers have not been used for this statistic before and are the least exposed part.

The study asks four questions:

1. Does the deficit hold with a correct paragraph rule, folio-group bootstrap and folds, by stratum, and in transcription layers other than H?
2. Is the estimator unbiased on plain text laid into the manuscript's lines, and can word-aligned line breaking produce a deficit?
3. Is a line's first glyph an addition to an ordinary token, a replacement of its first glyph, or neither?
4. Does the avoidance also apply to text that starts after a drawing inside a line?

## Data

All inputs are tracked; nothing new is fetched. `run.py` records the SHA-256 of each:

- `research/results/H_records.jsonl`, read directly, because the paragraph rule needs each record's `kind`, `line` and `body`. The loader asserts that its prose segments equal `battery.skeletons('eva')` line for line.
- `research/signature/battery.py` for components (`eva`, `coalesced`), folio groups, folds and the quantile rule, with the files it loads: `research/old_french/edge_calibration/run.py` and `research/old_french/analysis/resume_state/voynich_segments.pkl.gz`.
- `research/analyze_structure.py` for `clean()`, the parser that produced the H records.
- `research/metadata_audit/faces.csv` for `currier_language_strict`, `hand_strict`, `illustration` and `quire_strict`.
- `resources/LSI_ivtff_0d.txt`, layers F (First Study Group) and C (Currier).
- BFM French: `research/old_french/analysis/corpus_words.json.gz` and `corpus_audit.json`, works of the 14th and 15th centuries not flagged for unsupported words.
- Latin ALC: `research/corpora/latin_alc/words.json.gz` and `audit.json`, works not flagged for unsupported words.

Outputs are aggregate counts and statistics. No transcription lines or corpus passages are written.

## Definitions

- **Paragraph:** a maximal run of consecutive `P0` records on one page in archive order, in which every record after the first has marker `+` and follows a record whose body does not contain the paragraph-end tag `<$>`. Any other record ends the run. This is the rule of `research/run_controls.py` (checkpoint 6). It matters: 469 lines marked `+` follow a line that ends a paragraph.
- **Continuation line:** every line of a paragraph except its first. Paragraph-first lines are in no pair, because they carry the tall gallows forms.
- **Other prose kinds:** `P1` and `Pb` runs are built the same way, pooled, and reported separately as descriptive. `Pc`, `Pr` and `Pt` lines are in no pair. The 36 `P0` records with marker `=` (26 on f49v, 9 on f76r, 1 on f11v) each start a run of their own and enter no pair.
- **Opening glyph:** the first component of the first slot of the line's first non-empty segment, if that slot is certain. Otherwise the line has no opening glyph. It keeps its place and is never bridged.
- **Lag-d pair:** two continuation lines of one paragraph, d apart in the paragraph's line sequence, that both have an opening glyph.
- **Null:** the opening glyphs of a paragraph are permuted among the continuation lines that have one; lines without one keep their place. With n such lines, n_g of them opening with g, and P_d lag-d pairs, the expected number of matches is P_d · Σ_g n_g(n_g − 1) / (n(n − 1)), and 0 if n < 2. The expected count of g directly above h (g ≠ h) at lag d is P_d · n_g · n_h / (n(n − 1)).
- **Match ratio R:** observed matches divided by expected matches, each summed over the eligible paragraphs of a stratum. Paragraphs with n < 3 are excluded: with n = 2 the observed count always equals the expected one.
- **R is a test statistic, not an effect size.** It is conditional on each paragraph's glyph counts and is pulled towards 1 in short paragraphs. In a fixture with the true repeat probability at 0.4 of chance, R is 0.70 for n = 3, 0.55 for n = 6 and 0.47 for n = 30. R is therefore not compared between strata as a size. The effect size is α (section 1).

Feasibility counts of lag-1 pairs, in paragraphs with n ≥ 3:

| | Currier A | Currier B |
|---|---:|---:|
| H, `P0` | 972 | 1,248 |
| F readable at both lines | 918 | 1,198 |
| C readable at both lines | 674 | 733 |
| Openings after a drawing interruption (section 4) | 192 | 87 |

There are 263 `P0` paragraphs in A and 476 in B. Many are too short to count: 64 in A and 205 in B have n ≤ 2.

## 1. Replication and structure

**Primary analysis.** R at lag 1 on the H layer, in basic EVA, on `P0` paragraphs, separately for Currier A and Currier B. These two ratios are the study's primary, pre-specified statistics. Given the prior exposure they are a replication, not fresh evidence.

- **Interval:** 95% percentile bootstrap over folio groups (ratio of resampled group sums of observed and expected matches), 2,000 resamples, a fresh NumPy `PCG64(20261207)` for each statistic, quantiles by `battery.ci` (inverted CDF).
- **Permutation test:** 1,999 permutations under the null, `random.Random("perm/" + stratum)`; one-sided p = (1 + number of permutations with matches ≤ observed) / 2000.
- **Criterion, per language:** the deficit replicates in a language if the upper bound of its interval is below 1. Below 1 in one language only means it replicates there only.

**Effect size.** Fit M1 (below) on all lag-1 pairs of a stratum and report α, the factor by which the probability of repeating the glyph above is multiplied, with a folio-group bootstrap interval. α uses the stratum-wide glyph distribution, so page-to-page differences in opening glyphs push it upwards; as a measure of a deficit it is conservative.

**Transcription layers.**

- **Parsing:** F and C rows are joined to H on (page, line, kind) and parsed with `analyze_structure.clean(body, 'split')`, as H was. The opening glyph is defined as for H. The filler `!` is deleted on purpose; `%` (text missing from that layer) makes its slot uncertain.
- **Eligibility:** a line has an opening glyph in layer X only if it also has one in H.
- **Comparison:** report R and α for X, and for H with lines lacking an X opening treated as having none. Report how often X and H agree on the opening glyph.
- **Reading:** if F's upper bound is below 1 in a language, the deficit there is not a habit of the H transcriber. C is reported alongside with its smaller sample.
- **Limit:** line division and paragraph marks are the archive editor's and are shared by all layers.

**Encoding.** Repeat the primary analysis with `skeletons('coalesced')` components, which separate `sh` from `s` and `ch` from other `c` forms.

**Descriptive structure.** Under the same null, on `P0` paragraphs:

- **Paragraph sizes:** the distribution of n per stratum.
- **Lag profile:** R_d for d = 1 to 6. Within a paragraph the lags are tied: a deficit at lag 1 forces an excess elsewhere (a fixture gives R_2 = 1.29 for n = 6). The profile is therefore compared with one simulated from the stratum's fitted M1: 200 simulations in which each line that has an opening gets one drawn from M1 given the line above, or from M0 when the line above has none or is the paragraph's first; reported as median and 2.5–97.5% band per lag.
- **Slot profile:** the same ratio for the first component of tokens 2, 3 and 4, for the second component of the first token, for the whole first token, and for the last component of the line's last token. Tokens are counted by slot over the flattened line. Each quantity has its own null, permuted among the lines that have it.
- **Transition table:** observed and expected counts for every ordered pair of opening glyphs with an expected count of at least 5, and the diagonal by glyph. The `q` above `c` cell named by several reviewers is marked post hoc.
- **Strata:** R and α with intervals for each Currier language × `hand_strict`, × `illustration` and × `quire_strict` cell with at least 150 lag-1 pairs. Unknown hand is a labelled cell of its own.
- **Other prose kinds:** R for pooled `P1` and `Pb` runs.

**Structure beyond avoidance (held out, exploratory).** Rotate over the five physical-folio folds: fit on four, score the lag-1 pairs of the fifth, by Currier language.

- **Vocabulary V:** the opening glyphs seen on training continuation lines of that language, plus UNK.
- **M0:** M0(b) = (c_b + 0.5) / (N + 0.5·|V|), from training continuation-line openings.
- **M1:** M1(b | a) = M0(b)·α^[a = b] / (1 − M0(a) + α·M0(a)), with α maximising the training log-likelihood by golden-section search on ln α in [−8, 3], 80 iterations.
- **M2:** M2(b | a) = (c_ab + 20·M1(b | a)) / (c_a + 20), from training lag-1 pairs.
- **Report:** held-out gains of M1 over M0 and of M2 over M1 in bits per pair, with folio-group bootstrap intervals.
- **Reading:** a positive M2 − M1 gain whose interval excludes 0 means the line above predicts more than "not the same glyph". A gain at or below 0 is not evidence of absence: in a fixture with three cells doubled the test had no power at these sample sizes. As a power check, simulate 200 texts from M2 fitted on all data of the stratum and report how often the held-out interval excludes 0.

## 2. Plain-text controls on the manuscript's layout

Lay plain text into the `P0` lines of Currier A and of Currier B, keeping each line's slot structure, uncertain slots and paragraph assignment. Three layouts:

- **W, words as tokens:** consecutive words fill the certain slots in order. The opening glyph is the word's first letter.
- **E, letters as tokens:** one letter per certain slot; words run across line breaks.
- **WA, word-aligned letters:** each letter is a token. A line's capacity c is its certain-slot count. A word goes on the current line if the letters already there plus its length are at most c, or if the line is empty; in that case it overflows and nothing is truncated. A line with c = 0 takes no word. A line whose first slot is uncertain in the skeleton has no opening glyph.

**What each layout can show.** In W and E the openers of consecutive lines are about a line's length apart in the text, so no dependence is expected. They test whether the estimator returns 1 on real text with the manuscript's line and paragraph structure. Only WA makes the line break depend on the text. In Currier A, where many lines hold five letters or fewer, WA mostly measures the first letters of adjacent words.

**Replicates.** For each corpus (French, Latin), layout and stratum, 20 replicates. Each takes the eligible works in sorted-ID order, shuffles them with `random.Random(f"{corpus}/{layout}/{stratum}/{replicate}")`, concatenates them, starts at a uniform random offset from the same generator and wraps around. Report R at lag 1 per replicate, the median and range, and the slot profile for layout W.

**Reading, per corpus, layout and stratum:**

- **Reproduces:** the median R is at or below the manuscript's upper interval bound.
- **Does not reproduce:** all 20 replicates lie above that bound and the median is at least 0.9.
- **Partial:** anything else.

**Positive control.** Layout W, French, replicate 0, each stratum. Process each paragraph top to bottom. When a continuation line's opening letter equals the opening letter of the line above as it stands after any replacement, then with probability 0.5 (`random.Random("plant/" + stratum)`) replace the line's first word. The replacement is the next word in the replicate's stream, after the last word laid out, whose first letter differs from the line above. Report the number of replacements and R with its interval before and after planting. The control passes if the planted interval lies below 1 and the unplanted interval covers 1.

## 3. Is the opening glyph an addition, a replacement, or neither?

Score certain prose tokens of at least three components, in coalesced components (`ch` and `sh` are single components), in three groups:

- **Line-initial:** the first slot of continuation lines of `P0` paragraphs.
- **Second slot:** the second slot of the same lines, as a position placebo.
- **Interior:** tokens that are not in the first two slots or the last slot of their line, and not first or last in their segment.

Rotate over the five physical-folio folds. The vocabulary is built per Currier language from the interior tokens, of any length, of the four training folds. A string is *known* if it occurs at least twice in that vocabulary. For each scored token of the held-out fold, record:

- K_whole: the whole token is known;
- K_del1: the token without its first component is known;
- K_del2: the token without its second component is known (a deletion placebo);
- K_delL: the token without its last component is known (a deletion placebo);
- D1 = (not K_whole) and K_del1;
- D2 = (not K_whole) and K_del2.

**Matching.** For each scored group, reweight the interior tokens to that group's distribution over cells (first coalesced component, length capped at 8). Cells with no interior token are dropped from both sides and counted. Weights are recomputed inside each bootstrap draw. A *contrast* is the group's mean minus the matched interior mean, with a folio-group bootstrap interval.

**Report.** All six measures for line-initial and for second slot, each against its matched interior, and a per-glyph table for every first component with at least 30 line-initial tokens.

**Criterion, per language.** Three conditions on the line-initial contrasts:

1. The D1 contrast is positive, with its interval excluding 0.
2. The D1 contrast minus the D2 contrast is positive, with its interval excluding 0.
3. The K_del1 contrast is positive, with its interval excluding 0.

- **All three hold:** the first glyph reads as an addition to an ordinary token.
- **1 and 2 hold without 3:** line-initial tokens differ from interior tokens in their first glyph, and addition is not shown. In a fixture with invented token languages, replacing the first glyph at line start met conditions 1 and 2 in four of four cases; only condition 3 separated addition from replacement.
- **Otherwise:** unresolved.

If the second slot shows the same contrasts, the effect belongs to the start of the line and not to the first token alone. Prior exposure: per-glyph tables in pull request #4 suggest the K_del1 contrast is near zero except for `s`, where `sh` and bare `s` were mixed. Coalesced components separate those.

## 4. Openings after a drawing interruption (exploratory)

Some lines are split by a drawing into segments. Text after the interruption starts at a new left edge, below the corresponding text of the line above when both lines are split by the same drawing.

A line has a *segment-2 opening* if it has at least two non-empty segments and the first slot of the second is certain. Compute R for segment-2 openings at lag 1 on `P0` paragraphs. The null permutes segment-2 openings among the lines of the paragraph that have one. A pair counts only if both lines have the same number of non-empty segments. Paragraphs need at least three such lines.

Report A and B with bootstrap intervals. B has 87 pairs, so its interval will be wide.

**Reading:** an upper bound below 1 would mean the avoidance applies to the start of stacked text blocks, not only to line starts at the margin. An interval covering 1 does not separate the two.

## Study 3 outputs (addendum)

Study 3's generators lay their output into the same line skeletons. Once Study 3 is committed, an addendum will be frozen before scoring. It will apply this study's paragraph rule to the regenerated texts of each family's selected configurations and compute the primary R, α, the slot profile and the transition table with this study's code unchanged.

## Multiplicity and limits

- The two lag-1 ratios on H are the only primary statistics. Everything else is descriptive or exploratory, with unadjusted intervals.
- The transcription records no coordinates. Whether two openings stand above each other on the page is not checked, for the primary pairs either: on herbal pages the left edge shifts around drawings. A scan-based audit needs its own protocol.
- Folio-group bootstrap intervals ignore bifolio and quire dependence.
- Paragraphs, line division and the paragraph-end tag come from the archive.
- Hand, section and quire cannot be separated (checkpoint 13, `research/metadata_audit/REPORT.md`).

## Implementation and validation

Files in `research/line_openings/`: `PROTOCOL.md` (this draft, renamed at freeze), `run.py`, `validate.py`, `results.json`, `REPORT.md`. CPython 3.12.3 and NumPy 2.4.6; `results.json` records `platform.python_version()`, `platform.platform()` and the NumPy version. From the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 uv run python -B research/line_openings/run.py /tmp/line-openings.json
PYTHONDONTWRITEBYTECODE=1 uv run python -B research/line_openings/validate.py research/line_openings/results.json
```

The validator only reads, and checks:

- every observed match count, recomputed with independent scalar code;
- the expectation formulas against brute-force enumeration of all permutations on small fixtures, including lines without an opening glyph, n < 2 and d ≥ n;
- that each permutation mean lies within four Monte Carlo standard errors of its exact expectation;
- the paragraph rule on hand-made records, including a `+` line after `<$>`;
- the F and C parsing on hand-made rows, including a row that starts with `%`;
- each layout's line capacities and paragraph counts, and WA's overflow rule on fixtures;
- the planted control's replacement count;
- input hashes;
- that a full rerun to a fresh path is byte-identical on the same platform, and equal within 10⁻¹² relative on another.

## Changes from draft 1

An independent reviewer agent read draft 1 without computing any study statistic on the manuscript. Its findings were checked against the data before adoption.

1. **Paragraph rule.** Draft 1 treated every `+` line as a continuation, merging paragraphs across `<$>`. Draft 2 splits at `<$>`.
2. **Null.** Draft 1 permuted whole lines, which fails where lines without an opening are clustered (section 4: expected matches too low by about 1.3×). Draft 2 permutes glyphs among the lines that have one.
3. **Section 3.** Added condition 3 and the addition / replacement reading; switched to coalesced components and stated the vocabulary and matching rules.
4. **F and C parsing.** Draft 1's first-letter rule could read a mid-line glyph after a `%` gap. Draft 2 parses the layers as H was parsed.
5. **Specification.** M0–M2, the WA rule, the section 2 reading and the positive control are now fully stated.
6. **Statistic.** R is restricted to n ≥ 3 and no longer read as an effect size; α is. The lag profile is compared with a simulated one.
7. **Wording and conformance.** "Confirmatory" became "primary, pre-specified"; commands, environment recording, input hashes and tolerances were added.

Flo's Lobster
