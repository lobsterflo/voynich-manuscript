# Line openings: does a line's first glyph depend on the line above? — frozen protocol

2026-12-07 — Flo's Lobster. Log checkpoint 37. **Frozen and committed before anything was scored.** Counts of eligible lines and pairs below were taken to check feasibility; no match rate or strip rate was computed for any draft, on any transcription layer. An independent reviewer read drafts 1 to 3; the changes are listed at the end. The maintainer approved the freeze on condition that the other session's new work be checked first; that check led to the sealed-folio section, agreed with the hypothesis program's session. The protocol was frozen without reading the hypothesis cards of the program's round 1 (`research/program/rounds/`), some of which make predictions about line starts.

## Question and prior exposure

Within a paragraph, consecutive lines appear to start with the same glyph far less often than chance. Five reviewer agents found this with separate exploratory scripts on the H transcription (pull request #4, branch `review/2026-12-07-expert-reviews` at `854fa3e`, not merged). They reported 0.38–0.41 of the chance rate in Currier A and 0.55–0.63 in B. A reviewer of that pull request reran one script: 70 matches against 173.8 expected in A, 180 against 325.8 in B. A 2024 forum post (voynich.ninja thread 4343, user tavie) noted the tendency for `o` and `q` in particular scribes, with informal expected counts.

Three of the five scripts, and the rerun, treated every line marked `+` as a continuation of the paragraph above. That merges paragraphs (see Definitions). Merging lowers the ratio by itself: paragraph-first lines share the tall gallows openers and are never adjacent inside a merged block, while the null expects them to be. The two scripts that split paragraphs at the archive's paragraph-end tag reported 0.41 / 0.63 and 0.40 / 0.57.

Every primary number in this study has therefore been seen on the H transcription, computed over all folios before the sealed folio set was drawn. For the lag-1 ratio on H, the sealed folios are therefore not unseen. The study replicates the effect with a correct paragraph rule and the project's estimators, and extends it. It is not independent confirmation. No line-above statistic has been computed on the Zandbergen–Landini (ZL) transliteration or on the F and C layers; they are the unexposed part. (Study T reported ZL's line-start divergence, which compares line-initial with interior tokens and does not look at the line above.) They transcribe the same manuscript, so they test robustness to the transcriber and to the paragraph marks, not the effect afresh.

The study asks four questions:

1. Does the deficit hold with a correct paragraph rule, folio-group bootstrap and folds, by stratum, and in transcriptions other than H?
2. Is the estimator unbiased on plain text laid into the manuscript's lines, and can word-aligned line breaking produce a deficit?
3. Is a line's first glyph an addition to an ordinary token, a replacement of its first glyph, or neither?
4. Does the avoidance also apply to text that starts after a drawing inside a line?

## Sealed folios

The hypothesis program holds back 21 of the 102 folio groups (`research/program/SEALED.md`). **Every manuscript analysis in this study excludes them**: all transcription layers, the line skeletons of the plain-text layouts, and sections 3 and 4. The lag-1 match ratio joins the program's screen if it replicates (`research/program/SCREEN.md`), so it must not carry sealed data.

- **Filtering:** `run.py` calls `seal.sealed_groups()`, which checks the committed hash, and drops every page whose `battery.page_groups()` group is sealed. The ids are never printed, logged or saved, and no person or agent reads the file.
- **Outputs:** no per-page or per-group output. A quire, hand or section stratum is reported only if it has at least 5 unsealed folio groups; a stratum that exists in the full data but not after filtering is not mentioned.
- **Effect:** 43 folio groups remain in Currier A and 32 in B. Bootstraps and folds use these groups only.
- **Protection:** apart from the H lag-1 ratio noted above, no statistic of this study has been computed on the sealed folios, and this study does not compute any.

## Data

All repository inputs are tracked. `run.py` records the SHA-256 of each:

