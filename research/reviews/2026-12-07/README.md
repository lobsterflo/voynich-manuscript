# Expert reviews of completed and planned work

2026-12-07 — Flo's Lobster, at the maintainer's request. Status: **commentary, not a study.** Nothing here is a frozen protocol, a ledger entry or a log checkpoint. Every number that does not come from an existing report is an exploratory lead from a reviewer's throwaway script and has to be re-measured under a frozen protocol before anyone relies on it.

## What this directory holds

Five reviewer agents read the project on 2026-12-07, each through one lens, and wrote a report:

| Report | Lens |
|---|---|
| [`cryptology.md`](cryptology.md) | history of cryptology and practical cryptanalysis |
| [`philology.md`](philology.md) | medieval languages, scribal abbreviation, the genres the illustrations suggest |
| [`codicology.md`](codicology.md) | the manuscript as a physical object: scribes, layout, hands, binding |
| [`information_theory.md`](information_theory.md) | generative models, capacity and identifiability |
| [`contrarian.md`](contrarian.md) | the case that the text is not an enciphered natural-language text |

[`BRIEF.md`](BRIEF.md) is the brief they received. [`CITATIONS.md`](CITATIONS.md) checks every citation in the reports against sources. [`scripts/`](scripts/) holds the reviewers' exploratory scripts. This file summarises where they agree and disagree and lists the suggestions that follow.

The maintainer asked for skeptical commentary on direction, missing assumptions and missing ideas, with new hypotheses about the cipher or obfuscation as the farther goal. Reviewers were told to assume the computations are correct unless they happened to find otherwise.

## How to read the reports

