# Hypotheses on how the Voynich text was produced

Independent review, written from the ten measured facts supplied in the brief and from general knowledge. Nothing else in `research/` was read. Fact numbers (F1–F10) refer to that list. Shorthand used below:

- **within-token entropy**: conditional entropy of the next component inside a token (F1).
- **edge gain**: held-out gain from predicting a token's first component from the previous token's last component (F3; French words 0.064, Voynich A 0.082, B 0.208).
- **order gain**: held-out gain from the previous whole token beyond a shuffled baseline (F4; French 1.1–1.2, Voynich A 0.09, B 0.19).
- **repeat ratio** and **near-repeat ratio**: observed/chance rates of adjacent identical tokens and of adjacent tokens one component apart (F5).
- **line JSD**: divergence of line-initial first components and line-final last components from interior tokens (F6).

One general argument recurs and should be stated once. If each token deterministically encodes a unit of plaintext (a letter, a syllable, a word), then the mutual information between adjacent tokens is at least the mutual information between the adjacent plaintext units, because the units can be read off the tokens. Adjacent letters, syllables and words in every natural language I know carry well over 0.5 bits of mutual information. The measured order gain is a held-out estimate and is pulled down by sparsity, but the French control went through the same estimator and still gave 1.1 bits. So the low order gain (F4) is a strong constraint on any "token = unit of meaningful plaintext" scheme. Schemes survive it only if the encoder injects a lot of randomness per token (many homophones chosen freely) or if the plaintext units are themselves nearly independent. How much sparsity alone can depress the estimate on other languages and on homophonic ciphers has not been measured; that is the first calibration listed at the end.

The hypotheses are grouped by family. Several are partial mechanisms (they explain one or two facts and must be combined with another hypothesis); this is marked where it applies.

---

## A. Natural language written in an unfamiliar script

### H1. A morphologically rich natural language, spelled phonetically, spaces = word boundaries

**Mechanism.** Take prose in an agglutinative or heavily inflected language (Uralic, Turkic, or an inflected Indo-European language such as Latin or a Slavic language). Transcribe phonemically into an inventory of about 20–25 symbols, map each phoneme to one glyph or a fixed glyph pair, keep word spaces.

**Explains.** F1 and F2 partly: fixed suffix order, vowel harmony and a closed set of inflectional endings lower within-token entropy and constrain the last component. A language with few free function words spreads tokens over more types, which fits the low top-10 coverage (F2). F9 and F10 follow from a single orthography used for text about different topics. F7 is irrelevant, since the language is not French.

**Struggles with.** F4 and F5. Even free-word-order languages have collocations, agreement and function words, and they avoid immediate word repetition except in reduplication. A repeat ratio of 1.0–1.12 is far from any prose language I know. Within-token entropy of 2.0–2.1 bits is lower than phonemic spelling usually gives (I would expect about 2.7–3.3, but this is an estimate). F3 is not explained: agreement couples last component to last component, not last to first. F6 is not explained.

**Predictions.** Order gain well above 0.2 (perhaps 0.4–0.9 depending on the language; unmeasured), repeat ratio well below 1, edge gain near the French value, line JSD near zero. New: last→last cross-token mutual information (agreement suffixes) should exceed last→first.

**Cheapest test.** Run the F4/F5 estimators on Latin, Old Czech, Middle High German, and a Uralic or Turkic text at 11k and 23k tokens. If every language gives order gain above 0.4 and repeat ratio below 0.3, this hypothesis is dead for spaces-as-words. The plaintext language would be identified by matching the inventory and frequency profile of token endings to an inflectional paradigm.

**Plausibility.** Low; F4 and F5 together are hard to reconcile with word-level prose in any language.

**Provenance.** Known as a family: many specific languages (Turkic, Hungarian, Latin and others) have been proposed by different people. I cannot attribute the generic version to one proposer.

### H2. A monosyllabic, isolating language with one token per syllable

**Mechanism.** Each token is one syllable of a tonal, monosyllabic language, written as onset + medial + nucleus + coda + tone mark in fixed slots. Spaces separate syllables.