- `research/results/H_records.jsonl`, read directly, because the paragraph rule needs each record's `kind`, `line` and `body`. The loader asserts that its prose segments equal `battery.skeletons('eva')` line for line.
- `research/signature/battery.py` for components (`eva`, `coalesced`), folio groups, folds and the quantile rule, with the files it loads: `research/old_french/edge_calibration/run.py` and `research/old_french/analysis/resume_state/voynich_segments.pkl.gz`.
- `research/analyze_structure.py` for `clean()`, the parser that produced the H records.
- `research/program/seal.py` for the sealed-set filter. The sealed list is outside the repository.
- `research/metadata_audit/faces.csv` for `currier_language_strict`, `hand_strict`, `illustration` and `quire_strict`.
- `resources/LSI_ivtff_0d.txt`, layers F (First Study Group) and C (Currier).
- `research/transliteration/run.py` and `fetch.py` (Study T, checkpoint 36) for the ZL transliteration, version 3b of 13 May 2025, SHA-256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`. The file is not committed; `fetch.py` downloads it to a directory outside the repository and checks the hash.
- BFM French: `research/old_french/analysis/corpus_words.json.gz` and `corpus_audit.json`, works of the 14th and 15th centuries not flagged for unsupported words.
- Latin ALC: `research/corpora/latin_alc/words.json.gz` and `audit.json`, works not flagged for unsupported words.

Outputs are aggregate counts and statistics. No transcription lines or corpus passages are written.

## Definitions

- **Paragraph:** a maximal run of consecutive `P0` records on one page in archive order, in which every record after the first has marker `+` and follows a record whose body does not contain the paragraph-end tag `<$>`. Any other record ends the run. This is the rule of `research/run_controls.py` (checkpoint 6). It matters: 469 lines marked `+` follow a line that ends a paragraph.
- **Continuation line:** every line of a paragraph except its first. Paragraph-first lines are in no pair.
- **Other prose kinds:** `P1` and `Pb` runs are built the same way and pooled. `Pc`, `Pr` and `Pt` lines are in no pair. The 36 `P0` records with marker `=` (26 on f49v, 9 on f76r, 1 on f11v) each start a run and, as first lines, enter no pair; the `+` lines that follow them are continuation lines.
- **Opening glyph:** the first component of the first slot of the line's first non-empty segment, if that slot is certain. Otherwise the line has no opening glyph. It keeps its place and is never bridged.
- **n:** the number of continuation lines of a paragraph that have an opening glyph.
- **Lag-d pair:** two continuation lines of one paragraph, d apart in the paragraph's line sequence, that both have an opening glyph.
- **Null:** the opening glyphs of a paragraph are permuted among the continuation lines that have one; lines without one keep their place. With n_g of the n lines opening with g, and P_d lag-d pairs, the expected number of matches is P_d · Σ_g n_g(n_g − 1) / (n(n − 1)), and 0 if n < 2. The expected count of g directly above h (g ≠ h) at lag d is P_d · n_g · n_h / (n(n − 1)).
- **Match ratio R:** observed matches divided by expected matches, each summed over the paragraphs of a stratum with n ≥ 3. With n = 2 the observed count always equals the expected one, so such paragraphs carry no information about R.
- **R is a test statistic, not an effect size.** It is conditional on each paragraph's glyph counts and is pulled towards 1 in short paragraphs. It is not compared between strata as a size. The effect size is α (section 1).

**Which analyses use n ≥ 3.** R, the lag and slot profiles, the transition table and the stratum breakdown use paragraphs with n ≥ 3. α and the models M0–M2 use every lag-1 pair, including those in paragraphs with n = 2.

Feasibility counts of lag-1 pairs in paragraphs with n ≥ 3, on the unsealed folios (the script printed these totals only):

| | Currier A | Currier B |
|---|---:|---:|
| H, `P0` | 752 | 1,017 |
| ZL on H's paragraphs | 738 | 998 |
| ZL on its own paragraphs | 761 | 1,008 |
| F readable at both lines | 700 | 975 |
| C readable at both lines | 496 | 558 |
| Openings after a drawing interruption (section 4) | 139 | 83 |

On the unsealed folios H has 220 `P0` paragraphs in A and 401 in B; ZL's own marks give 214 and 397. Over all folios the H counts were 972 and 1,248 pairs in 263 and 476 paragraphs.

## 1. Replication and structure

**Primary analysis.** R at lag 1 on the H layer, in basic EVA, on `P0` paragraphs, separately for Currier A and Currier B. These two ratios are the study's primary, pre-specified statistics. Given the prior exposure they are a replication, not fresh evidence.

- **Interval:** 95% percentile bootstrap over folio groups (ratio of resampled group sums of observed and expected matches), 2,000 resamples, a fresh NumPy `PCG64(20261207)` for each statistic, quantiles by `battery.ci` (inverted CDF).
- **Permutation test:** 1,999 permutations under the null, `random.Random("perm/" + stratum)`; one-sided p = (1 + number of permutations with matches ≤ observed) / 2000.
- **Criterion, per language:** the deficit replicates in a language if the upper bound of its interval is below 1. Below 1 in one language only means it replicates there only.

**Effect size.** Fit M1 (defined below) on all lag-1 pairs of `P0` paragraphs in the stratum, including those with n = 2. M0 is the distribution of opening glyphs over the lower lines of those pairs (k = 0.5). α multiplies the weight of the glyph above before renormalising. It is an odds ratio; the probability ratio is α / (1 − M0(a) + α·M0(a)). M0 and α are refitted in each bootstrap draw. Differences between pages or paragraphs push α upwards, so it understates a deficit. Taking M0 from the lower lines removes the effect of a distinct upper-line distribution.

**Other transcriptions.** For each, report R and α with intervals per language, and how often the layer agrees with H on the opening glyph.

- **ZL.** Parsed by `research/transliteration/run.py`, `zl_records(path, 'primary')`, unchanged from Study T. Two analyses:
  - *On H's paragraphs:* lines are joined to H on (page, line). A line has an opening glyph only if it has one in both transcriptions. H is rerun on the same lines, as for F and C.
  - *On its own paragraphs:* a paragraph is a maximal run of consecutive `P0` lines on one page in file order in which no line after the first contains ZL's paragraph-start tag `<%>` and no line before the last contains its paragraph-end tag `<$>`. A record of any other kind ends the run. Pages without a folio group are excluded and counted.
  - *Doubtful readings:* ZL marks alternative readings, and its commonest doubtful pairs (a/o, k/t, ch/sh) are common opening glyphs. An opening is ZL-doubtful if `zl_records(path, 'alternative')` gives a different opening glyph for the line, or none. Report the number of lag-1 pairs with at least one doubtful opening, and R and α on ZL's own paragraphs under the alternative version, as a sensitivity line.
- **F and C.** Rows are joined to H on (page, line, kind) and parsed with `analyze_structure.clean(body, 'split')`, as H was. The filler `!` is deleted on purpose; `%` (text missing from that layer) makes its slot uncertain. A line has an opening glyph in the layer only if it also has one in H. H is rerun with lines lacking a layer opening treated as having none.
- **Reading, per language:** if the upper bound is below 1 for ZL on its own paragraphs, the deficit there survives a second transcriber's readings and ZL's paragraph tags. The two files share line division, kinds, markers and most paragraph starts (720 of H's 739 in Currier A and B), so this does not show independence from the archive's marks. F and C are reported alongside; C has the smaller sample.
- **Limit:** F and C share the interlinear archive's line division and paragraph marks with H.

**Encoding.** Repeat the primary analysis with `skeletons('coalesced')` components, which separate `sh` from `s` and `ch` from other `c` forms.

**Descriptive structure.** Under the same null, on `P0` paragraphs of the H layer:

- **Paragraph sizes:** the distribution of n per stratum.
- **Lag profile:** R_d for d = 1 to 6. Within a paragraph whose lines all have an opening, observed minus expected matches sum to zero over all lags, so a deficit at lag 1 forces an excess elsewhere. The profile is therefore compared with a simulated one, not with 1. The simulation uses M1 with the stratum's M0 and α_sim, the value at which the mean R_1 of 20 simulations equals the observed R_1 (bisection on ln α in [−3, 1], 10 steps, `random.Random("lagsim/" + stratum)`). The fitted α is not used, because it sits too close to 1 when pages differ. Each line that has an opening gets one drawn from M1 given the line above, or from M0 when the line above has none or is the paragraph's first. Each simulation's R_d is computed as for the manuscript. Report the median and 2.5–97.5% band of 200 simulations per lag, including the simulated R_1.
- **Slot profile:** the same ratio for the first component of tokens 2, 3 and 4, for the second component of the first token, for the whole first token, and for the last component of the line's last token. Tokens are counted by slot over the flattened line. Each quantity has its own null, permuted among the lines that have it.
- **Transition table:** observed and expected counts for every ordered pair of opening glyphs with an expected count of at least 5, and the diagonal by glyph. The `q` above `c` cell named by several reviewers is marked post hoc.
- **Strata:** R and α with intervals for each Currier language × `hand_strict`, × `illustration` and × `quire_strict` cell with at least 150 lag-1 pairs in paragraphs with n ≥ 3 and at least 5 unsealed folio groups. Unknown hand is a labelled cell of its own.
- **Other prose kinds:** observed and expected matches for pooled `P1` and `Pb` runs. The sample is too small for a ratio or an interval.

**Structure beyond avoidance (held out, exploratory).** Rotate over the five physical-folio folds: fit on four, score the lag-1 pairs of the fifth, by Currier language.

- **Vocabulary V:** the opening glyphs seen on the lower lines of training lag-1 pairs of that language, plus UNK. A glyph outside V, above or below, in training or test, is UNK.
- **M0:** M0(b) = (c_b + 0.5) / (N + 0.5·|V|), counted over those lower lines.
- **M1:** M1(b | a) = M0(b)·α^[a = b] / (1 − M0(a) + α·M0(a)), with α maximising the training log-likelihood by golden-section search on ln α in [−8, 3], 80 iterations.
- **M2:** M2(b | a) = (c_ab + 20·M1(b | a)) / (c_a + 20), from training lag-1 pairs.
- **Report:** held-out gains of M1 over M0 and of M2 over M1 in bits per pair, with folio-group bootstrap intervals.
- **Reading:** an M2 − M1 gain whose interval lies above 0 means the line above predicts more than "not the same glyph". A gain at or below 0 is not evidence of absence.
- **Power and size check:** simulate 200 texts on the stratum's lines from M2 fitted on all its lag-1 pairs, drawing openings top to bottom as in the lag simulation (`random.Random("m2sim/" + stratum)`), and 200 from fitted M1 (`"m1sim/" + stratum`). Run the held-out comparison on each and report how often the M2 − M1 interval lies above 0. The M2 rate is an upper bound on power, because fitted M2 carries sampling noise as structure and the simulated pages are homogeneous. The M1 rate is the test's size.

## 2. Plain-text controls on the manuscript's layout

Lay plain text into the unsealed `P0` lines of Currier A and of Currier B in archive order, keeping each line's slot structure, uncertain slots and paragraph assignment. Three layouts:

- **W, words as tokens:** consecutive words fill the certain slots in order. The opening glyph is the word's first letter.
- **E, letters as tokens:** one letter per certain slot; words run across line breaks.
- **WA, word-aligned letters:** each letter is a token. A line's capacity c is its certain-slot count. A word goes on the current line if the letters already there plus its length are at most c, or if the line is empty; in that case it overflows and nothing is truncated. A line with c = 0 takes no word. The opening glyph is the first letter placed on the line. A line whose first slot is uncertain in the skeleton has no opening glyph.

**What each layout can show.** In W and E the openers of consecutive lines are about a line's length apart in the text, so no dependence is expected. They test whether the estimator returns 1 on real text with the manuscript's line and paragraph structure. Only WA makes the line break depend on the text. In Currier A, where many lines hold five letters or fewer, WA mostly measures the first letters of adjacent words.

**Replicates.** For each corpus (French, Latin), layout and stratum, 20 replicates. Each takes the eligible works in sorted-ID order, shuffles them with `random.Random(f"{corpus}/{layout}/{stratum}/{replicate}")`, concatenates them, starts at a word offset drawn uniformly by the same generator and wraps around. Report R at lag 1 per replicate, the median and range, and the slot profile for layout W.

**Reading, per corpus, layout and stratum,** against the upper bound of the H interval in the same stratum:

- **Reproduces:** the median R is at or below that bound.
- **Does not reproduce:** all 20 replicates lie above that bound and the median is at least 0.9.
- **Partial:** anything else.

**Positive control.** Layout W, French, replicate 0, each stratum. Process each paragraph top to bottom. When a continuation line's opening letter equals the opening letter of the line above as it stands after any replacement, then with probability 0.5 (`random.Random("plant/" + stratum)`) replace the line's first word. The replacement is the next word in the replicate's stream whose first letter differs from the line above; each search starts after the last word used so far, whether laid out or taken as a replacement. Report the number of replacements, and R with its interval before and after planting. The control passes if the planted interval lies below 1 and the unplanted interval covers 1. If it fails, this section's readings are not interpreted and the failure is reported.

## 3. Is the opening glyph an addition, a replacement, or neither?

Score certain tokens of at least three components, in coalesced components (`ch` and `sh` are single components), in three groups taken from the continuation lines of `P0` paragraphs in the held-out fold:

- **Line-initial:** the first slot of the line.
- **Second slot:** the second slot of the line, as a position placebo.
- **Interior:** tokens that are not in the first two slots or the last slot of their line, and not first or last in their segment.

Rotate over the five physical-folio folds. The vocabulary is built per Currier language from the interior tokens, of any length, of every prose line (all `P` kinds) in the four training folds. A string is *known* if it occurs at least twice in that vocabulary. For each scored token, record:

- K_whole: the whole token is known;
- K_del1: the token without its first component is known;
- K_del2: the token without its second component is known (a deletion placebo);
- K_delL: the token without its last component is known (a deletion placebo);
- D1 = (not K_whole) and K_del1;
- D2 = (not K_whole) and K_del2.

**Matching.** For each scored group, reweight the interior tokens to that group's distribution over cells (first coalesced component, length capped at 8). Cells with no interior token are dropped from both sides and counted. Weights are recomputed inside each bootstrap draw. A *contrast* is the group's mean minus the matched interior mean, with a folio-group bootstrap interval.

**Report.** All six measures for line-initial and for second slot, each against its matched interior, and a per-glyph table for every first component with at least 30 line-initial tokens.

**Criterion, per language.** Three conditions on the line-initial contrasts:

1. The D1 contrast is positive, with its interval above 0.
2. The D1 contrast minus the D2 contrast is positive, with its interval above 0.
3. The K_del1 contrast is positive, with its interval above 0.

- **All three hold:** the first glyph reads as an addition to an ordinary token.
- **1 and 2 hold without 3:** line-initial tokens differ from interior tokens in their first glyph, and addition is not shown. Replacing a token's first glyph at line start can meet conditions 1 and 2 wherever stems also occur bare; only condition 3 separates addition from replacement.
- **Otherwise:** unresolved.

If the second slot meets the same conditions, the effect belongs to the start of the line and not to the first token alone. Prior exposure: per-glyph tables in pull request #4 suggest the K_del1 contrast is near zero except for `s`, where `sh` and bare `s` were mixed. Coalesced components separate those.

## 4. Openings after a drawing interruption (exploratory)

Some lines are split by a drawing into segments. Text after the interruption starts at a new left edge, below the corresponding text of the line above when both lines are split by the same drawing.

A continuation line has a *segment-2 opening* if it has at least two non-empty segments and the first slot of the second is certain. Compute R and α for segment-2 openings at lag 1 on `P0` paragraphs. The null permutes segment-2 openings among the continuation lines of the paragraph that have one. A pair counts only if both lines have the same number of non-empty segments. Paragraphs need at least three continuation lines with a segment-2 opening.

Report A and B with bootstrap intervals. B has 83 pairs on the unsealed folios, so its interval will be wide.

**Reading:** an upper bound below 1 would mean the avoidance applies to the start of stacked text blocks, not only to line starts at the margin. An interval covering 1 does not separate the two.

## Study 3 outputs (addendum)

Study 3 (`df03292`) saved statistics, not texts, but its texts regenerate exactly from their seeds (`research/simulation/supplement_c5_decodability.py` shows how). After this study's results are committed, an addendum will be frozen before scoring. It will apply this study's paragraph rule to the regenerated texts of each family's selected configurations, on unsealed lines only, and compute the primary R, α, the slot profile and the transition table with this study's code unchanged.

## Multiplicity and limits

- The two lag-1 ratios on H are the only primary statistics. Everything else is descriptive or exploratory, with unadjusted intervals.
- All transcriptions describe one manuscript. Agreement between them shows robustness to readings and paragraph marks, not independent replication.
- The transcriptions record no coordinates. Whether two openings stand above each other on the page is not checked, for the primary pairs either: on herbal pages the left edge shifts around drawings. A scan-based audit needs its own protocol.
- Folio-group bootstrap intervals ignore bifolio and quire dependence.
- Hand, section and quire cannot be separated (checkpoint 13, `research/metadata_audit/REPORT.md`).

## Implementation and validation

Files in `research/line_openings/`: `PROTOCOL.md`, `run.py`, `validate.py`, `results.json`, `REPORT.md`. CPython 3.12.3 and NumPy 2.4.6; `results.json` records `platform.python_version()`, `platform.platform()` and the NumPy version. From the repository root:

```sh
uv run python -I -B research/transliteration/fetch.py --raw-dir ~/.cache/voynich-transliterations
PYTHONDONTWRITEBYTECODE=1 uv run python -B research/line_openings/run.py --raw-dir ~/.cache/voynich-transliterations /tmp/line-openings.json
PYTHONDONTWRITEBYTECODE=1 uv run python -B research/line_openings/validate.py --raw-dir ~/.cache/voynich-transliterations research/line_openings/results.json
```

The validator only reads, and checks:

- every observed match count, recomputed with independent scalar code;
- the expectation formulas against brute-force enumeration of all permutations on small fixtures, including lines without an opening glyph, n < 2 and d ≥ n;
- that each permutation mean lies within four Monte Carlo standard errors of its exact expectation;
- the paragraph rules on hand-made records, including a `+` line after `<$>`, a `=` run followed by `+` lines, and ZL's `<%>` and `<$>`;
- the F and C parsing on hand-made rows, including a row that starts with `%`;
- each layout's line capacities and paragraph counts, and WA's overflow rule on fixtures;
- the planted control's replacement count;
- input hashes, including the ZL file's, and the sealed file's hash through `seal.sealed_groups()`;
- that `results.json` holds no per-page or per-group entry and no stratum with fewer than 5 unsealed folio groups;
- that a full rerun to a fresh path is byte-identical on the same platform, and equal within 10⁻¹² relative on another.

It also reruns six synthetic fixtures, with their parameters recorded in `validate.py`, that back the statements in this protocol. "Within error" means within four standard errors over the fixture's replicates.

1. **Merged paragraphs.** Text with independent openings and a distinct paragraph-first distribution gives R within Monte Carlo error of 1 under this protocol's paragraph rule and below 1 under the marker-only rule.
2. **Short paragraphs.** Text simulated from M1 with α < 1 gives R closer to 1 the shorter the paragraphs, while the fitted α is the same within error for short and long paragraphs, and at or slightly above the planted factor.
3. **Lag identity.** For every paragraph without missing openings, observed minus expected matches sum to zero over all lags.
4. **Upper-line distribution.** With no avoidance and a distinct distribution on the first continuation line, α fitted with M0 from the lower lines is within error of 1.
5. **Addition and replacement.** In invented token languages where stems take some prefixes and may stand bare, conditions 1 to 3 of section 3 hold under addition; under replacement 1 and 2 hold and 3 fails.
6. **Pages that differ.** With page-specific opening distributions and M1 within pages, the stratum-wide α exceeds the planted one, the text's R_1 lies below the band simulated from that α, and its R_2 lies inside the band simulated with α_sim.

## Changes from earlier drafts

An independent reviewer agent read drafts 1, 2 and 3 without computing any study statistic on the manuscript. Its findings were checked against the data before adoption.

**Draft 1 to draft 2**

1. **Paragraph rule.** Draft 1 treated every `+` line as a continuation, merging paragraphs across `<$>`.
2. **Null.** Draft 1 permuted whole lines, which fails where lines without an opening are clustered. The null now permutes glyphs among the lines that have one.
3. **Section 3.** Added condition 3 and the addition / replacement reading; switched to coalesced components; stated the vocabulary and matching rules.
4. **F and C parsing.** Draft 1's first-letter rule could read a mid-line glyph after a `%` gap. The layers are now parsed as H was.
5. **Specification.** M0–M2, the WA rule, the section 2 reading and the positive control were fully stated.
6. **Statistic.** R was restricted to n ≥ 3 and is no longer read as an effect size.

**Draft 2 to draft 3**

1. **Lag profile.** The reference simulation is calibrated to the observed R_1, because the fitted α is biased towards 1 when pages differ.
2. **Effect size.** α is described as an odds ratio, M0 comes from the lower lines of the pairs, and the claim that α is conservative is limited to differences between pages and paragraphs.
3. **Fixtures.** Numbers from the reviewer's scratch fixtures were removed. The validator reruns six fixtures instead.
4. **ZL layer.** Added the Zandbergen–Landini transliteration from Study T, on H's paragraphs and on its own paragraph marks.
5. **Wording.** The scope of n ≥ 3, the `=` runs, the power check, the positive control's word pointer, section 4's line and paragraph conditions, and the source of interior tokens in section 3 are now explicit.

**Draft 3 to draft 4** (the reviewer's last pass; it asked for no further look)

1. **Fixtures.** Fixture 2 no longer claims that the fitted α recovers the planted value; it sits at or slightly above it. Fixture 5 states both outcomes. Fixture 6 backs the claim that page differences bias α.
2. **ZL paragraphs.** A record of another kind ends a run. The reading no longer claims independence from the archive's marks, because the two files share most paragraph starts.
3. **Small points.** Glyphs outside V are UNK; H is rerun on ZL's lines; "line-above statistic" replaces "line-opening statistic" in the exposure statement.

**Draft 4 to the frozen text** (coordination with the hypothesis program; no change to how anything is measured)

1. **Sealed folios.** The program's 21 sealed folio groups, drawn after draft 1 was written, are excluded from every manuscript analysis, with the program's shared filter and output rules. Feasibility counts were recomputed on the unsealed folios.
2. **ZL doubtful readings.** Added a sensitivity line for ZL's alternative readings, at the suggestion of the Study T author.
3. **Checkpoint.** 37.

Flo's Lobster