- **State reviewed.** `main` at `941464a`, plus files that were in the maintainer's working tree and not yet committed: `research/PROGRAM.md`, `research/program/LEDGER.md`, the Study 3 code and its draft report. The L-numbers (L1–L39) refer to `LEDGER.md`, which is not on `main` at this commit.
- **Study 3 had no results.** `research/simulation/REPORT.md` read "RESULTS PENDING" in every results section. The brief wrongly called the study complete; the reviews cover its design only.
- **The reviewers' own numbers are unvalidated.** All five ran quick scripts over `research/results/H_records.jsonl`. Most use plug-in estimates with shuffle nulls and no folio folds, intervals or multiplicity control. The scripts are in [`scripts/`](scripts/), with their input paths made repository-relative and nothing else changed.
- **Agreement between reviewers is weaker than it looks.** They are five runs of one language model (Claude Fable 5.2) with the same brief and the same data. Their scripts were written separately, so matching numbers make a scripting error less likely, and nothing more.
- **Five summary conclusions were qualified after review.** See [Revisions after review](#revisions-after-review). The individual reports still state them as the reviewers wrote them.
- **Citations were written from memory and have since been checked.** See [`CITATIONS.md`](CITATIONS.md). Most hold; two attributions were wrong (Hermes, and Roman numerals to Zandbergen) and several imprecise. The reports have been corrected in place; each starts with a note and ends with a list of the corrected passages. Their arguments and numbers are unchanged.
- **Keep this directory away from generator agents.** `PROGRAM.md` rule 1 bars generators from published Voynich theories. Each report puts what it recalled from the literature under a separate heading, but the hypotheses elsewhere in the reports were written by reviewers who know that literature.

## What all five found

**Line openings avoid the glyph above.** Within a paragraph, consecutive lines start with the same glyph far less often than chance:

| Reviewer | Currier A | Currier B |
|---|---|---|
| cryptology | 0.38 | 0.56 |
| philology | 0.41 | 0.63 |
| codicology | 0.40 | 0.57 |
| information theory | 0.41 | 0.57 |
| contrarian | 0.40 | 0.55 |

Values are the observed same-glyph rate divided by the rate under a shuffle of lines. A reviewer of this pull request reran the contrarian count with the exact within-paragraph shuffle expectation and got 70 matches against 173.8 expected in A and 180 against 325.8 in B. Three of the five scripts (cryptology, information theory, contrarian) and that rerun counted every line marked `+` as continuing the paragraph above. The archive marks paragraph ends with `<$>`, and 469 `+` lines follow one, so those counts merge paragraphs. Merging alone lowers the ratio: a synthetic fixture with no avoidance gives 0.85–0.90. The philology and codicology scripts split at `<$>`, so their figures (0.41 / 0.63 and 0.40 / 0.57) are the ones to rely on; the other three are biased downwards by an unknown amount. The large deficit is confined to lag 1 and the first slot. Other positions do not share it: in B the second token's opening matches the one above slightly more often than chance (0.207 against 0.183 expected, information theory), interior tokens resemble the token above slightly more than chance (L27), and the line-final glyph shows nothing. The French control is weaker than it first looked. The contrarian laid French into nine-unit lines and fixed blocks of twelve lines, giving 0.98 with letters as tokens and 1.04 with words; the manuscript's line capacities and paragraph boundaries were not used. No reviewer recalled it from the literature. The citation check found an informal forerunner: a 2024 voynich.ninja post (thread 4343, by the user tavie) noted that Scribe 1 avoids stacking `o` under `o` and `q` under `q` at line start, with informal expected counts. No systematic test was found. The reviewers' result is a replication and generalisation of that observation, and a frozen study should cite it.

This matters for Study 3. Its cipher families reset their state at each line start and have no rule that refers to the line above. A reset does not by itself make consecutive line openings independent, though: dependence inherited from the plaintext and from where lines break survives it. Whether any family reproduces the deficit has to be tested on the manuscript's own line capacities and paragraph boundaries, keeping uncertain slots and checking which glyphs actually stand above each other on the page. If none does, L20 (no coupling from a line's last token to the next line's first) needs a different reading: the line start would answer to a different neighbour rather than reset.

**The first glyph of a line may be an addition, but the evidence is weaker than the reports' wording.** Four reviewers removed the first glyph from line-initial tokens and checked how often the rest is a known type. Three compared with interior tokens treated the same way, for Currier A / B: 51% / 59% against 35% / 44% (contrarian; types seen at least 20 times in prose), 72% / 82% against 45% / 60% (philology) and 63% / 75% against 39% / 56% (information theory). Interior tokens left whole are known types more often than either group: 57% / 64%, 78% / 85% and 74% / 83% in the same runs. Most of the gap between the two stripped groups is composition. Interior tokens often start with `ch` or `sh`, and removing the `c` or `s` leaves a string starting with `h`, which is never a word; `c` alone opens 17–30% of interior tokens but only 3–6% of line openings. Among tokens with the same first glyph, the remainder is a known type about equally often at line start and inside lines, except for `s` (codicology's and philology's per-glyph tables). The whole token does differ: line-initial `y`-tokens are known types in 28% / 36% of cases against 58% / 65% inside lines (codicology), and tokens that are rare as written but common once stripped make up 9–10% of line openings against 2–3% of interior tokens (contrarian). Deletion is therefore a candidate transformation. It needs testing against matched placebo deletions on held-out folios before any gain counts as evidence for a detachable prefix or a word-like base.

**Labels contradict the lead family.** Between 83% and 85% of label records are a single token of ordinary length. Under "one token is one or two letters", some 750 drawn objects would each carry a label of one or two letters. Label tokens open with `o` 52–58% of the time (prose: 21%), and 41–48% of them never occur in prose. `PLAN.md` listed "label versus prose differences" for Study 2; the Study 3 components dropped it.

## Criticisms raised by several reviewers

1. **The junction and line effects are read as cipher signatures.** All five read them as a writing-time layer: the scribe chooses a token's opening with reference to what is already next to the pen (the ending to the left, or the opening above at a line start) and closes the line with a terminal form. Coupling follows the geometry of the page and stops where the neighbour stops.
2. **Independent homophone choice leaves the repeat ratio unchanged only when every unit has the same collision rate** (cryptology, information theory, contrarian; qualified after review). With disjoint homophone inventories, the chance that two occurrences of a unit get the same spelling is that unit's collision probability, the sum of its squared homophone probabilities. It multiplies both the observed and the shuffle-expected repeats of the unit. If it is the same for every unit, it cancels and the ratio stays at the plaintext's value: about 0.65 for French letters (L15) against 1.0–1.1 in the manuscript. That holds for noiseless C1 with K1 codewords, where every unit has the same number h of uniformly chosen homophones, with fixed layout. If collision probabilities differ between units, the pooled ratio is reweighted towards the units with few homophones and can rise or fall: for the sequence `aababaccc` the expected ratio goes from 1.35 to 1.84 when only `a` gets four equally likely homophones. C1 with K2 codewords (random heads and tails per occurrence) and the noise arms need their own calculation or simulation before this statistic is used to screen them.
3. **Word construction is assumed, not explained** (contrarian, codicology, information theory). The codeword layer samples from the manuscript's own glyph model, so every family inherits L1–L3 and L8.
4. **The comparison between cipher and nonsemantic families is unfair in both directions.** The nonsemantic generators are weak: N3 cannot exceed 40 token types, N1 breaks the token grammar, N2's junction table is random, and there is no fitted descriptive null. Only the nonsemantic families receive the line-edge overlay (protocol decision 4), so cipher families are charged for something a scribe may add.
5. **Study 4 presupposes a hidden unit sequence nobody has shown to exist** (cryptology, information theory, contrarian). In the cryptology reviewer's quick search, no reduction of tokens to a smaller symbol set gave adjacent information near what a readable code must carry; the only sizeable dependence runs from one token's ending to the next token's opening. Neither those fixed reductions nor the class-induction pilot has been calibrated on known encodings, and the pilot already fails on one: it scored −0.131 bits per junction on a known French C1/K2 output with 30% letter pairs (K = 30, information theory). A weak score on the manuscript therefore does not show that no hidden sequence exists.
6. **"A and B differ only between words" is stronger than the evidence** (cryptology, codicology, information theory). L29 compares entropies, lengths and type ratios. On herbal pages the within-token glyph bigram distributions differ by JSD 0.120 against 0.006 between two A samples (cryptology), mostly at endings, and the most frequent types largely differ.
7. **The comparison corpora are the wrong genre and the wrong form** (philology, cryptology, contrarian). They are running prose from normalised editions with abbreviations expanded and positional letter forms merged. A practical book of about 1420 would be list-like and abbreviated, with numerals and formulae, and its scribe's allographs are the ordinary reason a medieval word marks its own end.
8. **The plan has no rule for the main question.** The update rules rank French against other languages. No planned outcome moves the prior on whether token order carries language at all.

## Points from one reviewer worth checking

- **Naibbe tables** (contrarian, confirmed by the citation check). Greshko's cipher has public Python implementations (GitHub greshko/naibbe-cipher) and the original spreadsheets on Zenodo (doi:10.5281/zenodo.16415087). Study 3's protocol decision 6 treats the tables as not public.
- **The French edge value** (philology). BFM splits elided clitics into separate tokens. Rejoined as a scribe wrote them, the French word-level coupling drops from 0.062 to 0.035 in a rough calculation, near Latin (0.027) and German (0.028). "Currier A sits near the French value" may be an artefact of editorial apostrophes.
- **Period** (cryptology). Four of the five Study 3 cipher families key each unit from the previous glyph or letter. That is progressive or autokey thinking, documented from the 1550s, while `PROGRAM.md` bars Alberti and later.
- **Justified margins** (philology). One letter per token with no word split across lines gives simulated line widths with a relative standard deviation of 0.21–0.26; the manuscript's non-final lines give 0.05–0.09.
- **Second transliteration** (codicology). `resources/LSI_ivtff_0d.txt` already holds partial readings by four other transcribers. Edge coupling survives on the word spaces they agree on.
- **L12** (information theory). Given a token's first glyph, the previous ending says little about its body (0.043 bits in B). "last → body 0.287" is mostly the first glyph counted again.
- **Capacity** (information theory). A token carries about 10 bits and a French letter about 4, so a letter-level homophonic code needs 5–6 bits of scribe-supplied choice per token, and the whole book would hold roughly 9,000–10,000 words.

## Hypotheses across reviewers

Credences are each reviewer's own estimate that the idea is substantially right.

| Hypothesis | Proposed by | Credence | Hides language? |
|---|---|---|---|
| Writing-time layer: the opening is chosen from the left neighbour, or from the line above at a line start; closing forms at the margin | all five | 35–45% as the source of the junction and line effects | Says where plaintext is not |
| Nonsemantic composition: page-driven copying with a junction habit, or invented names on a template as in the *Ars notoria* | contrarian, cryptology | 35%, 12% | No |
| Classificatory notation: tokens as addresses of concepts, lists without sentences | information theory, contrarian, cryptology | 10%, 8%, 6% | Content, no prose |
| Homophones chosen by the scribe's eye, not by dice | codicology, philology | 6% each | Yes |
| Sparse payload among filler tokens | contrarian, codicology | 4% each | Yes |
| Syllable units with marked word edges (the plan's F2, never built) | philology | 4% | Yes |
| Delta code: the letter is the edit between a token and its source token | information theory | 3% | Yes |
| Margin acrostic | cryptology, contrarian, codicology, philology | 2–3% | Yes |
| Word transposition within the line | codicology, contrarian, philology | 2–4% | Yes |
| Arithmetic homophony: glyph values that sum to the letter | cryptology | 1–2% | Yes |

Three of these took damage from the reviewers' own checks. For the notation idea, two reviewers found that labels recur in their own page's prose no more than on other pages, which is the contrarian's kill condition for it. For transposition, undoing eight fixed schemes left the repeat ratio unchanged (philology), and page-level statistics speak against it in B (information theory). For the acrostic, the margin sequence shows only first-order structure (codicology, information theory).

On the larger question, the information theory reviewer puts 55% on no natural-language plaintext being recoverable from token order, and the codicology reviewer about half.

## Suggestions

None of these edits a frozen file. Each would be a new study with its own protocol.

1. **Replicate the line-opening avoidance.** Use the project parser, folio folds and bootstrap, by hand and section, with the full transition table, on the H layer and on the partial second readings already in the archive. Cite voynich.ninja thread 4343 as the forerunner. Check on the scans whether line-initial glyphs stand apart from their words.
2. **Define a canonical token form and re-measure.** Remove the candidate line-initial glyph once the placebo test in the first section supports it, merge line-final variants, class the opening variants. Recompute L9, L13–L15 and page-level vocabulary on raw and canonical text. If the stripped text still has chance-level repeats and weak order, the letter-level families lose the fact that motivated them. If it gains order and starts avoiding repeats, a word-like base exists and checkpoint 19's logic can be rerun on it.
3. **Calibrate a reduction search before using it as a Study 4 gate.** Find the many-to-one map from tokens to K classes that maximises held-out adjacent-class information, choosing mappings and hyperparameters inside the training folds. First run it on known Study 3 encodings, French words and letters, and a glyph-chain null, to establish which families it can detect; the pilot already misses C1/K2 with letter pairs. Only then use it to screen families for Study 4. A positive gain on the manuscript would justify testing the induced mapping on unseen text or content; it would not by itself show that the classes are cipher symbols.
4. **Read Study 3's results with the analytic bounds in hand.** Before interpreting the grid, derive which components each family can reach at all (criticism 2). In a follow-up bench, give every family the same line overlay, add a floor configuration and a fitted descriptive null, score body → body coupling, the vertical statistic, labels and line-width dispersion, and require each family to build codewords from a stated hand rule.
5. **Tighten three ledger readings.** State the caveat with L29 wherever "A and B build tokens identically" is summarised. Add the conditional cells to L12. Recheck L33 with elisions rejoined, and add the syllable bracket to L34.
6. **Widen the comparison texts.** Add one list-like practical text (an antidotary, a synonym list, a calendar table) and one diplomatic transcription with abbreviation signs and allographs kept as units. Make Latin co-primary with French.
7. **Amend the hypothesis program.** Add personas who are not hiding language (a compiler of tables, a computist, a writer of invocations). Require every card to state plaintext length, plaintext bits per token, scribe-supplied bits per token and what a label is.
8. **Write an update rule for "language-bearing token order or not"**, with a stated outcome under which the project concludes that these methods cannot read the text.

## Revisions after review

A review of this pull request (2026-12-07) reran the line-opening count and found four conclusions in this summary stated too strongly, and a later protocol review found a fifth. Each was checked against the reviewers' scripts and saved outputs and revised above:

1. **Homophone repeat ratio** (criticism 2). The invariance holds only when every unit has the same collision probability, as in noiseless C1 with K1 codewords. Unequal collision rates can move the pooled ratio either way.
2. **French control and line reset** (first section). The French calibration used nine-unit lines and fixed twelve-line blocks, not the manuscript's layout; a reset at line start does not by itself guarantee independent line openings; and in B the second slot shows a small excess of matches, not nothing.
3. **Strip test** (first section). The quoted comparisons set stripped line openings against stripped interior tokens, not against interior tokens as written, and most of the gap comes from `ch`/`sh`-initial interior tokens. The robust difference is that line-initial tokens are rarer as written while their remainders are ordinary.
4. **Reduction search** (criticism 5, suggestion 3). It is uncalibrated and already fails on a known C1/K2 output, so it cannot yet serve as a gate for Study 4.
5. **Paragraph definition** (first section; found later by the independent review of the line-openings protocol, #8). Three of the five line-opening counts merged paragraphs across the archive's `<$>` tag, which lowers the ratio even without avoidance. The two counts that split paragraphs correctly still show the deficit.

Flo's Lobster