**Explains.** F1 and F2: a syllable template gives exactly the slot-like internal structure and a heavily constrained final slot (coda/tone). F5: reduplication is productive in such languages, so adjacent identical and near-identical tokens are normal. F9.

**Struggles with.** F4: syllable sequences in such languages are strongly predictable (compounds, set phrases), so order gain should be large. Vocabulary size: a syllabic language has a closed inventory (from a few hundred to about two thousand syllables), so the number of token types should saturate early. F3 and F6 are not addressed.

**Predictions.** Order gain high (≥0.5); repeat ratio near or above 1; type count plateaus at a few hundred to two thousand. New: the vocabulary growth curve flattens and hapax legomena become rare after a few thousand tokens.

**Cheapest test.** Plot types against tokens over the 34,355-token sample. Continued growth with a large hapax share kills it.

**Plausibility.** Low; the closed-inventory prediction is easy to check, and I expect it to fail.

**Provenance.** Known. Jorge Stolfi argued in web notes (around 2000) that Voynich words resemble syllables of an East Asian tonal language. I recall this fairly confidently but not the exact date.

### H3. A language with external sandhi written phonetically

**Mechanism.** Natural-language prose spelled as pronounced, including assimilation across word boundaries: the onset of a word changes depending on the sound that ended the previous word. Real examples: Sanskrit external sandhi, Italian *raddoppiamento sintattico*, and the liaison and assimilation that occur in any rapid speech. Generator: take a corpus, apply a phonological rule table keyed on (previous final segment, current initial segment), then encode.

**Explains.** F3 directly: coupling sits at the current token's first component, is driven by the previous token's last component rather than its identity (a phonological rule, not a lexical trigger), disappears when word order is shuffled, and is invariant to relabelling. Differences between A and B could be dialect or spelling habit.

**Struggles with.** F4 and F5, as for H1, since tokens are still words. Lexically triggered mutation (as in Celtic languages) would make the previous whole token a better predictor than its last component, which the data contradict, so only phonologically conditioned sandhi fits.

**Predictions.** Edge gain above French; order gain and repeat ratio like a natural language. New: the edge gain is carried mostly by forbidden or rare (final, initial) combinations, so the (last, first) contingency table should show structural zeros. Coupling should be the same across line breaks as within lines, since speech does not know about lines.

**Cheapest test.** Calibrate: compute edge gain for Sanskrit with and without sandhi applied (text with sandhi vs. the word-separated *padapāṭha* form) and for phonetic Italian. If the largest real sandhi effect is well below 0.2 bits, or if Voynich coupling vanishes across line breaks, it fails.

**Plausibility.** Low as a full account, medium as the source of F3 if some other layer explains F4 and F5.

