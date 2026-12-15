# Contrarian review: is this an enciphered text at all?

> Citations in this report were written from memory and corrected on 2026-12-07 after a source check (see [`CITATIONS.md`](CITATIONS.md)). The corrected passages are listed at the end. Nothing else was changed. Four conclusions shared by several reports were later qualified in the summary ([`README.md`, Revisions after review](README.md#revisions-after-review)); the text below still states them as the reviewer wrote them.

Sources. I read README, CONTRIBUTING, LEDGER, PLAN, PROGRAM, the Study 3 protocol, report and `generators.py`, both ideas files and the reports of Studies 2–2e. `simulation/REPORT.md` still says "RESULTS PENDING" in every results section, so I reviewed Study 3's design, not its outcome. Statements marked **[probe]** come from my own read-only scripts over `research/results/H_records.jsonl` (kept in a scratch directory outside the repository, not included in this pull request). They are exploratory, plug-in, unvalidated and use basic EVA, where `s` covers s-/sh- and `c` covers ch-. Everything else is quoted from a file or marked as inference.

## 1. Verdict

The measurement work is sound and is heading somewhere, but not where the plan points. Read together, the ledger describes a text that is close to exchangeable within a line (L13–L15, L17), built from one rigid token grammar (L1–L8, L29), and organised by the line and the page (L18–L22, L27), which is the profile a letter or word cipher of running prose is least able to give. The biggest gap is that no planned study can move the prior on "language-bearing stream or not": the update rules only rank French against other languages, and the nonsemantic comparators in Study 3 cannot win as built. The second gap is vertical structure: the battery has no vertical component, and my probe finds a strong one at the left margin.

## 2. Criticisms, ranked

1. **No update rule for the main question, and weak nulls** (PLAN "Rules for updating the French prior"; PROTOCOL "Outcomes", N1–N3). From `generators.py`: N3 builds every token from a table of H = 20 or 40 rows, so it has at most 40 token types and fails the types-per-token gate by construction. N1 edits tokens with glyphs drawn from the unigram at random positions, which breaks the token grammar. N2's junction table is random. No composite is run, and there are 26 nonsemantic configurations against 430 cipher ones. Instead: add a fitted descriptive generator (part inventories, junction term, vertical copying, line frame) as the null every cipher must beat, and write update rules for "stream cipher versus not".

2. **The line-start effect is treated as horizontal; the battery has no vertical statistic** (PROTOCOL H1–H12; L18, L27; Study 2d reading b). **[probe]** Within paragraphs, consecutive continuation lines avoid the same first glyph. The match ratio against a within-paragraph shuffle is 0.40 in A (1,355 lines, z ≈ −9) and 0.55 in B (2,221 lines, z ≈ −9), and 0.32–0.69 in every section and hand group with 150 or more lines. In A, o-after-o occurs 2 times against 39.6 expected and q-after-q 3 against 28.3. The second token's first glyph (0.95 / 1.12) and the line-final glyph (1.10 / 1.01) show nothing. French poured into lines gives 0.98 (letters as tokens) and 1.04 (words). So the margin glyph is chosen with reference to the line above. "Lines start at plaintext word starts" cannot produce that. Stripping the first glyph from a line-initial token leaves a frequent prose type (20 or more occurrences) in 51% (A) and 59% (B) of cases, against 35% and 44% for interior tokens. The margin glyph predicts nothing about the third token or the line end. Instead: freeze a vertical battery (section 5).

3. **Random homophony cannot repair the repeat ratio** (PLAN Study 2d lead family; C1, C2b; L15). Inference: if homophones are chosen independently, the probability of an identical adjacent pair and its shuffle expectation both shrink by the same factor, so the ratio stays at the plaintext unit's value. L15 gives 0.64–0.67 for French letters against 1.00 [0.88, 1.14] in B. Only state-dependent selection, nulls or copying can raise it. Instead: derive on paper which components each family can reach before reading the grid, and treat H4 as a gate.

4. **Labels and plaintext length contradict the lead family** (PLAN F1; L10). **[probe]** Of 861 non-empty label records, 734 are one token. Under F1 each would spell one or two letters. Of those single tokens, 48% are types that never occur in prose, 58% begin with `o` (prose: 21%), and 2% belong to the 30 most frequent prose types, which cover 25% of prose. Labels are not draws from a letter-codeword inventory. Inference: F1 also makes the whole book about 34,000–45,000 letters, some 100 letters per herbal page. Instead: make label behaviour a held-out target and state the implied plaintext length on every family card.

5. **The codeword layer is borrowed from the manuscript** (PROTOCOL "Codeword layer"). K1 and K2 sample codewords from the stratum's own glyph model, so every cipher inherits L1–L3, L8 and component H12. The token grammar, the most distinctive fact in the ledger, is assumed and never explained. K2 also draws head and tail at random per occurrence, which concedes that about two glyphs in five carry nothing. Instead: require each family to produce codewords from a stated hand rule and score the grammar as held out.

6. **Study 4 presumes sequential information the ledger does not show** (PLAN Study 4). A letter-state HMM needs roughly 0.6 bits per unit of sequential dependence (L35: 0.61–0.65 for French letters). The whole-token estimator finds +0.09 / +0.19 bits per token (L14), mostly in the junction, and **[probe]** one correspondence-analysis axis carries 0.55 (A) and 0.65 (B) of that junction table's inertia, a rule close to two classes. Positive controls built from families that miss L14 and L15 do not license the solver. Instead: gate Study 4 on H2 and H4 both matching.

7. **All comparison plaintexts are running prose** (PLAN "Comparators"). **[probe]** At 11,000–23,000 words, Latin, French, Italian and German all give a top-10 share near 0.24 and an adjacent-repeat ratio of 0.02–0.10, so the L4 and L15 mismatch is not specific to French. No list-like text has been scored: antidotary recipes, synonym lists, tables, litanies. Instead: add one such corpus before concluding anything about word-level readings.

8. **PROGRAM personas are nearly all cipher designers.** Add a compiler of tables, a cantor, a charm writer, a visionary inventing a tongue, and a maker of a book for sale. The no-published-theories rule also keeps the best documented null (self-citation) from being implemented faithfully; let the builder, not the generators, read it.

### The alternatives in my brief

| Alternative | Supported by | Contradicted by | Can the plan detect it? |
|---|---|---|---|
| Procedural, nonsemantic | L13–L15, L17, L22, L26–L27, margin probe | L21 needs a story; labels form a distinct vocabulary | Only through N1–N3, which are too weak |
| Constructed or classificatory language | L1–L6, L8, L29, label probe | L20 and the margin probe need an overlay | No; TRIAGE deprioritised it |
| Numbers or tables as words | L13–L15 | L7 (runs are not counts), L6, L12 (first→first is the weakest cell, yet table neighbours share leading parts) | No |
| Sparse steganography | Low sequential information, edge-only line effects | Nothing aggregate; a slot carrier was already weakened (TRIAGE, H11) | No |
| Word-preserving disguises (padding, pig-Latin types, in-word anagrams, invented orthography) | L1–L3 only | L13–L15: any per-word transform keeps word order and repeat avoidance | Yes, C4 shows it |

"Decipher or translate" is not yet a well-posed aim. A well-posed one is: identify the production procedure, then bound how many bits per token remain unexplained by layout, copying and junction context. Translation becomes a goal only if that residue shows structure.

## 3. Unstated assumptions

- The text is a linear stream wrapped at the margin. L20, L22, L27 and the margin probe say the line and page shape it. **[probe]** The loss of coupling at line breaks is not an edge-glyph artefact: in B, penultimate glyph → next line's second glyph gives 0.002 bits against 0.16 within lines.
- Every token carries plaintext.
- The plaintext is prose.
- A match on 19 summary statistics identifies a mechanism, although several are inherited from the fit layer.
- Takahashi's spaces are the unit boundaries (L37 says so; the plan still builds on tokens).
- Hand-operability means a cipher clerk's effort. A procedure with no lookup at all is cheaper than any family tested.

## 4. Hypotheses

Probabilities are my credence that the card is substantially right. Origins: (a) my reasoning from the ledger and probes, (b) documented historical practice, (c) published Voynich literature, listed separately below.

### Card 1. Page-driven composition with a junction habit (non-linguistic), 35%. Origin (a), built on a (c) base.

- Mechanism: (1) the scribe has learned a token grammar of head, body and tail. (2) He opens each line with a token whose first glyph differs from the one above. (3) For each further token he takes one visible above or earlier in the line (in B, not the one just written), changes one part within the grammar, and picks the head that habitually follows the tail just written. (4) Near the margin he closes with a terminal form.
- Materials: none beyond a seed page.
- Purpose: a book that looks learned.
- Explains: L1–L8, L13–L15, L17, L20, L22, L26–L30 (one grammar, scribe-specific junction habit), the margin probe.
- Trouble: L21; L5 needs steady innovation; the o-initial label vocabulary; five hands sharing one grammar.
- Differs from N1: grammar-preserving edits, a junction term, a margin rule.
- Kill: a stream-wrapped family reproduces the vertical statistics.
- Test: build this composite on the bench and score it with the vertical battery.

### Card 2. Records in a classificatory notation (content, but no sentences), 8%. Origin (a) and (b): Galenic qualities and degrees, Lullian combination; ancestor under (c).

- Mechanism: (1) the author keeps tables of class heads, roots and grade endings. (2) For each depicted object he writes attribute tokens in any order, run on to the margin. (3) Labels are name tokens. (4) A connective head is selected by the previous tail.
- Materials: a few hundred roots on a bifolium.
- Plaintext: properties and recipes, with Latin technical terms behind the roots.
- Explains: L1–L6, L8, L13–L15, L17 (item and quantity alternating in B; ten types carry two thirds of the excess), L24, L29, the label probe.
- Trouble: L7, L20 and the margin probe need an overlay; no close parallel before 1440.
- Differs from F6: there is no prose underneath.
- Kill: label types are no more frequent in their own page's prose than in matched pages.
- Test: that label-to-page binding, with a matched-page null.

### Card 3. Sparse carrier among token-level nulls (hides language), 4%. Origin (b): null signs in Italian chancery ciphers around 1400; (a) for the rest.

- Mechanism: (1) a short text is enciphered with one table into tokens. (2) One carrier is placed at a rule-defined position (every k-th token, the token after a marker head, the second token of a line). (3) All other tokens are made as in Card 1.
- Materials: one table, one rule.
- Explains: everything Card 1 does, the low sequential information, and why the book exists.
- Trouble: no aggregate statistic can contradict it.
- Differs: F3's nulls are glyphs; every Study 3 family makes every token carry.
- Kill and test: freeze a list of at most 30 positional and marker rules, extract each subsequence, and compare its repeat ratio and order gain with random subsequences of equal size. Calibrate on nonsemantic output with French carriers planted at 5–20%.

### Card 4. The margin column is an acrostic or index (hides language), 2%. Origin (b): acrostic signatures; (a) from the probes.

- Mechanism: the scribe prefixes one glyph of a vertical text to the first token of each line; the body is anything.
- Plaintext: about 4,100 glyphs over roughly ten symbols, so many-to-one.
- Explains: L18–L19, the detachable prefix, and a match ratio of 0.40–0.55 (inference: letters of a text rarely double; L15 gives 0.64–0.67 for French).
- Trouble: `o` and `q` almost never repeat while `s` does; a visual variation rule (Card 1) is simpler.
- Kill: held out, an order-1 model of the margin sequence does no better than "no immediate repeat", or transition preferences (A: o→q 74 against q→o 42) differ by hand.
- Test: exactly that comparison.

### Card 5. Line-scrambled word code (hides language), 2%. Origin (a). Strains the hand-effort rule.

- Mechanism: (1) prose is cut into line-sized clauses. (2) Each word is replaced by a systematic codeword, with several for frequent words. (3) The clause's codewords are written in a changed order. (4) The head variant follows the previous tail.
- Materials: a codebook of several thousand entries.
- Explains: L13–L15 exactly (a text that is its own within-line shuffle gives repeat ratio 1), L4, L5, L20, L22.
- Trouble: L17, near-repeats, codebook size.
- Differs from C4, which keeps word order.
- Kill and test: line-bag cohesion, the held-out gain in predicting a token from the other tokens of its line against those of the neighbouring line, compared with C4 output shuffled within lines. This bounds every transposition idea at once.

I also tested and dropped one idea: lines as verses. **[probe]** Line-final glyphs of consecutive lines match at about the chance rate (ratios 1.00–1.10, none significant), so there is no rhyme, and tokens per line vary widely (A 7.2 ± 3.0, B 9.5 ± 2.4), so there is no fixed count.

### Recalled from published Voynich literature (c)

- Timm and Schinner's self-citation is the copying step of Card 1.
- Currier (1976): the line as a functional unit, and word endings affecting the next word's start in B.
- Friedman and Tiltman's synthetic-language view is the ancestor of Card 2.
- Stolfi's layered word grammar underlies head, body and tail.
- An extra glyph on line-initial words: John Grove's detachable gallows (Stolfi, Note 062), Timm (arXiv:1407.6639, 2014) on lines starting with `y`, `o`, `d`, `s`, and Pelling (ciphermysteries.com, 2022). On the vertical no-repeat pattern of criticism 2: A 2024 forum post comes close: voynich.ninja thread 4343 (user tavie, 8 August 2024) noted that Scribe 1 rarely stacks `o` under `o` or `q` under `q` at line start, with informal expected counts. No systematic test was found, so this result is a replication and generalisation of that observation.
- Detached single-glyph columns on a few pages (f49v, f66r and f76r; documented on voynich.nu and in Stolfi's notes) bear on Card 4.
- Greshko's Naibbe cipher (*Cryptologia*, online 2025, doi:10.1080/01611194.2025.2566408) has public Python implementations (GitHub greshko/naibbe-cipher) and its original spreadsheets on Zenodo (doi:10.5281/zenodo.16415087). PROTOCOL decision 6 says the tables are not public. Whether the article itself prints them could not be checked.

## 5. The one experiment

Freeze a vertical battery and run it on the manuscript, on regenerated Study 3 texts from every family, and on Card 1's composite. Components:

- margin-glyph match ratio at lags 1–6;
- an order-1 model against a no-repeat-only model of the margin sequence;
- identity and similarity to the token above, with intervals;
- the same after deleting each line's first glyph.

Any encoding of a wrapped stream predicts ratios near 1, as French did. Outcomes:

- **The effect stays confined to the margin glyph.** It is an overlay. Strip it, rerun L9–L22, and the cipher programme continues with one fewer thing to explain.
- **Vertical dependence persists across the line.** Production is page-driven, every C family fails by construction, and effort should move to Cards 1–3.
- **The margin sequence has structure beyond no-repeat.** Card 4 earns a real test.

## 6. Things that look wrong

- `simulation/REPORT.md` is a draft with no results, although the brief calls Study 3 complete.
- N3 cannot exceed H token types (criticism 1). This follows the protocol, so the defect is in the design, not the code.
- `letter_stream/REPORT.md` says 0.66 bits for French letters in its summary and 0.609 / 0.648 in its table. Its table gives a line-end JSD of 0.233 where L35 gives 0.232.

## Citation corrections (2026-12-07)

- Line-initial extra glyph attributed; forerunner of the vertical avoidance added.
- Glyph columns confirmed.
- Greshko tables: public implementations and spreadsheets confirmed.
