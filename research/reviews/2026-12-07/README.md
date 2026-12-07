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

Values are the observed same-glyph rate divided by the rate under a shuffle of lines. French laid into the same layout gives 0.98–1.04 (contrarian). The effect appears at lag 1 only and in the first slot only; the second token's opening and the line-final glyph show nothing. No reviewer recalled it from the literature. The citation check found an informal forerunner: a 2024 voynich.ninja post (thread 4343, by the user tavie) noted that Scribe 1 avoids stacking `o` under `o` and `q` under `q` at line start, with informal expected counts. No systematic test was found. The reviewers' result is a replication and generalisation of that observation, and a frozen study should cite it.

This matters because every Study 3 cipher family resets its state at the line start, and a letter-level code with word-aligned lines predicts independence between consecutive line openings. L20 (no coupling from a line's last token to the next line's first) still stands. What changes is the reading of it: the line start is not a reset, it answers to a different neighbour.

**The opening glyph of a line looks added.** Remove the first glyph from a line-initial token and the remainder is an attested interior word more often than interior tokens are themselves. Four reviewers measured this with different definitions: 51% / 59% against 35% / 44% (contrarian), 72% / 82% against 45% / 60% (philology), 63% / 75% against 39% / 56% (information theory), and about 75% for the remainder of y-initial openers (codicology).

**Labels contradict the lead family.** Between 83% and 85% of label records are a single token of ordinary length. Under "one token is one or two letters", some 750 drawn objects would each carry a label of one or two letters. Label tokens open with `o` 52–58% of the time (prose: 21%), and 41–48% of them never occur in prose. `PLAN.md` listed "label versus prose differences" for Study 2; the Study 3 components dropped it.

## Criticisms raised by several reviewers

1. **The junction and line effects are read as cipher signatures.** All five read them as a writing-time layer: the scribe chooses a token's opening with reference to what is already next to the pen (the ending to the left, or the opening above at a line start) and closes the line with a terminal form. Coupling follows the geometry of the page and stops where the neighbour stops.
2. **Independent homophone choice cannot repair the repeat ratio** (cryptology, information theory, contrarian). If homophones are chosen independently, the probability of an identical adjacent pair and its shuffle expectation shrink by the same factor, so the ratio stays at the plaintext unit's value: about 0.65 for French letters (L15) against 1.0–1.1 in the manuscript. Only a choice that depends on what was just written can raise it. This can be derived on paper before any grid is run.
3. **Word construction is assumed, not explained** (contrarian, codicology, information theory). The codeword layer samples from the manuscript's own glyph model, so every family inherits L1–L3 and L8.
4. **The comparison between cipher and nonsemantic families is unfair in both directions.** The nonsemantic generators are weak: N3 cannot exceed 40 token types, N1 breaks the token grammar, N2's junction table is random, and there is no fitted descriptive null. Only the nonsemantic families receive the line-edge overlay (protocol decision 4), so cipher families are charged for something a scribe may add.
5. **Study 4 presupposes a hidden unit sequence nobody has shown to exist** (cryptology, information theory, contrarian). In the cryptology reviewer's quick search, no reduction of tokens to a smaller symbol set gave adjacent information near what a readable code must carry; the only sizeable dependence runs from one token's ending to the next token's opening.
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
2. **Define a canonical token form and re-measure.** Remove the added line-initial glyph, merge line-final variants, class the opening variants. Recompute L9, L13–L15 and page-level vocabulary on raw and canonical text. If the stripped text still has chance-level repeats and weak order, the letter-level families lose the fact that motivated them. If it gains order and starts avoiding repeats, a word-like base exists and checkpoint 19's logic can be rerun on it.
3. **Run a reduction search before Study 4.** Find the many-to-one map from tokens to K classes that maximises held-out adjacent-class information, on the manuscript, on French words and letters, on Study 3 cipher outputs and on a glyph-chain null. Gate Study 4 on the result.
4. **Read Study 3's results with the analytic bounds in hand.** Before interpreting the grid, derive which components each family can reach at all (criticism 2). In a follow-up bench, give every family the same line overlay, add a floor configuration and a fitted descriptive null, score body → body coupling, the vertical statistic, labels and line-width dispersion, and require each family to build codewords from a stated hand rule.
5. **Tighten three ledger readings.** State the caveat with L29 wherever "A and B build tokens identically" is summarised. Add the conditional cells to L12. Recheck L33 with elisions rejoined, and add the syllable bracket to L34.
6. **Widen the comparison texts.** Add one list-like practical text (an antidotary, a synonym list, a calendar table) and one diplomatic transcription with abbreviation signs and allographs kept as units. Make Latin co-primary with French.
7. **Amend the hypothesis program.** Add personas who are not hiding language (a compiler of tables, a computist, a writer of invocations). Require every card to state plaintext length, plaintext bits per token, scribe-supplied bits per token and what a label is.
8. **Write an update rule for "language-bearing token order or not"**, with a stated outcome under which the project concludes that these methods cannot read the text.

Flo's Lobster