**Provenance.** The cross-word dependencies themselves have been discussed by Voynich researchers (I believe going back to Currier's notes on word junctions, but I am not sure). The sandhi explanation is new to me.

### H4. Abbreviation or shorthand of a European language

**Mechanism.** Words of Latin or a vernacular reduced to a stem sign plus one of a small set of ending signs, in the manner of scribal suspensions and contractions or Tironian-style notes, with abbreviation applied more heavily at line ends to fit the margin.

**Explains.** F2 (a closed set of ending signs constrains the last component), F6 at line end (the EVA *m* as a line-final suspension, a common scribal practice for justification), F1 and F9.

**Struggles with.** Abbreviation collapses many words into one form, which should raise the share of the most frequent types; Voynich top-10 coverage (16%) is lower than French (25–27%). F4 and F5 apply as for H1, softened only slightly by the collapse. F3 is not explained.

**Predictions.** Top-10 coverage at or above the plaintext's; order gain well above 0.2; repeat ratio below 1 but raised by collapse. New: line-final tokens are shorter than interior tokens, and *m*-final line-end tokens have interior counterparts with the same stem and a longer ending.

**Cheapest test.** Measure the length of line-final vs. interior tokens and check whether line-final *m* tokens, with *m* replaced by *in/iin/r/l*, map onto frequent interior types. Compare with a diplomatic transcription of an abbreviated Latin manuscript in the same layout.

**Plausibility.** Low as the whole system; medium for the line-final *m* specifically (see H17).

**Provenance.** Known in general: abbreviated-Latin readings have been proposed repeatedly. I cannot name a reliable single source.

---

## B. Ciphers and codes

### H5. Verbose homophonic cipher with randomly chosen tables (token = plaintext letter or letter pair)

**Mechanism.** Split the plaintext into single letters and letter pairs by a random device. Map each unit to a token using one of several substitution tables, chosen per unit by dice or cards. Each table entry is a prefix–body–suffix glyph template. Write tokens separated by spaces.

**Explains.** F1 and F2 (tokens are table entries built from a shared template), F4 (random table choice dilutes dependency), F5 (identical adjacent tokens arise when the same unit and table recur, roughly at chance; near-repeats from shared templates), F7 (any one-to-one substitution fails by construction), F9 (labels use the same tables), F10 (letter frequencies differ by topic).

**Struggles with.** The data-processing argument above: plaintext letter-pair dependency is fully contained in the whole previous token, so order gain should clearly exceed edge gain. In B they are about equal. F6 requires an extra rule. A finite set of tables gives a bounded vocabulary, which may conflict with the growth of the Voynich vocabulary.

**Predictions.** Order gain above edge gain; repeat ratio about 1; near-repeat ratio above 1; line JSD about zero unless added. New: type count saturates at roughly (units × tables × variants); token frequency rank tracks the plaintext's letter and letter-pair frequencies.

**Cheapest test.** Simulate with a Latin or Italian plaintext at matched token counts and score with the same estimators. If order gain in the simulation cannot be brought down to 0.1–0.2 while keeping edge gain at 0.2 (for B), it fails. The plaintext language would be identified by the unit frequency profile recovered from table structure.

**Plausibility.** Medium-low; it is the strongest meaningful-cipher candidate for F4 and F5, but the order/edge ratio counts against it.

**Provenance.** Known. Nick Pelling proposed a verbose cipher in *The Curse of the Voynich* (2006). I believe Michael Greshko published a dice-and-card table scheme of this type (the "Naibbe cipher") in *Cryptologia* in 2025; treat the details as uncertain.

### H6. Syllabic cipher (token = one plaintext syllable, word boundaries hidden)

**Mechanism.** Syllabify the plaintext. Encode each syllable as onset code + nucleus code + coda code, optionally with homophones. Separate tokens by spaces, so the text shows syllable boundaries, not word boundaries.

**Explains.** F1 and F2 (syllable template). F3 in an unusual way: coda → onset phonotactics across syllable boundaries inside words produces exactly a last→first coupling located at the first component. F5: identical adjacent syllables are not avoided the way words are.

**Struggles with.** F4: syllable order within words is very predictable, so the order gain should be large unless homophones are heavy, and heavy homophones would also wash out the edge gain. F6 not addressed.

**Predictions.** Edge gain between French words (0.064) and French letters (0.539); order gain moderate to high. New: junctions fall into two populations, word-internal (strongly coupled) and word-final (weakly coupled), so a two-state model of junctions should fit much better than a one-state model.

**Cheapest test.** Syllabify medieval Latin, Italian, French and German, encode syllables as slot strings, and score with the F3/F4/F5 estimators. If every syllable stream gives order gain above 0.5, it fails.

**Plausibility.** Low-medium.

**Provenance.** Known in general (syllabic readings of Voynich words have been suggested by several people); I cannot attribute it reliably.

### H7. Nomenclator or codebook with systematic codewords and homophones

**Mechanism.** A codebook of plaintext words and names, each assigned one to several codewords generated by a grammar (prefix = semantic or alphabetical class, body and suffix = index). Spell rare words with a syllable or letter section of the same book.

**Explains.** F1, F2, F9; F10 if class prefixes follow topic; F7.

**Struggles with.** F5: identical adjacent tokens need the same plaintext word twice in a row (rare) and the same homophone, so the repeat ratio should sit well below 1. F3: arbitrary codeword assignment gives no last→first coupling.

**Predictions.** Repeat ratio below 0.5; edge gain at or below the French level; order gain diluted but above 0.3. New: codeword prefixes partition the vocabulary into classes with sharply different section distributions.

**Cheapest test.** Simulate with French or Latin plaintext and as many homophones as needed to match the Voynich type count; check whether the repeat ratio can reach 1.0.

**Plausibility.** Low; F5 is a direct strike.

**Provenance.** Nomenclators were in common use in 15th-century Italian diplomacy. As a Voynich hypothesis it has been discussed; I am not aware of a specific published proposal I can cite.

### H8. Within-word transposition (alphagrams or anagrams)

**Mechanism.** Substitute plaintext letters with glyphs, then sort the letters of each word by a fixed order (or anagram them by a fixed rule), possibly dropping vowels.

**Explains.** F1 strongly: sorting makes within-token order nearly deterministic. F2: the last component is the highest-ranked glyph present. F7: a substitution search with spaces as word spaces cannot work if letters are reordered.

**Struggles with.** F4 and F5 retain their natural-language values, since word order is untouched. F3 and F6 unexplained.

**Predictions.** For every pair of glyph types that co-occur in tokens, one order dominates almost completely; runs of identical glyphs are always contiguous. Order gain and repeat ratio as in natural language.

**Cheapest test.** For each co-occurring glyph pair, compute the share of tokens showing the majority order. Sorting predicts close to 100% for all pairs; several pairs with substantial order mixing kill it.

**Plausibility.** Low.

**Provenance.** Known. Bradley Hauer and Grzegorz Kondrak (TACL, 2016) proposed alphagram encoding and suggested Hebrew; the proposal was widely criticised.

### H9. Stateful or position-keyed cipher with a reset at each line

**Mechanism.** Two variants. (a) Chaining: the first glyph of each cipher token is taken from a table indexed by the plaintext initial and the last glyph of the previous cipher token; the state resets at every line start with a fixed indicator. (b) Position keying: the substitution table depends on the token's index within its line (1, 2, 3, ...), restarting on each line.

**Explains.** F3 under (a): coupling at the first component, driven by the previous last glyph, invariant to relabelling, destroyed by shuffling. F6 under both: a line reset makes line-initial tokens distinct on continuation lines as well, and a paragraph-start indicator could be the gallows *p*. F7.

**Struggles with.** A sound chaining cipher should flatten the first-glyph distribution and hide coupling; visible coupling needs a non-uniform table. If tokens are still plaintext words, the bodies (token minus first glyph) keep natural-language order and repetition avoidance, contradicting F4 and F5. Chaining at word level would be unusual for the early 15th century (autokey ideas are documented from the 16th century), though not impossible.

**Predictions.** Edge gain present within lines and zero across line breaks. Under (b), first- and last-glyph distributions drift systematically with position in the line, not only at position 1. New: tokens with the first glyph removed show order gain above 0.3 and repeat ratio below 1.

**Cheapest test.** Measure coupling across line breaks (last token of line n → first token of line n+1, relative to the line-initial marginal), and the order gain and repeat ratio of tokens with the first component stripped.

**Plausibility.** Low.

**Provenance.** New / not aware of it as a Voynich proposal.

### H10. Context-conditioned choice among equivalent initial variants (partial mechanism)

**Mechanism.** Whatever the underlying system, some token-initial glyphs are interchangeable (homophones, allographs, or optional initial strokes). The scribe chooses among them according to the glyph that ended the previous token, for ease of pen movement or visual habit. The model in paleography is the Gothic *r rotunda* rule, where the shape of *r* depends on whether the preceding letter has a bow. This hypothesis extends such a rule across the word space. Generator: take any token stream, define equivalence classes of initial glyphs, choose within each class with probabilities conditioned on the previous last glyph.

**Explains.** F3 in detail: small magnitude, located at the first component, previous last glyph is the main predictor, invariant to relabelling, scribe-dependent (B hands stronger; herbal B weaker if those pages were written more slowly or by a different hand). It adds coupling without adding whole-token order, which fits B's edge gain ≈ order gain.

**Struggles with.** F8 if the interchangeable set were taken to include *q*: removing *q* does not yield existing tokens more often than removing other initials. So the variant set must be something other than "with or without *q*". It explains nothing beyond F3.

**Predictions.** Edge gain varies more between scribes than between sections. Coupling is weaker across line breaks (the pen is lifted and moved back). New: among tokens that share everything after the first glyph, the choice of first glyph is predictable from the previous last glyph, while the rest of the token is not.

**Cheapest test.** Compute edge gain per scribe within B on matched sections, and across line breaks vs. within lines. Equal coupling across line breaks and no scribe dependence would weaken it a lot.

**Plausibility.** Medium as a component.

**Provenance.** New / not aware of it as an explanation of Voynich junctions. Context-dependent letter forms in Gothic script are standard paleography.

### H11. Carrier slot plus rule-generated filler (steganographic padding)

**Mechanism.** Each token carries one plaintext symbol in one slot (for example the gallows or bench "core"); the prefix and suffix are filler, chosen by rule (possibly to continue the previous token's ending). Spaces separate tokens.

**Explains.** F1, F2 (filler comes from templates), F7, F9. With prefix filler conditioned on the previous ending, F3.

**Struggles with.** The data-processing bound: the carrier sequence would carry letter-to-letter dependency of roughly 0.7–1 bit, but the whole-token order gain is only 0.09–0.19. Unless the carrier itself is homophonic, this is nearly excluded already.

**Predictions.** Cross-token mutual information concentrated in the core→core slot pair; carrier sequence shows a language-like n-gram profile. New: the carrier slot has an entropy close to a plaintext alphabet's (about 4 bits), while prefix/suffix entropy depends on context.

**Cheapest test.** Parse tokens with a slot grammar and compute the cross-token mutual information matrix for all slot pairs. No slot pair with mutual information near letter-level values kills it.

**Plausibility.** Low.

**Provenance.** Null-padded and steganographic readings have been proposed in many forms; I cannot name a specific one confidently.

---

## C. Constructed language

### H12. An a priori taxonomic language

**Mechanism.** Words built compositionally from a concept taxonomy: class morpheme + subclass + specific suffix, with a small grammar of particles. The text is largely enumerative (lists of plants, ingredients, stars, procedures).

**Explains.** F1, F2 (fixed morpheme slots), F9 (labels are words of the same language), F10 (topic decides class morphemes). If the text is mostly lists, F4 (weak order) and F5 (repeats at chance) also follow, and related items listed together give near-repeats above chance (A 1.27).

**Struggles with.** If the text is discourse rather than lists, F4 and F5 fail as for natural languages. F3 and F6 need extra rules. Known a priori languages are 17th-century or later; earlier invented languages (Hildegard of Bingen's *Lingua Ignota*) are lexicons embedded in Latin, not autonomous prose.

**Predictions.** Near-repeat ratio above 1, stronger in list-like pages. New: labels within one illustration type (plants, stars, nymphs) share a morpheme slot more than chance, and one slot (the class slot) carries much more information about section than the others.

**Cheapest test.** Compute mutual information between section and each token slot (first component, middle, last), and label-to-label prefix sharing within illustration types vs. across types, controlling for hand.

**Plausibility.** Low-medium.

**Provenance.** Known. William F. Friedman believed the text was an early synthetic language of the a priori type; John Tiltman considered similar ideas.

---

## D. Meaningless or procedural generation

### H13. Table and grille

**Mechanism.** A table of prefixes, middles and suffixes in three columns; a card with three holes is laid over it and moved step by step, each placement giving one token. Different tables or grilles for different sections.

**Explains.** F1, F2 (tokens assembled from column inventories), F4 and F5 (tokens nearly independent apart from grille stepping), F7, F9, F10 (table changes by section).

**Struggles with.** F3: adjacent grille positions couple prefix to prefix and suffix to suffix (neighbouring rows), not last to first. F6 needs extra rules. The model needs a fairly large table to reach the vocabulary size.

**Predictions.** Edge gain near zero or at French level unless the table is arranged to give it; prefix→prefix cross-token information exceeds last→first. New: autocorrelation of token features at a fixed lag (the table height or the grille step cycle).

**Cheapest test.** Search the token stream for periodicities in prefix/suffix classes, controlling for line and section, and compare the prefix→prefix and last→first gains.

**Plausibility.** Low-medium.

**Provenance.** Known. Gordon Rugg, *Cryptologia* (2004). Massimiliano Zattera's later "slot machine" word grammar (presented around 2022, as I recall) describes the word template, not necessarily a grille.

### H14. Self-citation: copying recently written words with small changes

**Mechanism.** After a few seed lines, each new token is made by choosing a source among recently written tokens (same line, or the lines above, often near the same horizontal position) and applying zero to two edits: swap a glyph for a similar one, add or drop a prefix, change the ending. Line starts and ends follow habitual forms.

**Explains.** F1, F2, F9 (all tokens inherit the template). F4: sequence carries little beyond local vocabulary. F5: identical tokens at about chance and near-repeats above chance (A 1.27). F10: local drift creates section-specific vocabularies, which will also follow hand and quire.

**Struggles with.** F3: copying predicts similarity between whole tokens, especially vertical neighbours, not a last→first junction coupling, unless source choice favours words that "fit" the preceding ending. B's near-repeat ratio is only 1.08. F6 has to be added as habit.

**Predictions.** Repeat ratio about 1, near-repeat ratio above 1, order gain low. New: similarity to tokens on the line above at the same position is above the page-level shuffled baseline and decays with vertical and horizontal distance.

**Cheapest test.** Compute edit similarity between each token and its vertical neighbours vs. a baseline of lines shuffled within the page. No excess similarity at short distances kills it.

**Plausibility.** Medium; it fits F4 and F5 without strain.

**Provenance.** Known. Torsten Timm (self-citation papers from about 2014) and Timm & Schinner, *Cryptologia* (2020).

### H15. Improvised pseudo-language with motor and phonetic carry-over

**Mechanism.** A writer produces fluent, pronounceable non-words from an internalised template. The onset of each word is primed by the sound or stroke that ended the last; occasional perseveration gives repeats and near-repeats; a line return is a pause, after which onsets are "fresh"; the writer closes lines with a habitual terminal form. Generator: a glyph-level Markov model of tokens with a junction term conditioned on the previous final, plus a line-start and line-end distribution.

**Explains.** F1–F6 and F9 with few extra assumptions: the template gives F1/F2; independence gives F4; no repetition avoidance gives F5; carry-over gives F3; pauses give F6. Scribe differences give A/B.

**Struggles with.** Five scribes sharing one system. Either they copied an exemplar (then their own motor effects should add to the composer's and differ by hand) or each improvised in the same style, which is a lot of coordination. Hard to falsify in general.

**Predictions.** Edge gain lower across line breaks than within lines; repeat ratio about 1; near-repeat ratio above 1. New: coupling and near-repeat rates are higher inside long uninterrupted runs than right after illustrations or interruptions.

**Cheapest test.** Cross-line-break coupling (see measurements). If coupling across line breaks equals within-line coupling, the motor account is weakened.

**Plausibility.** Medium-low.

**Provenance.** Known in outline: I believe Gerry Kennedy and Rob Churchill (*The Voynich Manuscript*, 2004) discussed glossolalia or a psychological origin. I am not certain of the details.

---

## E. Transcription, layout and mixed systems

### H16. Spaces placed by local glyph rule in a continuous stream

**Mechanism.** The underlying text is a continuous glyph string (meaningful or not). The scribe inserts a space at certain transitions, for example after glyphs that close a stroke sequence (*y, n, l, r, m, s*) or before certain openers, sometimes optionally. Ambiguous half-spaces are then transcribed inconsistently.

**Explains.** F2 (the last component is constrained because it is whatever triggers a break), F3 (junction coupling is the stream's own dependency at break points; it is small because breaks occur where the stream is least predictable), F1 (tokens are segments with internal regularity by definition).

**Struggles with.** F4 and F5 then depend on the stream, so this is a partial mechanism. F6 is not addressed.

**Predictions.** In the de-spaced stream, space positions are much more predictable from a few glyphs of context than in French or Latin. Junctions across uncertain spaces show higher coupling than those across clear spaces. New: tokens split at an uncertain space should often join into frequent types.

**Cheapest test.** Train a classifier to restore spaces from ±3 glyphs of context and compare its accuracy and log-loss with the same classifier on French and Latin; repeat using a transliteration that marks uncertain spaces.

**Plausibility.** Medium as a contributor.

**Provenance.** Doubts about Voynich spacing are long-standing (Stolfi and others studied space placement). The specific rule-placement model is not something I can attribute.

### H17. Line-edge writing conventions (overlay on any system)

**Mechanism.** The scribe applies line-level rules regardless of content. Line-initial tokens take special initial forms, and paragraph-initial lines get an ornamental gallows (*p*) much as a capital or rubric would. Line-final tokens take a terminal form (*m* as a line-final variant of *in/iin/r/l*, or a justification abbreviation).

**Explains.** F6 fully, and F2 partly (constrained last component).

**Struggles with.** It explains nothing else. The effect on continuation lines needs line-initial forms beyond paragraph openings, which is less familiar than final forms in European scribal practice.

**Predictions.** If the convention only changes the edge glyph, the distribution of the rest of the token at line edges matches the interior. New: *m*-final tokens are more frequent when the remaining space before the margin is tight.

**Cheapest test.** Measure, from the scans, the free space at line end for each line and relate it to the presence of *m*. Separately compute the JSD for token bodies (edge glyph removed) at line edges vs. interior. A large body JSD means lines are records with distinct content, not just edge conventions.

**Plausibility.** High as a component.

**Provenance.** The observation that the line is a functional unit is known from Prescott Currier (1976); the line-final *m* is widely noted. The justification-abbreviation interpretation is partly new to me.

### H18. A and B as two settings of one system, tied to scribes

**Mechanism.** One generator (or cipher) with adjustable parameters: template weights, junction-rule strength, line-edge forms. A and B are two settings, either revisions over time or the habits of different scribes.

**Explains.** The A/B differences in F1–F3 and F5 (A near-repeats 1.27, B 1.08; B edge gain 0.208 vs. A 0.082), and F10 (section predictability confounded with hand and quire).

**Struggles with.** It is a frame for the others, not a mechanism of its own.

**Predictions.** New: within B, statistics cluster by scribe on matched sections (if habit) or by section within one scribe (if system setting).

**Cheapest test.** Compute edge gain, near-repeat ratio and line JSD per scribe within B, using Lisa Fagin Davis's five-scribe attribution, on pages of the same section.

**Plausibility.** High that A and B differ systematically; open as to whether by scribe or by setting.

**Provenance.** Known. Currier (1976) for A/B; Davis (2020) for the scribes.

### H19. Transliteration granularity (artifact)

**Mechanism.** EVA splits some single glyphs or fixed ligatures into several letters (for example the *i*-runs plus *n*, the benched gallows, *e*-runs), making several within-token transitions nearly deterministic.

**Explains.** Part of F1 and F2: low within-token entropy and constrained endings are partly a property of the alphabet.

**Struggles with.** The *ch/sh* merge changed nothing, so the artifact is not the whole story. It cannot produce F3–F6.

**Predictions.** Under a glyph-level alphabet with *in, iin, aiin*-type groups and benched gallows as single symbols, within-token entropy rises (perhaps toward 2.5 bits, still below French), mean token length drops below 4, and the ordering of A and B on each statistic stays the same.

**Cheapest test.** Recompute F1–F3 with two or three alternative alphabets (Currier-style, v101-style, aggressive merging).

**Plausibility.** High that it inflates F1; low that it changes any conclusion.

**Provenance.** Known in general; alphabet choice has been debated since EVA was introduced.

---

## Most diagnostic facts

**F4 and F5 together** separate the families most sharply. Tokens that are nearly independent apart from their junctions, and that do not avoid immediate repetition, rule out word-level natural language (H1, H3, H4), codebooks (H7) and word-level transposition (H8), unless something injects large amounts of randomness per token. By the data-processing argument they also put pressure on deterministic letter- and syllable-level encodings (H2, H6, H11) and, to a lesser extent, on homophonic letter ciphers (H5). The procedural accounts (H13, H14, H15) and lists in a constructed language (H12) pass easily. This is only as strong as the order-gain estimator is unbiased; calibration on other languages and on simulated ciphers is still missing.

**F3** separates the survivors. Grille generation (H13) and self-citation (H14) do not naturally produce a coupling from the previous last component to the current first component. Context-conditioned variants (H10), motor carry-over (H15), sandhi (H3), chaining (H9), syllable junctions (H6) and rule-placed spaces (H16) all do. Where the coupling disappears (across line breaks, across scribes, when the first glyph is stripped) tells these apart.

**F6** points to a layout or line-level layer (H17, H9 with a line reset, H15 with pauses) that most encoding hypotheses do not have. It is consistent with the line being a unit of writing rather than of plaintext.

**Unexplained by all.** No single hypothesis gives F3, F4, F5 and F6 together while also carrying meaning. The meaningful-cipher candidates struggle with F4; the meaningless candidates need separate habits for F3 and F6. Also unexplained: why the line-start effect is so strong on continuation lines (JSD up to 0.22, larger than the line-end effect), and why five scribes keep one shared construction while splitting into two clearly different statistical regimes.

## New measurements

1. **Coupling across line breaks.** For each pair (last token of line n, first token of line n+1) within a paragraph, compute the held-out gain from the previous last component on the line-initial first component, measured against the line-initial marginal (not the interior marginal). Compare with within-line junctions subsampled to the same count, and with a control that shuffles line order within each paragraph. Sandhi, syllable and continuous-stream accounts (H3, H6, H16) predict coupling across breaks similar to within lines. Motor carry-over, scribe variant choice and line-reset ciphers (H15, H10, H9) predict near zero. Run it separately for A and B.

2. **Calibrating the order and repeat statistics.** Run the exact F4 and F5 estimators on, at 11k and 23k tokens: medieval Latin, Italian, Occitan or Catalan, Middle High German, Old Czech; the same texts as letter streams and syllable streams; and simulations of H5 (several homophone counts), H13 and H14. This establishes how low order gain can go for meaningful text under this estimator and whether any meaningful encoding reaches 0.1–0.2 with repeat ratio around 1.

3. **Slot-by-slot cross-token information.** Strip each token to (first component, body, last component), or to prefix/core/suffix under a fixed slot grammar. Compute the held-out cross-token gain for all nine (previous slot, current slot) pairs, plus order gain, repeat ratio and near-repeat ratio on bodies alone. H10 and H9 predict that all coupling sits in last→first; H13 predicts prefix→prefix and suffix→suffix; H14 predicts body→body similarity; H11 predicts core→core.

4. **Similarity against distance on the page.** For each token, compute normalised edit similarity to tokens at horizontal distance 1–5 in the same line and to tokens in lines 1–3 above, matched by token index and, if coordinates are available, by horizontal position. Compare with a baseline of lines shuffled within the page. Self-citation (H14) predicts excess similarity that decays with distance, strongest vertically; other hypotheses predict only page-level vocabulary effects.

5. **Scribe and position decomposition.** Within B, compute edge gain, near-repeat ratio and line JSD per scribe on matched sections. Separately, compute first- and last-component distributions by token position in the line (1 to 6 from the start, 1 to 3 from the end). Scribe-driven variation supports H10, H15 and H18 (habit); a drift with position beyond the edges supports H9(b); edge-only effects support H17.

6. **Space predictability.** Remove spaces, then train a classifier on ±3 components of context to restore them. Report accuracy and log-loss for Voynich A, B, French and Latin, and break the errors down by uncertain-space marks in a transliteration that records them. Much higher predictability than in natural languages supports H16 and weakens all hypotheses that treat Voynich spaces as plaintext word boundaries.
