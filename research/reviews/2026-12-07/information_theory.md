# Review: information theory and generative models

> Citations in this report were written from memory and corrected on 2026-12-07 after a source check (see [`CITATIONS.md`](CITATIONS.md)). The corrected passages are listed at the end. Nothing else was changed. Four conclusions shared by several reports were later qualified in the summary ([`README.md`, Revisions after review](README.md#revisions-after-review)); the text below still states them as the reviewer wrote them.

Tags: [L#] is a ledger entry, [inference] is my reasoning, and [scratch] marks my own exploratory computations on `research/results/H_records.jsonl` (prose, strict Currier A/B, basic EVA) with permutation nulls but no frozen protocol, validator or multiplicity control. Scripts and outputs are in a scratch directory outside the repository (not included in this pull request). Nothing in the repository was changed.

`research/simulation/REPORT.md` still read "RESULTS PENDING" in every results section when I read it, so my comments on Study 3 concern its design, not its outcome.

## 1. Verdict

The measurements are careful, and the ledger read as a whole says something the plan has not absorbed. A token carries about 10 bits [scratch]; the previous token explains 0.1–0.3 of them [L9, L14], the rest of the page under 0.11 and the line almost nothing [scratch]. Language under any code that maps units to tokens one-to-one or one-to-many keeps far more sequential redundancy and avoids immediate repeats [L14, L15, L36]. So "which cipher of French?" comes second to "where in this text could sequential plaintext sit at all?". The biggest gap: nothing separates the glyph choices a scribe made freely, in reaction to what was already on the page, from features that could carry a message. The project's main statistic, the edge gain, probably measures the first kind.

My credence that no natural-language plaintext is recoverable from token order: about 55%.

## 2. Criticisms, ranked

**1. Edge gain and line effects are treated as cipher signatures** (PLAN.md, "What the results so far imply" items 2 and 5; Study 3 components H1, H3, H5, H11). The ledger already points to a writing-time layer: line effects sit on the first and last token only [L19], coupling stops at line breaks [L20], labels have none [L10], and A and B differ here, with hand nested in language [L28, L30]. Four scratch results sharpen this:

- Given a token's first glyph, the previous ending says little about the rest. In B, I(previous last; first) is 0.200 bits above its permutation null, first two glyphs 0.219, body given first 0.043 (A: 0.082, 0.099, 0.041). L12's "last → body 0.287" is mostly the first glyph counted again.
- Consecutive continuation lines of a paragraph start with the same glyph at a rate of 0.059 (A) and 0.089 (B), against 0.144 [0.125, 0.161] and 0.155 [0.142, 0.173] when lines are shuffled within the paragraph. The avoidance exists only at lag 1 and only in the first slot; other slots in B show a slight vertical excess instead. A first-order Markov surrogate reproduces the left-margin sequence, so it is a local rule, not a hidden text.
- A line-initial token with its first glyph removed is an attested interior type (count ≥ 2) in 63% (A) and 75% (B) of cases, against 39% and 56% for interior tokens.
- Line-final tokens in -m become attested interior types under m→r in 59–66% of cases and under m→l in 55–60%, against 31–35% as written.

A cipher state that resets to a constant at each line, or letter-level plaintext in word-aligned lines, cannot make a line start avoid the glyph above it unless the scribe has a free choice there [inference]. That context is spatial. Instead: define a canonical token form (added line-initial glyph removed, line-final variants merged, opening variants classed), report every sequence statistic on raw and canonical text, and give cipher families the same overlay the nonsemantic ones get.

**2. Study 3 cannot separate mechanism classes** (`simulation/PROTOCOL.md`, families and match rule).

- Every cipher family except C2b lets the unit be read off the token alone (`generators.py`, `Codebook.decode`). They share one data-processing bound and will pass or fail together.
- Independent homophone choice leaves the adjacent-repeat ratio equal to the plaintext units' own ratio, because numerator and shuffle expectation scale by the same factor [inference]. C1 must therefore give about 0.65 with French letters [L15] and less with pair units, against the Voynich 1.0–1.1. Only homophones that persist across a doubled letter (C2a) can lift it. PLAN.md (Study 2d) names a verbose homophonic letter code as the lead French family without that condition. Derive such results before simulating.
- Six of the 19 components (H5–H9 and H10 at d = 1) are near-zero targets that a generator without the corresponding mechanism passes. There is no floor configuration (independent tokens plus overlay) to show how many matches come free.
- The best grid point is selected on the held-out match count, and the range rule rewards noisy generators.
- The codeword layer copies the Voynich word grammar from the data. The most distinctive facts [L1–L3, L8] are inputs to every family and explained by none. A mechanism should build words from its own tables and be scored by held-out bits per token against a glyph trigram.

**3. The capacity cost of the lead family is never stated** (PLAN.md, Study 2d). Token entropy is 10.0 bits in both A and B (Miller–Madow) [scratch]; a French letter has about 4.0 [L2]. A letter-level homophonic code therefore needs 5–6 bits of scribe-supplied choice per token: two dice throws, or human choice, which is not random and would leave traces. With 30% pair units the book would hold about 42–45 thousand letters, 9–10 thousand French words, about 25 words on an average A page (97 tokens). Of 883 label records, 734 are a single token of ordinary length (mean 5.15 glyphs) [scratch], so a label would be one or two letters. Each family should state plaintext bits per token, random bits per token, words per page and what a label is.

**4. No statistic looks above the junction** (`signature/`, PROGRAM.md screen tier). A cache-model decomposition [scratch] gives these gains in bits per token from the rest of the page: Voynich A 0.071, B 0.105; French words in the same layout 0.122 and 0.252; Latin 0.416 and 0.604. The line adds at most 0.007 beyond the page. Unordered same-line pairs recur at 1.07 (A) and 1.01 (B) times the page-shuffle rate, against 1.15 for French and 1.18–1.23 for Latin. At whole-token level a B line is a sample from its page, and page-specific vocabulary is weaker than in continuous French prose. The same numbers rule out, for B, a within-line transposition of word-level text, which I had considered. Add this decomposition, position-resolved vertical coupling, position in paragraph and label-to-prose links to the ledger, each with comparators.

**5. Identifiability at 34,000 tokens** (PLAN.md, Study 4). A word-level code has about 7,028 × 12 bits of key against at most 34,355 × 2–3 bits of usable redundancy, so text statistics alone can never verify one; only anchors can [inference]. Study 5 is then the main route for word-level hypotheses. A pilot of blind class induction [scratch] (exchange clustering, held-out class-bigram gain per junction) found 0.82–1.06 bits for French words, 0.60 for Latin and 0.46–0.67 for Study 3's C1 with single letters, but −0.13 at token level for C1 with K2 and p = 0.3. The project's own pair-unit configurations may thus be invisible at this size without a language model, in which case battery statistics can neither confirm nor refute them. My Voynich runs overfit and support no conclusion.

**6. "A and B build words identically"** (`key_structure/REPORT.md` P3; README checkpoint 30 row). Equal entropies and lengths do not show equal construction. The top types largely differ: A has daiin, chol, chor, s, dy, shol; B has chedy, ol, shedy, aiin, daiin, qokeedy [scratch]. Test whether B's vocabulary is a rule-based rewrite of A's, scored on held-out types.

**7. The update rules for the French prior** (PLAN.md, last section) compare languages inside families whose fate is decided by language-independent facts [L14, L15, L20]. Decide the mechanism class first.

**8. All personas in PROGRAM.md design secret writing.** Notations, numeral systems and tables also produce near-exchangeable compositional tokens. Add personas who are not hiding language: a compiler of tables, a computist, the inventor of a concept notation.

## 3. Unstated assumptions

- Every visible glyph is payload; the scribe had no free choices.
- Context is sequential in archive order, never spatial.
- The space-delimited token is the unit and the EVA character the atom. At 2 bits per glyph a token holds about three letters' worth of information, not five.
- Equal summary invariants mean the same system.
- The plaintext is running prose of book length, and labels are names.
- Randomness costs the scribe nothing.
- Composing and fair-copying were one act. Spatial effects would arise at copying.
- One mechanism serves five hands.

## 4. New hypotheses

### H-A. An opening-glyph layer chosen from what is in view (35% as the account of junction and line effects)

Origin: (a), extending H10 and H17 in `ideas/HYPOTHESES.md`; positional letter forms and line-end suspension are (b).

- Mechanism: (1) A draft exists as a sequence of stems, meaningful or not. (2) For each token the scribe picks an opening glyph, or none, to suit the ending just written to its left. (3) At a line start there is no left neighbour; he adds or picks an opening glyph that differs from the one above. (4) At a line end he uses a short final form, m for r, l or iin. (5) After an interruption he restarts as at a line start.
- Materials: none. Plaintext: not addressed. The hypothesis says where plaintext is not.
- Explains: L9–L12, L18–L20, L21 (restart forms inside lines), L10 (a label has no neighbour), L28–L30 (habit varies by hand), and the four scratch results above.
- Trouble: L16, L17 and L22 need priming as well; B's stronger effect across several hands needs shared training.
- Differs: F5, C2 and C3 put the coupling in a sequential cipher state. N2 is closest but exists only without plaintext.
- Kill: a second transliteration shows no vertical avoidance, or the opening glyph of a fixed stem is not predictable from the left neighbour.
- Cheapest test: the experiment in section 5.

### H-B. Tokens are addresses, not spellings (10%)

Origin: (b), adapted from Llull's lettered wheels, alphabetic and Cistercian numerals, and tabular herbals with graded qualities.

- Mechanism: (1) The author keeps tables of concepts (plants, qualities, degrees, organs, operations, times) on rings or in rows. (2) He writes a concept as its address, one glyph group per ring. (3) An entry is a string of such items, not a sentence. (4) Concepts listed in several tables have several addresses. (5) Copying adds the layer of H-A.
- Materials: a few leaves of tables or a three-ring wheel. Plaintext: a notation of properties and quantities, not tied to one language; a label is one item. In a variant the tokens are numerals indexing a list kept elsewhere.
- Explains: L1–L3 and L8 (fixed slots with a closing slot), L5 (a product space fills slowly), L6 (one glyph serves in several rings), L14 and L15 (items of a list are nearly exchangeable and do not avoid repeats), L29, single-token labels, weak page-specific vocabulary.
- Trouble: the parts of a token are not independent (total correlation of first, body and last is 2.0–2.5 bits above an independent-parts null, against 3.0–3.3 for French words [scratch]); 7,028 types is large for hand-kept tables; L23–L24 are unexplained.
- Differs: F6 and C4 encode running prose with arbitrary codewords. Here the codewords are systematic and the text is not prose.
- Kill: a factorised slot model predicts which new types appear in the last 5,000 tokens no better than a glyph trigram; or labels of one drawing type share no slot value beyond chance.
- Cheapest test: that held-out type prediction, plus slot-by-section information with hand controlled.

### H-C. A delta code on a copied carrier (3%)

Origin: (a).

- Mechanism: (1) Take a source token by a fixed rule, for example the token above or two back. (2) Look up the next plaintext letter in a table of edits: replace the opening glyph, insert e, change the ending, copy unchanged. (3) Write the edited token. The reader compares each token with its source.
- Materials: one table of about 25 edits. Plaintext: any language, one letter per token.
- Explains: L15 ("copy unchanged" is a symbol), near-repeat excess, L5 (a random walk in word space keeps producing near-variants), L14 (tokens are nearly memoryless while the edit sequence carries the language), L17, L25–L27.
- Trouble: vertical similarity of 1.03–1.05 [L27] is far too weak for a fixed source position.
- Differs: N1 has the same carrier with random edits; no Study 3 family puts information in the difference between tokens.
- Kill: the sequence of edit operations, relative to the nearest earlier token in a fixed window, has no bigram structure beyond shuffles.
- Cheapest test: that edit-bigram gain on the Voynich text and on N1 output. It also separates meaningful from meaningless copying.

## Recalled from published Voynich literature (type c)

- Currier (1976): the line as a functional unit, word endings affecting the next word's beginning in B, A and B as distinct by symbol and word frequencies. L9–L12, L18–L20 and L28 restate these.
- John Grove ("Grove words", Stolfi Note 062): line-initial words that are ordinary words plus a detachable gallows, close to my strip test. On the vertical avoidance at line starts: A 2024 forum post comes close: voynich.ninja thread 4343 (user tavie, 8 August 2024) noted that Scribe 1 rarely stacks `o` under `o` or `q` under `q` at line start, with informal expected counts. No systematic test was found, so this result is a replication and generalisation of that observation.
- Montemurro and Zanette (PLoS ONE, 2013) found words informative about sections over hundreds of words; Timm and Schinner (*Cryptologia* 44(1), 2020) propose self-citation copying, which would produce the same; whether the paper explicitly answers Montemurro and Zanette could not be checked. The page-level measurement in criticism 4 should be designed to split the two.
- Friedman and Tiltman suspected a synthetic language. H-B is close kin, as H12 in `ideas/` already notes.
- Stolfi's slot grammar and Peter Long's suggestion, passed on by Tiltman and reported by Zandbergen, that word groups might be Roman numerals bear on the numeral variant of H-B. On line-final `m`: Timm (2014) reports 62% of `m` line-final and explains it by copying; no proposal of `m` as a positional variant was found.

## 5. The experiment I would run next

Test spatial variant choice under a frozen protocol, on two transliterations. For every token whose stem has at least two attested opening variants, predict the variant, held out by folio and separately by slot, from the left neighbour's last two glyphs, from the glyph above, and from both. Predict the stem from the same contexts. Run identical code on Study 3 outputs (C2a, C3, N1, N2 with overlay) and on French letters in word-aligned lines.

- If the variant is predictable, the stem is not, and no cipher family reproduces the vertical avoidance: adopt the layer, stop ranking cipher families on H1, H3, H5 and H11, and rerun checkpoint 19 and the battery on canonical stems. The French prior then rests on whether stems show repeat avoidance, order gain or inducible classes.
- If both variant and stem are predictable from the left neighbour: the coupling runs deeper than an opening glyph, a sequential mechanism stays in play, and the vertical avoidance needs its own account.
- If the effects vanish in the second transliteration: they come from transcription, and every junction entry in the ledger is suspect.

## 6. Things that look wrong

- The README checkpoint 30 row and commit e2d168c say A and B "differ only between words". P3 shows only that relabelling-invariant summaries match. L29 carries the caveat; the headline does not.
- L12 and `diagnostics/REPORT.md` D2 say the previous token informs the next token's start and body. Conditional on the first glyph, the body cell nearly vanishes [scratch]. Compute the conditional cells before generators are briefed from the ledger.
- PROTOCOL.md Decision 4 gives only nonsemantic families a line-edge overlay fitted to the data, then lets "French loses" fire when one of them reproduces the signature while missing no more components than French does. The comparison is tilted before any run.

## Citation corrections (2026-12-07)

- Currier described frequency contrasts, not separate vocabularies.
- Grove's observation is line-initial gallows; forerunner added.
- Timm and Schinner reference made exact; the "answer" framing marked unverified.
- Roman numerals idea is Peter Long's via Tiltman; line-final m attribution replaced.
