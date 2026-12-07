# Review from the cryptology lens

> Citations in this report were written from memory and corrected on 2026-12-07 after a source check (see [`CITATIONS.md`](CITATIONS.md)). The corrected passages are listed at the end. Nothing else was changed. Four conclusions shared by several reports were later qualified in the summary ([`README.md`, Revisions after review](README.md#revisions-after-review)); the text below still states them as the reviewer wrote them.

Source marks. [file]: read in the named file. [inference]: my reasoning. [own count]: throwaway scripts I ran read-only on `research/results/H_records.jsonl`, kept in a scratch directory outside the repository (not included in this pull request) (a1–a8.py). Own counts are plug-in mutual information minus a within-line or within-page shuffle null, not held out, without intervals or a frozen protocol. Treat them as leads to re-measure.

Study 3's `REPORT.md` still read "RESULTS PENDING" in five sections when I read it (file time 12:20). I reviewed its protocol and `generators.py`, not its results.

## 1. Verdict

The measurements are careful, and they have already excluded nearly everything a cipher clerk of 1380–1440 is documented to have built, though no file says so. The largest gap is the cryptanalyst's first question, which the project never asks directly: does any reduction of a token to a smaller symbol give a sequence with the memory of language? My quick checks find none slot by slot; the only sizeable dependence between adjacent tokens runs from one token's ending to the next token's beginning. The ledger's dependences also follow the geometry of the page (left neighbour, token above, line start above) and stop at the line break. That points to choices made while writing, which neither the simulated stream ciphers nor an HMM over French letters addresses.

## 2. Criticisms, ranked

**1. Study 4 presupposes a hidden unit sequence that nobody has shown to exist (PLAN.md, Study 4; PROTOCOL.md, targets).** If a reader can recover the plaintext unit from a token by any rule, the unit sequence carries the plaintext's adjacent information (about 0.6 bits for French letters, more for syllables or words), visible whenever the reduced alphabet is small. [own count] Adjacent-token information, real minus shuffle, A / B: gallows skeleton (44–47 classes) +0.005 / +0.009 bits; bench signs +0.003 / +0.003; gallows plus bench (about 147 classes) +0.021 / +0.050; ending group +0.029 / +0.037; opening group +0.035 / +0.055. Only ending(previous) → opening(current) is large: +0.124 / +0.247. A cipher that carries its unit in a visible slot is therefore excluded without simulation. What survives is arbitrary-table homophony with enough spellings per unit to blind the estimators. Study 3's K2 does not implement that [file: `generators.py`]: its body is a fixed function of (unit, homophone) with h ≤ 6, so body → body information in K2 output should sit near 0.6 bits, against L12's 0.118 / 0.224 [inference]. H7 scores only the cells into the last component, so body → body is not among the 19 components. Instead: run the reduction search of section 5 before Study 4, and score body → body and core → core.

**2. Nobody has read the ledger for the direction of its couplings (L9, L20, L27).** Coupling exists to the left neighbour (L9) and to the token above (L27), and is absent from line end to next line start (L20). [own count] A fourth coupling runs down the left margin. Consecutive lines' first glyphs share 0.165 (A) and 0.113 (B) bits above a within-page shuffle, about the size of L12's within-line last → first. They avoid repeating: the same-glyph rate is 0.38 (A) and 0.56 (B) of chance. Lag 2 shows nothing (A −0.005 ± 0.013, B +0.018 ± 0.009). Interior slots do the opposite: identical tokens directly above occur at 1.1–1.6 times chance, against 0.29 (A) and 0.69 (B) at slot 1. L20 survives stripping the extra line-initial glyph described under H1 (B excess 0.018 either way). A copied cipher stream has its dependences in reading order. Dependences between things that are close on the page mean the writer chose with the page in view, so part of every token is free choice. Instead: model that layer and strip it (H1).

**3. The Study 3 grid is not what a period practitioner would build (PROTOCOL.md families; PROGRAM.md period list).** C2a, C2b, C2c and C3 key each unit from the previous cipher glyph or plaintext letter. That is progressive and autokey thinking, documented in Europe only from Trithemius (progressive key, *Polygraphia*, printed 1518) and Cardano (autokey, 1550), with Bellaso's autokey in 1564; PROGRAM.md's own list bars Alberti and later. Uniform random homophone choice needs dice or cards, whereas clerks cycle through homophones or favour one. PLAN.md's F2, F4 and F6 were not simulated, and F3 appears only as negative control C5. Documented practice before 1440 is monoalphabetic substitution with nulls, a few vowel homophones and a short name list (Lavinde 1379, Mantua 1401); outside chanceries, vowel-substitution ciphers, invented alphabets (Fontana, about 1420–40, in illustrated technical books) and number-for-letter schemes (Bischoff's 1954 survey). All are in effect monoalphabetic and fall to L32 with L13–L15. Also, with independently chosen homophones the adjacent-repeat ratio of the cipher text equals that of the plaintext units whatever h is (0.03–0.09 for words, 0.67 for letters; Voynich 1.0–1.4, L15) [inference]. Only a choice that depends on what was just written can lift it. Instead: state that the text belongs to no documented European family of its time, and test cyclic and sticky homophone choice in place of further stateful variants.

**4. Labels contradict the lead family and are unused (PLAN.md, Study 5).** [own count] 753 of 883 label records are a single token, mean length 4.9 units. Under "token = one letter or pair", some 750 drawn objects each carry a label of one or two letters. Label tokens open with `o` 52% of the time (prose 21%) and with `q` 1% (prose 15.5%); a label's type occurs in the same page's prose 10.8% of the time, against 9.3% for a random other page. PLAN's Study 2 listed "label versus prose differences"; PROTOCOL's H1–H12 dropped them. Instead: score every family on tokens per label and label onset shares. Classical practice starts from cribs; the plan allows anchors only after a key exists.

**5. "A and B build tokens identically" is overstated (L29; title of commit e2d168c; PROGRAM.md's initial ledger).** [own count] On herbal pages the glyph unigram distributions differ by JSD 0.022 and the within-token bigram distributions by 0.120, against 0.006 between two herbal-A samples of B's size (`ed` 0.4 against 41 per 1,000 bigrams, `dy` 17 against 70, `ho` 76 against 12). By slot: ending group 0.143 (yardstick 0.003), opening group 0.055, gallows 0.030. A and B draw on the same glyph budget and arrange it differently, mostly at the endings. Two systems over the same subject matter are isologs. Instead: an A↔B alignment study that searches for the rewrite turning herbal A statistics into herbal B statistics. What the rewrite changes is convention; what it leaves alone is the candidate for content.

**6. The plaintext model is running literary prose (checkpoint 19; Study 4 gates).** If the book holds herbal, recipe or astrological matter, the plaintext is abbreviated, list-like and full of numerals. A correct key would then fail the French four-gram gate and the "long real French words" gate. Instead: build genre corpora in diplomatic, unexpanded transcription (antidotaries, herbals, calendar tables) and run the ledger statistics on them at word level.

**7. The nonsemantic comparators are weaker than the cipher families, and the simplest null is missing (PROTOCOL.md, N1–N3 and match rule).** N1 edits with glyphs drawn from the unigram, which breaks word grammar. N2's junction table is random, although [own count] cross-space glyph-pair preferences correlate with within-token ones at r ≈ 0.6 over 29–45 pairs (0.44–0.54 weighted by count): `y`→`a` is avoided both ways, `r`→`a` and `o`→`l` favoured both ways. Cipher families stack several layers; nonsemantic ones are scored one mechanism at a time. The match rule (Voynich value inside the replicate range) also favours families with a wide spread. Instead: add an order-3 glyph chain over whole lines with space, line start and line end as symbols. I expect it to reproduce most of the 19 components; what it misses (my guess: L16, L17, L22, L27) is what needs a mechanism.

## 3. Unstated assumptions

- The transcription's spaces delimit cipher units. Every family is built on that.
- One process produces the whole token, with no split between convention and content.
- Hand-operability is checked for the writer only. A reader must invert the system. With 7,028 types and a hapax share of 0.67–0.70 (L4, L5), a table cipher needs hundreds of spellings per letter, which nobody can look up backwards, so the homophony must be undone by rule. Criticism 1 tests that.
- A letter-level code implies about 35,000 letters, roughly 7,000 words, in a 240-page illustrated book: some 30 words per page.
- "Not excluded because the estimator is blind at this sample size" (TRIAGE.md) is treated as survival. Such a hypothesis is untested.

## 4. New hypotheses

Credences are for "substantially right". They overlap and do not sum.

**H1. A positional-form layer: opening and closing variants chosen by what is next to the pen (about 35% as a layer; it yields no plaintext by itself).** Origin: (a), with components known in the literature (section 4b).
- Mechanism: the scribe builds each token from the slot inventory, whatever its source. The opening sign follows what stands before it: after a `y` ending, `q`; after `r` or `s`, `a`; with nothing before it (a label), `o`; at a line start, one of `y d s t p` placed before a `ch`, `sh` or `o` stem, avoiding the sign that opened the line above. The closing sign is free within the closed set; at the right margin the token is shortened or closed with `m`.
- Materials: none. The model is the positional letter form (r rotunda, long and round s, Hebrew finals) extended across the word space.
- Plaintext: agnostic.
- Explains: L8; L9–L12, including why nothing predicts the last component; L18–L21; L28 and L30 (B hands apply it more strictly); label onsets; the left-margin coupling. [own count] In B, 65% of line-first tokens on continuation lines open with `y d t s p` against 12% of interior tokens; after `y d t s` the next unit is `ch` or `sh` in 36% of line-first tokens against 7% inside lines; line-first tokens are 0.42 units longer.
- Trouble: L13–L17 and L22 are untouched.
- Differs from Study 3: N2 uses a random junction table plus an overlay fitted to edge data, and C2a puts the previous ending into a key. Here one rule set, fitted on interior junctions, must predict line starts and labels.
- Kill: rules fitted inside lines fail to predict line-initial and label onsets.
- Cheapest test: build the normal form and recompute the ledger. [own count] Two crude rules already move it. Merging `q` with `o` takes B's last → first information from 0.223 to 0.165. Stripping `y d s t` before `ch sh o` takes the line-start JSD from 0.266 to 0.121 (B) and from 0.141 to 0.082 (A).

**H2. Composition of verba ignota (about 12%).** Origin: (b); the general "glossolalia" idea is (c).
- Mechanism: the author strings invented names on a syllabic template, each a variation of one just coined, as in the invocation strings of the *Ars notoria* (late 12th or early 13th century, copied into the 15th; Véronèse 2007). Each line starts afresh and closes on a cadence form. H1 sits on top.
- Materials: none. Plaintext: none, apart possibly from a stable private nomenclature in the labels.
- Explains: L4–L5, L13–L15, L17, L22, L25–L27, L31. Trouble: five hands sharing one idiom; L21.
- Differs from N1: the source is a template in the writer's head, not the page. It predicts near-repeat chains without excess exact copies at line starts, as measured.
- Kill: real verba ignota give a repeat ratio far below 1 or order gain far above 0.2 on the project's estimators.
- Cheapest test: tokenise the invocation strings of a critical edition and run the battery on them.

**H3. A private enumerative notation without syntax (about 6%).** Origin: (a) and (b); overlaps H12 in HYPOTHESES.md.
- Mechanism: the content is list-form (per plant or recipe: qualities, degrees, parts, doses). Each item is a composite sign group, class + item + grade, written in free order to fill lines, under H1.
- Materials: a personal table of some 20–40 signs per slot. Period models: Llull's letter notation for qualities and degrees in his medical works, apothecary formulae, computus tables.
- Explains: L1–L8, L13–L15, L24, single-token labels. Trouble: item–quantity alternation should show as class-level adjacency, and I find at most 0.05 bits per slot; L27.
- Differs from F4 and F6, which assume running prose; the language-model gates of checkpoint 19 and Study 4 cannot detect it.
- Kill: within one hand, no slot's distribution varies by page or section.
- Cheapest test: per-slot section information within a hand, and phrase recurrence against diplomatic recipe corpora. [own count] 0.5% (A) and 1.1% (B) of within-line token trigrams recur, against 5–7.5% for French prose in the same layout.

**H4. A left-margin channel (about 3%).** Origin: (a) and (b).
- Mechanism: the author writes the message one sign per line down the margin, by simple substitution, then fills each line with pseudo-text. Acrostics were the standard medieval concealment; Boccaccio's Amorosa visione (1340s) carries one of over a thousand letters.
- Materials: one alphabet of about 15 signs. Plaintext: at most about 4,100 letters.
- Explains: L18–L20, the longer first tokens, the margin's lag-1 coupling and repeat avoidance (French letters give 0.67 in L15), and L13–L15 as filler. Trouble: no lag-2 dependence, where vowel–consonant alternation should leave one; half the lines carry no extra sign.
- Differs from F1–F6: the line is the cipher unit.
- Kill: French letter sequences diluted to the same lag-1 information still show lag-2 information at 1,200–2,300 pairs.
- Cheapest test: run the checkpoint 19 search on the first-glyph column, with positive controls of 4,000 symbols.

**H5. Table-free arithmetic homophony (1–2%).** Origin: (b).
- Mechanism: each letter becomes its number; the scribe writes any group of valued signs that sums to it, in descending order with a terminal form; the reader adds. Al-Qalqashandi (1412), following Ibn ad-Durayhim, lists replacing a letter by two letters whose numerical values add up to it (Mrayati, Meer Alam and at-Tayyan (eds.), *Arabic Origins of Cryptology*, vol. 3, pp. 69–70).
- Materials: 15–20 valued signs. Plaintext: any.
- Explains: L1–L8; L4–L5, as the one way a reader copes with thousands of spellings without a table; L13–L14. Trouble: L15 (predicts 0.67), L6–L7.
- Differs from C1, which needs explicit tables with h ≤ 6.
- Kill and test: a search over glyph weights with positive controls. [own count] My crude hill-climb over additive weights modulo 24 found 0.03 (A) and 0.10 (B) bits between adjacent values; the B figure is junction leakage (shuffled-order control 0.02 and 0.01). I ran no positive control.

### 4b. Recalled from published Voynich literature (type c)

- Currier (1976): the line is a functional unit; in B the previous word's ending affects the next word's beginning.
- Vogt (2012): line-first words are longer. Line-final `m`, paragraph-initial gallows and `o`-initial labels are commonplaces.
- Smith and Ponzi (*Cryptologia* 43(6), 2019) studied glyph combinations across word breaks; H1's junction rules overlap with their material.
- Timm and Schinner's self-citation (already N1); Kennedy and Churchill's glossolalia (*The Voynich Manuscript*, 2004; behind H2).
- Marginal glyph columns on f49v and f76r are often cited as key-like. A 2024 forum post comes close: voynich.ninja thread 4343 (user tavie, 8 August 2024) noted that Scribe 1 rarely stacks `o` under `o` or `q` under `q` at line start, with informal expected counts. No systematic test was found, so this result is a replication and generalisation of that observation.

## 5. The one experiment

Run a reduction search for a hidden sequence. For Voynich A and B, find the many-to-one map from tokens to K classes (K from 8 to 512, exchange clustering as in class-based bigram models) that maximises held-out adjacent-class information, with folio folds and shuffled-order refits as the null. Run the same on French words, French letters, the Study 3 cipher outputs (whose truth is known) and the glyph-chain null. Add constrained maps: slot deletions, glyph merges, additive weights.

- The Voynich curve stays at junction level (about 0.1–0.25 bits) with classes defined by edge glyphs, while the cipher simulations reach 0.5 bits or more. Then no plaintext unit sequence sits at token adjacency. Study 4 is cancelled for every family at once, and effort moves to H1's normal form, H2–H4 and the nonsemantic generators.
- The Voynich curve reaches 0.4 bits or more on classes that edges do not explain. Then the classes are the cipher symbols, and classical homophone merging followed by substitution solving applies directly.
- The simulations cannot be separated from the nulls. Then the method has no power at 34,000 tokens, and neither side of the French question should claim support from adjacency statistics.

## 6. Things that look wrong

- The headline "A and B differ only between words" does not hold for the glyph sequences themselves (criticism 5). L29 carries the caveat; the summaries drop it.
- PROGRAM.md lists Alberti-type and later devices as unavailable, while four of five Study 3 cipher families use keying of that later kind (criticism 3).

## Citation corrections (2026-12-07)

- Progressive key is Trithemius' (1518); Bellaso's 1553 cipher is phrase-keyed, his autokey is 1564.
- *Ars notoria* dated; the *Liber iuratus* removed, since no source confirms it contains strings of unknown words.
- The abjad-sum technique is confirmed in Ibn ad-Durayhim's treatise; source changed from Kahn to Mrayati et al.
- Smith and Ponzi volume added.
- Kennedy and Churchill reference added.
- Forerunner of the line-start avoidance added.
