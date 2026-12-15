# Codicological review of the Voynich research programme

> Citations in this report were written from memory and corrected on 2026-12-07 after a source check (see [`CITATIONS.md`](CITATIONS.md)). The corrected passages are listed at the end. Nothing else was changed. Four conclusions shared by several reports were later qualified in the summary ([`README.md`, Revisions after review](README.md#revisions-after-review)); the text below still states them as the reviewer wrote them.

Reviewer lens: codicology and palaeography. 2026-12-07.

How to read the sourcing. "[file]" means I read it in the repository. "[mine]" means a quick measurement I made with my own scripts on `research/results/H_records.jsonl` and `resources/LSI_ivtff_0d.txt`, written only to a scratch directory outside the repository (not included in this pull request) (m1.py to m13.py). These use plug-in mutual information minus a shuffle null, not the project's held-out estimator, and nobody has validated them. One sanity check: my last-token-to-next-line-first-token coupling is 0.003 (A) and 0.013 (B) bits, which agrees with L20. "[inference]" is my reasoning. `research/simulation/REPORT.md` still said "RESULTS PENDING" in every results section when I read it, so on Study 3 I review the protocol only.

## 1. Verdict

The project is building a trustworthy exclusion list, and its habit of freezing protocols is sound. Its weak point is that it treats the manuscript as a one-dimensional token stream poured into lines, and then asks a cipher (letters as tokens, lines ending at plaintext words) to explain the line facts. The page contradicts that reading: token form depends on the line above, on drawing gaps and on the room left before an obstacle, so part of every line was decided at the moment of writing on this page. The largest thing missing is the vertical dimension. The opening glyph of each line is strongly coupled to the opening glyph of the line above, and no family in Study 3 can produce that.

## 2. Criticisms, ranked

**1. "The line resets" (L20; PROTOCOL, "reset at every line start").** L20 is correct for last token to next first token. But the first glyph of a continuation line depends on the first glyph of the line above: 0.20 bits in A and 0.10–0.12 in B, real minus shuffle, z about 20 [mine]. That is the size of the within-line edge coupling the project has spent six studies on (0.11 A, 0.22 B), and A and B are inverted. The form is avoidance: consecutive lines open with the same glyph at 0.40 (A) and 0.57 (B) of the chance rate (z about −9), with no deficit and no periodic peak at line lags 2–10 (ratios 0.97–1.19), so there is no cycle. It holds in hands 1, 2 and 3 (0.41, 0.52, 0.55) and in herbal, biological, pharmaceutical, cosmological and text pages; it is weak in the stars section (0.80) and hand X (0.85). Some off-diagonal preferences agree between A and B (after a q-line a c-line at 3.1 and 3.2 times chance; q and t avoid each other in both orders). The effect reaches the second glyph of the opening token (0.12, 0.08 bits) and stops there: the second token's opening gives 0.007 and 0.044. Every Study 3 cipher family sets the state to 0 at line start, the overlay draws line openers independently, and N1 copies from the line above, which predicts the opposite sign. Do instead: replicate under a frozen protocol, add a ledger entry, add the statistic to the bench, and let the line-start state of the C2 families come from the line above.

**2. Line effects read as plaintext word boundaries (`letter_stream/REPORT.md`; PLAN Study 2d).** Four page-level facts speak against it [mine]. (a) Coupling is mostly lost across a drawing inside a line: 0.02 (A, 534 junctions) and 0.08 (B, 211) against 0.11 and 0.23; the project's own figure is 0.023 [L20]. A letter cipher would need the scribe to reach a plaintext word boundary at every plant stem. (b) Tokens after a gap have a shifted opening distribution (JSD to interior 0.09 and 0.15, sampling baseline 0.006 and 0.013): more y and d, almost no gallows. (c) Final `m` marks the end of the line as a unit: 13.6% / 19.7% of line-final tokens at the margin, 9.7% / 11.8% where a drawing ends the line, 2.5% / 2.9% before a mid-line gap, 1.9% / 0.6% inside lines. (d) Line openers are often an ordinary word with a glyph added: for y-initial openers the whole token is an attested interior type in 28–36% of cases against 58–65% for interior y-tokens, while the remainder after removing y is attested in about 75%. Bases that can take a y/d/s/o/t prefix carry one in 73–74% of cases at line start and 37–38% inside lines (rough definition). Do instead: treat line effects as an inscription layer that every family receives. Decision 4 of the protocol allows the overlay only for nonsemantic families, which makes cipher families pay for something a scribe adds.

**3. Study 3 tests one idea five ways (PROTOCOL families; PLAN F1–F6).** C1–C3 are all letter-level homophonic codes; F2, F3, F4 and F6 from PLAN were never simulated; C4 is a word code used only as a negative control and without the overlay. The codeword layer samples from a trigram model of Voynich tokens, so no family explains word construction (L1–L8); it is copied in. Layout is by token count, so no simulation can show length responding to space. Do instead: add a word-level family with the inscription layer, and a transposition family (card 4).

**4. Two cheap statistics that separate "token = letter" from "token = word-like" are absent from the 19 components.** Page burstiness: same-type pairs fall on the same page 1.3–1.9 times as often as under shuffles within section or within quire, in every frequency band, in A and B [mine]. A stateless or line-resetting letter code predicts about 1. Labels: 753 of 883 label records are a single token; 1,021 label tokens have 747 types; 41% of label tokens never occur in prose (14% of prose tokens are hapaxes); 52% open with `o`; mean length 5.15 against 5.07 [mine]. Under the lead family a jar or star label spells one or two letters. PLAN's Study 2 promised "label versus prose"; Study 3 dropped it.

**5. Tokens are treated as fixed units; the scribe treated them as elastic.** Line-final tokens are shorter than interior ones (4.61 against 4.78 in A and 5.16 in B), tokens before a drawing shorter still (4.2–4.5), and among attested types line openers in B are not longer than interior tokens (4.86 against 4.90) [mine]. A pre-existing stream broken where it stops fitting predicts openers about 0.5 glyphs longer and unbiased final tokens [inference, renewal argument]. So the end of the line was fitted. This needs measured line widths from the scans; glyph counts are a poor proxy and my direct fit test was inconclusive.

**6. "A second transliteration is needed" (TRIAGE measurement 6; PLAN parallel workstream).** The archive already holds column-aligned readings by F (4,635 loci), C (2,684), U (1,997) and V (1,979). Of 17,504 H spaces that another reader covers, 1,038 (5.9%) are disputed, and coupling across disputed spaces is 0.42 bits against 0.18 for agreed ones [mine]. The edge coupling therefore survives on agreed spaces, which is good news for L9, and disputed spaces are a distinct class (mostly after l, r, y and before a, o) that should be a stratum.

**7. "A and B differ only between words" (L29–L30; commit e2d168c; PLAN Study 2e decision).** L29 compares entropies, lengths and type ratios. The report's own limits say glyph frequencies were not compared, yet the plan fixes "one word-construction layer". With criticism 1, the contrast looks like which neighbour the opening answers to: A the line above, B the token to the left. Hand is nested in language (L28), so this may be two training traditions inside one workshop. Replace the binary strata with a seriation of leaves by vocabulary and by the two couplings.

**8. Units of production.** Folds and bootstraps group by folio; L23 tabulates quires. Sheets were written before they were bound, and L38 already shows quire, hand and section are inseparable. The page-counter and period tests (L25, L26) do not depend on page order [inference]; the quire table and any future cross-page drift analysis do.

## 3. Unstated assumptions

- The token sequence existed before the page and the page is a container. Criticisms 1, 2 and 5 contradict this for line openings, line endings and gaps.
- Context means the previous token. The page offers a second neighbour, the line above.
- A token splits into first component, body and last component. The cross-token dependence fits "optional prefix plus base" better: given the rest of the token, the previous ending predicts a substituted first glyph by only 0.02 / 0.04 bits (of 0.10 / 0.22 unconditional), but predicts presence and identity of an added prefix by 0.14 / 0.18 bits out of 1.2 [mine, rough families].
- Normalised editions are fair comparators for a stroke-level transliteration. A diplomatic transcription of a medieval manuscript, with abbreviations, positional letter forms and line-end suspensions, would give different values for L2, L3, L8 and L18. No such corpus is in `research/corpora/`.
- The scribes' role is never asked: encipherers who knew the system, or copyists of an exemplar. Three hands showing the same margin behaviour means either a taught convention or that each scribe produced the openings while writing.
- Hand-operability is defined for a cipher clerk with tables. Scribal habit costs nothing per token and is absent from the rule.
- The French prior rests on month names added later (PLAN says so). Nothing in the layout evidence bears on the author's language.

## 4. New hypotheses

**Card 1. Inscription layer: answer the neighbour, close the line. Credence 0.45 that this layer exists and carries most of L9–L12 and L18–L21. Origin (a), with (b) for the precedents.**
Mechanism. The scribe has the next base word in mind, from whatever source. (1) At a line start he looks at the opening directly above and chooses a different opening, often by adding one of y, d, s, o, t. (2) Inside a line he adds or omits a short prefix (q, o, y, d, s, l) according to how the previous token ended. (3) After a drawing he restarts as at a line start, without gallows. (4) He shortens the last token to fit and closes the line with a terminal form (m, g). (5) On the first line of a paragraph, with clear parchment above, he uses tall forms: p and f make up 2.5–2.8% and 0.8–1.0% of glyphs there, excluding the first token, against 0.2% and 0.07% elsewhere [mine].
Precedents (b): Gothic positional letter forms (round r after bowed letters, final s, v initial and u medial), enlarged line-initial letters, alternating initials, heavier suspension at line ends, elongated ascenders on top lines.
Materials: none beyond training. Plaintext: undetermined; any information sits in the base.
Explains: L10–L12 (openings bound, endings free), L18–L19, L20, L21 in part, L8 in part, L27, L28 and L30 as different weights per hand, and the margin, gap and length facts above. Trouble: L13–L15 and L5 are untouched; the shared q→c preference across hands needs a taught rule.
Difference: H10 and N2 are horizontal only; C2a makes the same link a cipher state and resets it each line. With no plaintext, this is a generator unlike N1–N3 (a comb: a chain down the margin, a chain along each line, and local reuse of bases).
Kill: the margin avoidance vanishes in the F or C readings, or collapsing prefix families leaves the edge gain unchanged.
Cheapest test: bench generator = N2 plus margin chain plus optional prefixes; score with the new margin statistic and the gap strata.

**Card 2. Homophones resolved by eye. Credence 0.06. Origin (a).**
Mechanism: a verbose letter or letter-pair code as in C1, but the scribe, not dice, picks each homophone and prefix. He reuses forms visible nearby, avoids the form above at line start, and picks short forms near an obstacle. Materials: one table of bases per letter. Plaintext: short captions; at one letter per token a herbal page holds about 20 words [inference].
Explains: what card 1 explains, plus burstiness through local reuse and L15. Trouble: labels (one token cannot name a plant); L5 unless bases are improvised.
Difference: C1–C3 choose homophones at random or by rule and cannot respond to the page.
Kill: the number of distinct bases after removing prefixes and terminals keeps growing like L5.
Test: type-growth curve of prefix-stripped bases; C1 on the bench with a locality-biased chooser.

**Card 3. Sparse payload, elastic filler. Credence 0.04. Origin (b) for nulls in chancery ciphers around 1400 and for acrostic and intextus devices; (a) for the application.**
Mechanism: the scribe places one meaningful token at a fixed place in each line and fills the rest with improvised word-forms until the line is full, so line length can follow any drawing. Materials: a small code list. Plaintext: about 4,100 units, roughly a dozen words per plant.
Explains: L13–L15, L19 (only edge tokens are a distinct population), line-end fitting, L22, burstiness, the absence of visible correction. Trouble: about 75% of prefix-stripped openers are ordinary interior types, so payload and filler would share a lexicon.
Difference: no family in the plan has nulls as the majority.
Kill: prefix-stripped openers match interior tokens in type distribution and show no sequence structure down the page.
Test: both checks need only existing data.

**Card 4. Transposition of word-like tokens within the line. Credence 0.04. Origin (b): reversed and transposed writing are documented medieval scribal devices; (a) for the line as the unit.**
Mechanism: take the words that will fit one line; write them in a rule-changed order, for example every second position first and the gaps afterwards. Materials: none. Plaintext: words in some word-level notation; labels are untouched single words.
Explains: L13–L15 (order exchangeable within a line, cohesion kept), L16–L17 and the even-lag excess in `key_structure` P2, L22, burstiness, labels. Trouble: B's similarity at distance 3 is no lower than at 4; the edge coupling still needs card 1.
Difference: the plan has no transposition above the glyph level (H8 was within words).
Kill: French words permuted within lines on the bench keep a repeat ratio far below 1, or no rule from a small family raises the held-out whole-token order gain on the real text.
Test: C4 plus a permutation step; a map of which slot pairs within a line share most information.

**Card 5. Margin acrostic. Credence 0.02. Origin (b).** The line-opening glyphs read downward as the message. The lag-1 avoidance resembles letter sequences (French letters give 0.64–0.67 on the project's own statistic, L15). My check found only first-order structure: second-order information 0.04 bits, and no excess of shared 4-grams across pages over a first-order chain. I list it because the archive transcribes explicit single-glyph columns as labels on f49v, f66r and f76r, which shows the makers did write one glyph per line beside text.

About half my credence is that nothing readable lies under the layer of card 1.

## 5. The experiment I would run next

One frozen "page geometry" study on existing data, in two steps. First replicate the margin coupling, the gap strata and the prefix-family test with the project's held-out estimator, on H and on the F and C rows. Then peel: collapse prefix families, drop the first and last token of each line, and recompute L9, L13–L15 and page burstiness on what remains.

- Margin coupling replicates and the peeled text still has weak order and chance-level repeats (my quick check found the repeat ratio unchanged after removing first glyphs: 1.15 A, 0.99 B). Then the between-token facts are an inscription layer over an exchangeable base. The letter-level families lose the fact that motivated them, Study 4 on the raw token stream is not justified, and cards 3 and 4 or a generator are next.
- The peeled text gains order and starts avoiding repeats. Then a word-like base exists; rerun the checkpoint 19 logic at word level on the peeled text.
- The margin coupling fails to replicate. Then criticism 1 falls and the line-reset reading of L20 stands.

## 6. Things that look wrong

- The Study 3 report has no results yet, although the brief called the study completed.
- The summary "A and B differ only between words" (commit e2d168c, the checkpoint 30 row of `research/README.md`, PLAN) is stronger than `key_structure/REPORT.md` supports.
- TRIAGE and PLAN say space predictability and sensitivity checks wait for a second transliteration; four partial ones are in `resources/LSI_ivtff_0d.txt`.
- TRIAGE item 2 planned order and repeat statistics on token bodies; `diagnostics/REPORT.md` does not report them.

## 7. Recalled from published Voynich literature (type c; keep from generator agents)

Written from memory and checked afterwards against sources (see `CITATIONS.md`). Currier (1976) called the line a functional unit and defined A and B from word-internal habits, which is why I doubt criticism 7's target claim. Lisa Fagin Davis (*Manuscript Studies* 5(1), 2020) attributes five scribes; in her 2022 conference keynote she states, crediting Currier, that in the herbal quires scribal work varies by bifolium, with exceptions. That is the basis of criticism 8; the "mixed" quires in PLAN's table would then be nested A and B sheets. The concentration of p and f on paragraph top lines was noted by D'Imperio (1978); Philip Neal's name attaches to "Neal keys", gallows words on paragraph top lines, named by Nick Pelling. John Grove observed that many lines begin with a detachable gallows ("Grove words", Stolfi Note 062). Emma May Smith and Marco Ponzi (*Cryptologia* 43(6), 2019) described structured glyph combinations across word breaks. Elmar Vogt (2012) reported long first words, a shorter second word, and length falling along the line. Patrick Feaster has written on left-to-right and top-to-bottom gradients. Montemurro and Zanette (2013) reported topical clustering of words. Timm and Schinner's self-citation model is already in the plan. A 2024 forum post comes close: voynich.ninja thread 4343 (user tavie, 8 August 2024) noted that Scribe 1 rarely stacks `o` under `o` or `q` under `q` at line start, with informal expected counts. No systematic test was found, so this result is a replication and generalisation of that observation.

## Citation corrections (2026-12-07)

- Section note updated.
- Davis: bifolium finding is from her 2022 keynote, herbal quires, credited to Currier.
- p/f pattern credited to D'Imperio; Neal and Grove attributions made precise.
- Smith and Ponzi venue added.
- Vogt finding stated exactly.
- Forerunner of the line-start avoidance added.
