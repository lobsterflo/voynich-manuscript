# Line openings: does a line's first glyph depend on the line above?

Draft for the maintainer's review, 2026-12-07 — Flo's Lobster. **Not frozen. Nothing in this directory has been scored.** Counts of eligible line pairs below were taken to check feasibility; no match rate was computed for this draft.

## Question and prior exposure

Within a paragraph, consecutive lines appear to start with the same glyph far less often than chance. Five reviewer agents found this with separate exploratory scripts on the H transcription. They reported 0.38–0.41 of the chance rate in Currier A and 0.55–0.63 in B (`research/reviews/2026-12-07/`, PR #4, not yet merged). A reviewer of that pull request reran one script with the exact within-paragraph expectation: 70 matches against 173.8 expected in A, 180 against 325.8 in B. A 2024 forum post (voynich.ninja thread 4343, user tavie) noted the same tendency for `o` and `q` in particular scribes, with informal expected counts.

Every number in this study has therefore been seen, on this transcription, by several analyses. The study replicates the effect with the project's estimators and extends it. It is not independent confirmation. The F and C transcription layers have not been used for this statistic before, which makes them the least exposed part of the study.

The study asks four questions:

1. Does the deficit hold with the project's parser, folio-group bootstrap and folds, by stratum, and in transcription layers other than H?
2. Can plain text laid into the manuscript's own lines and paragraphs produce it?
3. Is a line's first glyph an addition to an ordinary token, tested against matched placebo deletions?
4. Does the avoidance also apply to text that starts after a drawing inside a line, or only to line starts at the margin?

## Data

All inputs are tracked; nothing new is fetched.

- **H layer:** `research/results/H_records.jsonl` through `research/signature/battery.py` (`skeletons('eva')` and `skeletons('coalesced')`), with folio groups and the five physical-folio folds from `battery.page_groups()`.
- **Metadata:** `research/metadata_audit/faces.csv` for Currier language, hand, illustration and quire (`*_strict` columns).
- **Other transcribers:** `resources/LSI_ivtff_0d.txt`, layers F (First Study Group) and C (Currier), aligned to H by locus.
- **Plain text:** BFM French (`research/old_french/analysis/corpus_words.json.gz`, works of the 14th and 15th centuries, with the century and unsupported-word filters of `research/known_text_overlap/` but no minimum length) and Latin ALC (`research/corpora/latin_alc/words.json.gz`, works not flagged for unsupported words).

Outputs are aggregate counts and statistics only. No transcription lines or corpus passages are written.

## Definitions

- **Paragraph:** a maximal run of prose records (kind `P*`) on one page in archive order. It starts at a record whose marker is not `+` and continues through records with marker `+`. C/R records and labels are excluded.
- **Continuation line:** a record with marker `+`. The paragraph's first line is not a continuation line and is excluded from the primary analysis, because paragraph openings carry the tall gallows forms.
- **Opening glyph:** the first component of the first slot of the line's first non-empty segment, if that slot is certain. A line whose first slot is uncertain has no opening glyph. It stays in its place and is never bridged.
- **Lag-d pair:** two continuation lines of the same paragraph, d apart in the paragraph's sequence of continuation lines.
- **Null:** a uniform random permutation of the paragraph's continuation lines, moving whole lines. For a paragraph with m continuation lines, of which n_g open with glyph g, the expected number of lag-d matches is (m − d) · Σ_g n_g(n_g − 1) / (m(m − 1)). Lines without an opening glyph take part in the permutation and never match.
- **Match ratio R:** observed matches divided by expected matches, each summed over the paragraphs of a stratum.

Feasibility counts for lag-1 pairs of continuation lines where both opening glyphs are certain in H:

| | Currier A | Currier B |
|---|---:|---:|
| H, all such pairs | 1,212 | 2,221 |
| F readable at both lines | 1,160 | 2,153 |
| C readable at both lines | 881 | 1,008 |
| Both lines have a certain opening after a drawing interruption (question 4) | 283 | 123 |

## 1. Replication and structure

**Primary analysis.** R at lag 1 on the H layer, in basic EVA, separately for Currier A and Currier B. These are the study's only two confirmatory statistics.

- **Interval:** 95% percentile bootstrap over folio groups, 2,000 resamples, NumPy PCG64 seeded with 20261207.
- **Permutation test:** one-sided p from 1,999 within-paragraph permutations of the pooled statistic.
- **Criterion:** the deficit replicates if the upper bound of the interval is below 1 in both A and B.

**Transcription layers.** Repeat R for the F and C layers on the pairs available in each, and for H restricted to the same pairs.

- **F and C opening glyph:** the first lowercase EVA letter of the row after removing `{…}` comments, `<…>` tags, the fillers `!` and `%`, and leading break marks. A row whose first remaining character is `?` or not a lowercase letter has no opening glyph.
- **Agreement:** report how often F and C agree with H on the opening glyph.
- **Reading:** if F's upper bound is below 1 in both A and B, the deficit is not a habit of the H transcriber. C is reported alongside with its smaller sample.

**Encoding.** Repeat the primary analysis with ch/sh coalesced. This separates `s` from `sh` and `ch` from other `c` forms.

**Descriptive structure.** Under the same null, report:

- **Lag profile:** d = 1 to 6.
- **Slot profile:** the opening glyph of tokens 2, 3 and 4 of each line, the second glyph of the first token, the whole first token, and the last glyph of the line's last token. Whole lines move in the permutation, so every slot keeps its line.
- **Transition table:** observed and expected counts for every ordered pair of opening glyphs (above, below) with an expected count of at least 5, and the diagonal by glyph. Under the null the expected count for g above h, g ≠ h, is Σ n_g n_h / m. The `q` → `c` cell named by several reviewers is reported but marked post hoc.
- **Strata:** R with bootstrap intervals for every Currier language × hand, illustration class and quire stratum with at least 150 lag-1 pairs.

**Structure beyond avoidance (held out).** Rotate over the five physical-folio folds: fit on four, score lag-1 pairs in the fifth, by Currier language. Report the held-out gains of M1 over M0 and of M2 over M1, in bits per pair, with bootstrap intervals over folio groups.

- **M0:** the training distribution of continuation-line opening glyphs, additively smoothed with k = 0.5.
- **M1:** M0 with the probability of the glyph above multiplied by one fitted factor α, then renormalised.
- **M2:** the full conditional table P(below | above), additively smoothed with k = 0.5.
- **Reading:** a positive M2 − M1 gain whose interval excludes 0 means the line above predicts more than "not the same glyph".

## 2. Plain-text controls on the manuscript's layout

Lay plain text into the Currier A and Currier B skeletons from `battery.skeletons('eva')`. The skeletons keep every line's certain-slot count, uncertain slots and paragraph markers. Three layouts:

- **W, words as tokens:** consecutive words fill the certain slots in order. The opening glyph is the word's first letter.
- **E, letters as tokens:** one letter per certain slot, with words running across line breaks.
- **WA, word-aligned letters:** each line takes whole words while its letter count stays within the line's certain-slot count. A word that does not fit starts the next line. A word longer than an empty line's capacity fills that line alone. A line whose first skeleton slot is uncertain has no opening glyph.

For each corpus (French, Latin), layout and stratum, run 20 replicates. Each replicate concatenates the eligible works in an order shuffled by `random.Random(f"{corpus}/{layout}/{stratum}/{replicate}")`, starts at a uniform random offset and wraps around. Report R at lag 1 for each replicate, with median and range, and the slot profile for layout W.

**Positive control.** In layout W (French), plant an avoidance rule. When a continuation line's opening letter equals the one above, with probability 0.5 replace the line's first word with a corpus word drawn from the same replicate stream whose first letter differs. Report the recovered R and its bootstrap interval, to show that the estimator detects a planted deficit of this size at this sample size.

**Reading:** a plain-text layout explains the deficit if its median R is at or below the manuscript's upper interval bound in the same stratum. Otherwise no layout tested here produces it.

## 3. Is the opening glyph an addition?

Score certain prose tokens of at least three components, in basic EVA, in three groups:

- **Line-initial:** the first slot of continuation lines.
- **Second slot:** the second slot of continuation lines, as a position placebo.
- **Interior:** neither of the first two slots nor the last slot of a line.

The vocabulary comes from the interior tokens of the four training folds, rotating over the five physical-folio folds. A string is *known* if it occurs at least twice in that vocabulary. For each scored token, record:

- K_whole: the whole token is known;
- K_del1: the token without its first component is known;
- K_del2: the token without its second component is known (a deletion placebo);
- K_delL: the token without its last component is known (a deletion placebo);
- D1 = (not K_whole) and K_del1;
- D2 = (not K_whole) and K_del2.

Reweight interior tokens to the line-initial distribution of (first component, length capped at 8). Report line-initial minus matched interior, and second slot minus matched interior, for each measure, with bootstrap intervals over folio groups. Give a per-glyph table for every first glyph with at least 30 line-initial tokens.

**Criterion.** The first glyph reads as an addition if both conditions hold in both A and B:

1. The D1 contrast (line-initial minus matched interior) is positive, with its interval excluding 0.
2. The D1 contrast exceeds the D2 contrast, with the interval of the difference excluding 0.

Otherwise the question is unresolved. A positive result would not by itself say what the added glyph does.

## 4. Openings after a drawing interruption

Some lines are split by a drawing into segments. The text after the interruption starts at a new left edge, below the corresponding text of the line above when both lines are split by the same drawing.

For consecutive continuation lines that both have a second non-empty segment with a certain first slot, compute R for the segment-2 opening glyphs. The null is the same within-paragraph permutation; lines without a segment-2 opening never match. Report A and B with bootstrap intervals. B has only 123 pairs, so its interval is expected to be wide.

**Reading (exploratory):** an upper bound below 1 would mean the avoidance applies to the start of text blocks stacked on the page, not only to line starts at the margin. An interval covering 1 does not separate the two.

The transcription records no glyph coordinates. Whether two openings actually stand above each other is not checked here; a scan-based audit needs its own protocol.

## Study 3 outputs (addendum)

Study 3's generators lay their output into the same skeletons. Once Study 3 is committed, an addendum will be frozen before scoring. It will compute the primary R, the slot profile and the transition table on regenerated texts from each family's selected configurations, using the code of this study unchanged.

## Multiplicity and limits

- The two lag-1 ratios on H are the only confirmatory statistics. Everything else is descriptive or exploratory, with unadjusted intervals.
- Folio-group bootstrap intervals ignore bifolio and quire dependence.
- Paragraph structure comes from the archive's markers.
- Hand, section and quire cannot be separated (checkpoint 13, `research/metadata_audit/REPORT.md`).

## Implementation and validation

Files in `research/line_openings/`: `PROTOCOL.md` (this draft, renamed at freeze), `run.py`, `validate.py`, `results.json`, `REPORT.md`. Run under CPython 3.12.3 and NumPy 2.4.6, with seed 20261207 for every random draw unless stated.

The validator only reads, and checks:

- that it recomputes every observed match count with independent scalar code;
- the expectation formula against brute-force enumeration of all permutations on small fixtures, including lines without an opening glyph;
- that the permutation means fall within Monte Carlo error of the exact expectations;
- the F and C parsing on hand-made rows;
- the layouts' capacities and paragraph counts against the skeletons;
- the planted control's replacement count;
- input hashes;
- that a full rerun to a fresh path is byte-identical on the same platform.

Flo's Lobster
