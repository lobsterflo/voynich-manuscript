# Review from the philology lens

> Citations in this report were written from memory and corrected on 2026-12-07 after a source check (see [`CITATIONS.md`](CITATIONS.md)). The corrected passages are listed at the end. Nothing else was changed. Four conclusions shared by several reports were later qualified in the summary ([`README.md`, Revisions after review](README.md#revisions-after-review)); the text below still states them as the reviewer wrote them.

Sources. Statements marked [file] come from reading the repository. Statements marked [calc] are my own rough calculations, made read-only from `research/results/H_records.jsonl`, `metadata_audit/faces.csv` and the corpus word lists, with scripts kept in a scratch directory outside the repository (not included in this pull request). They use plug-in mutual information, shuffle nulls within paragraph or line, a crude syllabifier and no folio bootstrap. As a check on the estimator, they reproduce L33 (French words 0.062 against 0.0635) and the within-line coupling of L20 (0.109 / 0.215 against 0.113 / 0.220). Treat every [calc] number as a lead to replicate, not a result. Study 3's `REPORT.md` still reads "RESULTS PENDING" in every results section [file], so I could not review its outcome.

## 1. Verdict

The measurement work is careful and is converging on a fair contest between a verbose letter code and nonsemantic generators. Its weakest step is interpretive: it reads the junction coupling (L9–L12, L20) as evidence about the size of the plaintext unit, and builds the lead family on that. The page itself has been left out: the left margin, right-margin justification and the labels. Three rough checks on those [calc] each cut against the lead family, and one of them (the first glyph of a line depends on the first glyph of the line above) contradicts the "reset at every line" premise. The French prior has no support from anything measured, and language cannot matter before Study 4 in any case.

## 2. Criticisms, ranked

**1. The coupling is treated as a property of the plaintext (PLAN "What the results so far imply" item 2; `letter_stream/REPORT.md`; L20, L34, L35).** The alternative is a writing-layer rule: the opening glyph is chosen with reference to the nearest written token. Evidence [calc]: inside paragraphs, the first glyph of a line's first token repeats the first glyph of the previous line's first token 57 times in A against 140.6 expected (ratio 0.41, z −8.9) and 127 against 201.7 in B (0.63, z −7.0). As mutual information, real − null is +0.19 bits in A and +0.08 in B, larger in A than the horizontal edge coupling. Nothing comparable appears at the second or third token or in line-final glyphs, and the previous line's last glyph still predicts nothing (−0.001 / +0.011), also after stripping a putative line-initial prefix. The transition table has structure beyond avoidance: `o`→`o` is 0.05 of expectation in A, `q`→`q` 0.10 (A) and 0.30 (B), and a `q`-initial line is followed by a `ch`-initial line about three times as often as expected in both languages. The effect is present in every section (same-glyph ratios 0.41–0.83). A letter code with word-aligned lines predicts independence here, because consecutive line-initial tokens are about nine units apart in the text. Instead: replicate with the project parser and folio bootstrap, add the statistic to the Study 3 battery, and stop describing the line start as a reset. Slot index is aligned with horizontal position only at the margin, so this may be a general "token above" effect that the data can show only there.

**2. The lead family's layout cannot be written on a justified page (`simulation/PROTOCOL.md` "Plaintexts and layout"; L35).** The simulation lets a line overshoot its capacity by part of a word, and the L35 calibration put 15,142 letters on 11,044 slots [file]. A scribe has a fixed margin. With one letter per token and no word split across lines, simulated line widths have a relative standard deviation of 0.21–0.26 and 27–31% of lines fall more than 15% short. Voynich non-final, uninterrupted lines give 0.046 (stars/recipes), 0.089 (text-only, biological), with 0.5–3.3% that short. Syllable-sized units give 0.08–0.09 and word-sized units 0.03–0.04 [calc, glyph count as width proxy]. Instead: lay simulated text into fixed widths and make line-width dispersion a held-out target. Letter units then need words split across lines, and L20 needs another explanation.

**3. Labels are reserved for after a key exists (PLAN Study 5).** They discriminate unit size now. A label is about 1.2 tokens; label tokens are as long as prose tokens (5.15 against 5.07 glyphs), 85% of label types occur once among labels and only 59% occur anywhere in prose [calc]. One-token labels cannot spell names under a letter code. Yet labels do not recur in their own page's prose more than in other pages of the same section (pharmaceutical 13 hits against 14.9 baseline, biological 30 against 31.1) [calc]. In a real herbal or antidotary the label is the name the text discusses. So labels look like rare words in form and like independent draws in use. Instead: score every generator on label length, label rarity and label-to-page recurrence.

**4. Study 3 tests one corner of F1–F6 without saying so.** Its units are single letters and random letter pairs (`generators.py`, `split_units`) [file]. A random pair is not a syllable; F3, F4 and F6 are absent, and the word-level code C4 is only a negative control. The missing bracket in L34 is the syllable. Coupling from a syllable's last letter to the next syllable's first letter is 0.18–0.20 bits for French, German and Occitan and 0.37–0.38 for Latin and Italian [calc]. Currier B's 0.21–0.22 is the undiluted French value. Syllables fail elsewhere (types per token 0.07–0.10 against 0.21–0.29; line-edge JSD 0.03–0.11), so this is not a rescue, but the bracket belongs in the ledger.

**5. L12's empty column is the least language-like number in the ledger, and it is uncalibrated.** Nothing predicts a token's last component (at most 0.011 bits) while the same predictors give 0.10–0.29 for its start and body. In words of real languages, previous-last → current-last is as large as previous-last → current-first: French 0.052 against 0.062, Latin 0.064 against 0.027, Italian 0.068 against 0.062; for syllables it is 0.03–0.10 [calc]. Agreement, rhyme and homeoteleuton guarantee this. Voynich endings therefore do not behave as inflections or abbreviated endings of words in running text, which removes F4 as stated. Instead: run the D2 matrix on every corpus at word, syllable and letter level.

**6. The French prior, and the French edge value it leans on (PLAN "Working prior", item 4; L33).** BFM normalisation splits elided clitics into tokens (`d` + `iceol`) [file]. They are 4.25% of tokens, and rejoining them, as a medieval scribe wrote them, drops the French word-level coupling from 0.062 to 0.035 [calc]. Latin gives 0.027 and German 0.028. "Currier A sits near the French value" is an artefact of editorial apostrophes. Nothing internal favours French over any other language, and the calibration in Study 3 may show the battery cannot tell languages apart. I would make Latin co-primary and add a northern Italian and an Alemannic or Bavarian practical text; reasons are in section 7.

**7. The corpora are not what such a book's plaintext looks like (`corpora/README.md`).** They are continuous prose from editions with abbreviations expanded, and the normalisation maps ſ→s, ꝛ→r and ꝯ→con [file]. Those are position-bound allographs and brevigraphs, the ordinary reason a medieval word announces its own end. L3 and L8 are compared against text from which that signal was removed. A practical book of about 1420 would also carry numerals, apothecary weights, recipe formulae (Recipe, ana, misce), Latin terms inside vernacular syntax, and often verse. Verse was deleted from the Italian corpus [file], though Macer, the Regimen Salernitanum and De balneis Puteolanis are verse. Instead: recompute L3, L8 and h2 on the diplomatic layers of ReF/ReM and COMETA with allographs and abbreviation signs kept as units.

**8. The ledger does not say where in the token the anti-linguistic statistics sit.** If plaintext lived in one slot under a free-variation layer, that slot should avoid immediate repeats. It does not: bodies alone repeat at 1.00 (A) and 0.92 (B, z −1.4) of the within-line shuffle rate, and no projection (first, body, last, drop-first, drop-last) falls below 0.92 [calc]. L27's vertical similarity is also not separated from L26's slow stream-lag excess.

## 3. Unstated assumptions

- An EVA character is a unit of the script. No graphemic analysis (complementary distribution, positional variants, ligatures) has been done beyond ch/sh.
- A between-token statistic reflects the text, not the act of writing.
- The first token of a line is text in reading order; no glyph belongs to a separately written margin column.
- Lines are capacities in tokens, not physical widths.
- The plaintext is continuous prose, and an edition's word division equals a scribe's.
- The writer is the encipherer, with no exemplar and no second pass.
- Within-line shuffles are a neutral null. They make L13–L15 blind to any process that is exchangeable within a line.
- The word space is binary; medieval spacing is graded.

## 4. New hypotheses

**H1. Opening glyphs are chosen by the nearest visible neighbour. Credence 35% as the main source of L9–L12 and L18–L20. Origin: (a), extending the project's own H10; scribal analogue (b).**
- Mechanism: the scribe composes a token's core. For its opening he picks among forms compatible with the ending just written to the left. At a line start there is no left neighbour, so he looks at the opening above and avoids it or follows a habitual sequence. Closers are free flourishes.
- Analogue: Gothic letter-form rules (round r after bows, fusion of adjacent bows) and the rubricator's habit of never repeating the colour of the previous initial.
- Materials: none. Plaintext: undetermined; tokens can then be word-sized, which fits margins and labels.
- Explains: L9–L12, L18–L20, the margin chain, L28 and L30 as habit strength per hand, part of L8. Line-initial tokens minus their first glyph are attested interior types in 72% (A) and 82% (B) of cases, against 45% and 60% for interior tokens [calc].
- Trouble: L21 needs fresh starts inside lines (a pen dip or pause); the last → body cell of L12; it says nothing about L14–L15.
- Differs from F5 and C2/C3: no key and no plaintext in the state, and the state passes down the margin, where those families reset.
- Kill: the margin chain fails replication, or the opening is as predictable from the token's own remainder as from its neighbour.
- Test: among tokens sharing a remainder, how much opening entropy does the neighbour remove (HYPOTHESES.md H10's own test, never run); then N2 on the bench with a margin rule.

**H2. Variants chosen by a person, not by dice, over a small carrier. Credence 6%. Origin: (a).**
- Mechanism: each plaintext unit has a family of interchangeable spellings. The scribe varies them by eye, perseverating on forms in view and avoiding the one just used.
- Materials: one table of unit families. Plaintext: any; letter or syllable units.
- Explains: L15, L16, L17 (B avoids the adjacent form and returns at distance two), L22, L26, L27, L29–L30 (A and B are two operators), L5.
- Trouble: my slot test found no carrier in first, body or last; margins and labels as in criticisms 2 and 3.
- Differs: C1 draws homophones uniformly and independently; N1 has no plaintext. This is N1 as the homophone selector of C1.
- Kill: no clustering of token types into at most about 60 classes gives a class sequence with repeat avoidance and held-out bigram gain in the range of planted ciphers.
- Test: C1 with recency-weighted variant choice on the bench; the class search on planted ciphers first.

**H3. Syllable-sized units with marked word-initial and word-final forms. Credence 4%. Origin: (b), syllabaries and syllable tables; PLAN's F2, never built.**
- Mechanism: syllabify; write onset sign, rhyme sign and a closer; mark the first and last syllable of each word; never split a word across lines.
- Materials: an onset table and a rhyme table. Plaintext: French, German or Occitan fit B's coupling without dilution; Latin or Italian need about 1.7 times dilution.
- Explains: L34's bracket, L20, justified margins, L8.
- Trouble: L4–L5 (three times too few types), L14–L15, labels.
- Kill: bench simulation with fixed line widths misses types per token by more than free variation can supply.

**H4. Word-level code with words transposed inside each line. Credence 2%. Origin: (b) simple transposition, (a) for the fit.**
- Mechanism: encode words by a codebook or abbreviation, then write each line's words in a fixed scrambled order.
- Explains by construction: L13–L15 (all measured against within-line shuffles), L20, L22, word-like L4–L5, labels as words, justified margins.
- Result of my check: undoing eight fixed schemes (odd/even, riffle, outside-in, fold, three-way, halves) leaves adjacent-identical ratios at 0.88–1.25. On French the same test drops from 0.95 to 0.06 when the right scheme is undone [calc]. Only a keyed permutation survives, and that breaks hand-readability.

**H5. The line-initial glyphs are a separate vertical channel. Credence 2% that it carries text; larger that it was written in its own pass. Origin: (b), acrostics and the initials column of verse manuscripts.**
- Mechanism: a column of single glyphs is written down the margin first, or added as an acrostic; each line's first word is attached to it.
- Explains: the margin chain; that the line-initial glyph does not predict the rest of its line (excess below 0.001 bits, z 0.2–0.4) [calc]; L18.
- Kill: scans show no offset, gap or ink difference between the first glyph and the rest; the sequence has no structure beyond avoidance.
- A rhyme test found nothing: the last two glyphs of consecutive line-final tokens match at 1.01–1.02 of chance [calc], so verse with preserved endings is out.

## 5. The one measurement to run next

Replicate the margin chain with the project's parser, folds and folio bootstrap, by hand and section, with the full transition table, and check on the scans whether line-initial glyphs sit in a column apart from their words. It costs about an hour.

If it replicates, the line start is not a reset and the opening glyph is at least partly a free choice. The edge gain then stops being evidence for sub-word units, the lead family must be respecified without word-aligned lines, and Study 4's solver must treat openings (and probably closers, by criticism 5) as non-emitting. If it replicates only as avoidance of identical tall glyphs, it is a collision habit; H1 keeps its margin half and H5 dies. If it does not replicate, criticism 1 falls back to an untested H10 and the letter-code reading of L20 stands, still subject to criticisms 2 and 3.

## 6. Things that look wrong

- `simulation/REPORT.md` is a draft with all results pending, although the brief calls Study 3 complete.
- PLAN item 4, "Currier A sits near the French value": artefact of split elisions (criticism 6).
- PLAN Study 2e and PROTOCOL: "reset at every line start" and "state no richer than the previous word's ending" conflict with the margin chain if it replicates.
- L35 is read as support for word-aligned letter codes, but depends on lines that overshoot by 37%.
- The diagnostics report promised a test that within-line junctions split into two classes; the Study 3 battery contains only the r_fwd / r_bwd correlations.

## 7. Recalled from published Voynich literature (origin c; keep from generator agents)

- Coupling across word breaks: Emma May Smith and Marco Ponzi published on glyph combinations across word breaks (*Cryptologia* 43(6), 2019). The line as a functional unit: Currier (1976). Line-initial words that are ordinary words plus a detachable gallows: John Grove, reported by Stolfi (Note 062), who called them "Grove words". Longer line-initial words: Elmar Vogt (2012). Vertical and rightward patterns: Patrick Feaster's essays (about 2021). A 2024 forum post comes close: voynich.ninja thread 4343 (user tavie, 8 August 2024) noted that Scribe 1 rarely stacks `o` under `o` or `q` under `q` at line start, with informal expected counts. No systematic test was found, so this result is a replication and generalisation of that observation.
- Glyph shapes resembling Latin abbreviation signs, such as the 9-shaped sign that is con- initially and -us finally, D'Imperio (1978, §4.1 and Fig. 17) compares Voynich glyphs with Latin abbreviation signs from Cappelli, including con/cum/com and -us/-os/-is. The link to the positional distribution of EVA `y` is my own; it was not found in D'Imperio.
- Milieu: the zodiac month names have been read as Occitan (Stolfi, Pelling) or French (Toresella), and as Catalan only in forum discussion; f116v and some colour notes contain German; the plant pictures have been compared with the north Italian "alchemical herbal" tradition (Toresella 1996; Segre Rutz 2000 is the standard study of that tradition but does not discuss the Voynich manuscript); the zodiac figures with zodiac cycles in south German manuscripts; architecture with north Italian or Alpine models (Zandbergen's summaries). On that evidence the order of priors is Latin, north Italian, German, Occitan or Catalan, then French.
- Tokens as numerals indexing a codebook: I attributed this to Jürgen Hermes's 2012 dissertation, which is wrong; that thesis analyses Trithemius' *Polygraphia III*, where each letter becomes one of many words. The idea is my own. It would fit labels as rare items and adjacent independence, and needs a codebook too large for the hand-operability rule.

## Citation corrections (2026-12-07)

- Smith and Ponzi reference made exact.
- The added-glyph observation is Grove's (via Stolfi), not Currier's; Vogt's finding is word length.
- Forerunner of the line-start avoidance added.
- D'Imperio's actual comparison stated; the EVA `y` link marked as the reviewer's.
- Catalan reading is a forum suggestion only; proponents named.
- Segre Rutz did not make the comparison.
- South German manuscripts, not calendars.
- Hermes attribution withdrawn.
