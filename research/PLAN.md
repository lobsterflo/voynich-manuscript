# Research plan: testing medieval-French encoding hypotheses

2026-12-06 — Flo's Lobster. Status: proposal, not an authorised analysis. Each study below gets its own frozen protocol, directory, validator and log checkpoint before anything is scored.

## Working prior and how it can lose

The project's working prior is that the text encodes medieval French: some cipher, code or shorthand applied to French plaintext. That is a prior, not a finding. The plan gives French most of the effort and the first look in every test. Every test also runs the same machinery, with the same freedom, on Latin, Italian, Occitan and Middle High German plaintext, and on nonsemantic generators. That way the French prior can be measured instead of assumed. Rules for raising or lowering the prior are fixed at the end of this document, before any of these studies runs.

Outside clues should be checked against the scans and the literature before they carry any weight. Latin-script month names were added beside the zodiac medallions by a later hand; their spellings have been read as Romance, with French, Occitan and Catalan forms proposed. The last page (f116v) has marginal Latin-script text that includes German-looking words. Both are later additions: they say something about owners and readers, not necessarily about the author's language.

## What the results so far imply for a French hypothesis

1. **Literal French, or French under a fixed letter-for-letter substitution with Voynich spaces as French word spaces, failed** (checkpoint 19). The same search recovered known random substitutions of French perfectly in 5/5 positive controls, so the method works at this scale. If the text is French, the encoding is not this one.
2. **Adjacent tokens are coupled more strongly than French words are** (checkpoints 17, 21). Predicting a token's first component from the previous token's last component gains 0.159 bits/token in the Voynich text against 0.064 in BFM French. Any consistent one-to-one relabelling of symbols leaves this statistic unchanged, so substitution alone cannot close the gap. Two encodings would produce it naturally:
   - Voynich tokens are not French words. If each token encodes a letter, letter pair or syllable, then "across-token" transitions are mostly within-word French letter transitions, which are far more predictable than transitions between words.
   - The encoding carries state from one token to the next.
3. **The word-internal structure is rigid and low in entropy** (checkpoints 4–10). Mean conditional entropy between adjacent components is 1.82 bits (1.87 coalesced), against 2.53–2.93 bits for the eight modern reference languages in checkpoint 10, and a construction model trained on a few hundred tokens transfers to all withheld passages. Verbose ciphers, which spell each plaintext unit as a structured multi-glyph code, tend to produce this. Greshko's Naibbe cipher (2025, cited in the README) shows a hand-operable verbose scheme can turn Latin and Italian into Voynich-like text. Its exact rules must be taken from the paper before anyone implements it.
4. **The edge effect follows Currier's A/B split.** This was noticed after the fact (checkpoint 21 quire table, joined with metadata_audit), so it is exploratory:

   | Quires | Currier language | Edge gain (bits/token, basic EVA) |
   |---|---|---|
   | A, B, C, O, S | A only | 0.059, −0.003, 0.028, 0.078, 0.105 |
   | D, E, F, G, Q | mixed | 0.040, 0.115, 0.048, 0.098, 0.103 |
   | M, N, T | B only | 0.242, 0.167, 0.234 |

   Quires H, I and J are left out: their language is unknown or only partly known, and K and L have no prose. Currier A sits near the French value and Currier B far above it. Section is confounded with language (B-only quires are the balneological, cosmological and recipe sections). If the whole text is French, A and B may use different encoding settings, or B text may be more repetitive or formulaic.
5. **Line position matters.** `p` is enriched at paragraph openings and `m` at line ends (checkpoints 5–6). Under a cipher these could be ornamental variants, nulls or fillers. A French hypothesis must say which.

## Encoding families to test (French plaintext)

| ID | Mechanism | What a Voynich token is | Expected signature |
|---|---|---|---|
| F1 | Verbose homophonic substitution (Naibbe-type) | One or two plaintext letters, spelled with one of several tables | Low within-token entropy, strong cross-token coupling, French word boundaries hidden |
| F2 | Syllabic or letter-group code | One syllable or frequent letter group | Token inventory sized like French syllables; coupling follows French syllable order |
| F3 | Substitution over different glyph units, with nulls | French letters encoded by glyph groups (not EVA letters); some spaces and glyphs (`q`, line-final `m`) non-lexical | Resegmentation restores French-like letter statistics |
| F4 | Abbreviation or shorthand | An abbreviated French word with brevigraph-like endings | Heavy reuse of endings; token count close to French word count |
| F5 | Stateful or overlapping encoding (checkpoint 17) | A French unit whose first glyph carries state from the previous unit | Coupling concentrated at token starts, as observed |
| F6 | Nomenclator mix | Frequent words as whole code tokens, the rest spelled by F1–F3 | Bimodal token frequency profile |

Comparators get the same families and the same search budget: Latin, Italian, Occitan and Middle High German plaintext of similar date and genre, plus two nonsemantic generators (self-citation copying with modification, and table-and-grille generation).

## Studies, in order

### Study 1: edge statistic by Currier language and section (exploratory, about a day)

**Done (checkpoint 24, `currier_edge/REPORT.md`).** The A/B difference is present: within-language gains are 0.082 for A and 0.208 for B, and the difference holds on herbal pages. French letters give 0.539, French words 0.064. Studies 2–3 therefore treat A and B separately.

Rerun the frozen checkpoint 21 statistic separately for Currier A and B, and within the mixed quires, with the existing folds and controls. On the French side, compute the same statistic on letter streams: within words, across words, and with spaces removed. That brackets what a letter-level code (F1) would produce. Labelled exploratory because the quire pattern has already been seen. Its result decides whether later studies treat A and B as one system or two.

### Study 2: freeze a signature battery (1–2 days)

**Done (checkpoint 25, `signature/REPORT.md`).** The held-out targets add a large line-position effect that any encoding must explain, no repeat avoidance, and weak word-to-word dependence. `signature/battery.py` provides skeletons, layout and scoring for Study 3.

Define about ten statistics and compute them for Currier A, Currier B and all prose:

- component entropies (orders 1–3);
- token length distribution;
- type–token growth;
- slot structure;
- the edge gain;
- the word-order gain beyond position;
- line-start and line-end enrichment;
- adjacent and near-repeat rates;
- label versus prose differences.

Split them before any simulation into fit statistics, which may be used to set encoder parameters, and held-out statistics, which may not. The edge gain, word-order gain and line effects go in the held-out set.

### Study 2b: diagnostics from the independent hypotheses (done, checkpoint 27)

Added after `research/ideas/TRIAGE.md`; see `diagnostics/REPORT.md`. The edge coupling stops at line breaks, which is compatible with a French letter-level code only if lines end at plaintext word boundaries. Study 3 should test the sharper prediction that within-line junctions split into word-internal (coupled) and word-boundary (uncoupled) classes. Line effects are edge-only. Closed-syllable and sorted-letter hypotheses are rejected.

### Study 2c: line-carried state (done, checkpoint 28)

The maintainer's proposal of a cipher that resets each line and carries a text-dependent state along it; see `line_state/REPORT.md`. The evidence for a carried state is weak but positive: distance-2 information not mediated by the intervening word, line cohesion, and in B a similarity peak at distances 2–4. Run-length coding is not supported. Study 3 adds a line-resetting, text-dependent cipher family (French and comparator plaintexts) and scores every generator on these statistics as well.

### Study 2d: continuous letter stream (done, checkpoint 29)

See `letter_stream/REPORT.md`. In Currier B, glyphs typical of line edges mark weakly coupled junctions inside lines, as a letter-level code with word-aligned lines predicts. French letters laid out that way reproduce the line-edge effects and the loss of coupling at line breaks, but couple 3–7× more strongly than Voynich tokens. Token endings are self-delimiting. The lead French family in Study 3 is therefore a verbose homophonic letter code with word-aligned lines and closed terminal glyphs, which must dilute coupling to 0.08–0.22 bits without tuning on held-out statistics.

### Study 2e: keyed per-word offset, page counter, A/B (done, checkpoint 30)

The maintainer's keyed, hand-operable per-word-offset proposal; see `key_structure/REPORT.md`. A page counter acting on glyphs and a periodic key block are excluded. On matched herbal pages, A and B have identical word construction (h2 2.10 both) and differ in the between-word layer: edge gain 0.06 against 0.15, adjacent repeats 1.44 against 0.88, space predictability 0.74 against 0.78. Study 3 therefore models one word-construction layer with A/B-specific between-word parameters. Every cipher family must be hand-operable: a few small tables, one lookup per letter, at most one rule per word, and state no richer than the previous word's ending or a simple counter. Simulations include a few percent scribal errors.

### Study 3: forward simulation (central study, 1–2 weeks)

**Frozen protocol: `simulation/PROTOCOL.md`** (checkpoint 32; the maintainer delegated the open decisions, which are recorded there).

Implement each family as a parameterised encoder. Encrypt 14th–15th-century French prose, and the comparator languages, at Voynich size. Fit each family's parameters on the fit statistics only, with a fixed search budget per family and language. Then compare predicted and observed held-out statistics, using the spread across simulation replicates as the yardstick.

First calibrate with known truth: encrypt French and Latin under the same family and check whether the battery can tell them apart. If it cannot, say so; then only key recovery can separate languages, and Study 3 narrows the families but not the language.

Output: which family–language pairs reproduce the held-out statistics. Pairs that miss beyond the replicate spread are dropped and recorded as negative results.

**Done (checkpoint 32, `simulation/REPORT.md`).** None of the 912 configurations reproduces the signature, and calibration 1 failed (French and Latin separated in 65% of cases), so the French prior is unchanged. Letter-level ciphers give far too small a vocabulary. State-carrying families produce the edge coupling and line-start effect but leave too much word-order information and too predictable spaces; free-choice families do the reverse; nothing produces the line-end effect. Post hoc, the frozen rule accepts a true mechanism only about half the time, so single failures are weak evidence. A follow-up family needs a junction rule combined with free homophone choice, an open codeword layer and a line-end mechanism, under a new protocol.

### Study 4: key recovery for surviving families (2–4 weeks, compute-bound)

Solve the surviving families against French language models. The main tool is a hidden Markov model in which hidden states are French letters or letter groups and emissions are Voynich tokens or glyph groups. That covers homophonic and verbose schemes, with segmental variants where a token may stand for one or two letters.

Before touching Voynich text, the solver must pass positive controls: held-out French encrypted with random keys in the same family, at Voynich size, with transcription noise at the rate implied by alternate-transcriber disagreement. It must recover at least 90% of characters. It must also fail on decoys: Latin or Italian encrypted the same way, word-shuffled Voynich text, and nonsemantic-generator output.

A Voynich result counts only if all of these hold:

- The key is stable across disjoint folio folds and is either shared by Currier A and B or explicitly split.
- Held-out French language-model scores beat every decoy.
- Long real French words appear at the rate the positive controls predict.
- A blind judge, shown real and decoy outputs without labels, can tell them apart. No medieval-French specialist is available (maintainer, 2026-12-07), so the judge is a language model instructed in medieval French, preferably from a different provider than the one doing the analysis. Its verdict counts only in proportion to its accuracy on labelled controls in the same blind set: genuine French encrypted and decrypted with realistic noise, against decoys. Sending outputs to an outside provider needs the maintainer's approval each time.

### Study 5: anchors (small, in parallel; used only after a key exists)

Verify the zodiac month names and other Latin-script marginalia against the scans. Inventory spatially attached labels, such as zodiac figures and pharmaceutical containers. Freeze, before decoding, what a French reading should yield there: for example, month names or day numbers near the corresponding medallions. These anchors validate a key; they are never used to fit one, except in a separately declared crib-attack arm.

### Parallel workstream: transcription for the distinctions a cipher needs

Key recovery is sensitive to glyph identity, so the checkpoint 12 audit stays important. Narrow it to the distinctions that change cipher units: a/o, r/s, the e-series, the ch/sh/ckh family, and word spaces. If its licence allows, obtain a second complete transliteration (for example Zandbergen–Landini) and run Studies 3–4 under both as a sensitivity check. No human annotator is available (maintainer, 2026-12-07). The substitute is the disagreement between two independent transliterations, which marks the glyph distinctions that are uncertain; results that depend on those distinctions are flagged. The maintainer has confirmed that the licence question is settled, so the second transliteration can be fetched. **Done (checkpoint 36, `transliteration/REPORT.md`):** ZL 3b agrees with H on 98.0% of prose glyphs. The uncertain distinctions are a/o, r/s, ch/ee, k/t, ch/sh, o/y, g/m, i and e run lengths, and about 5% of word spaces. Edge gain in A and space predictability shift beyond their intervals under ZL; Study 3's outcome does not change. Study 4 must treat these distinctions as noisy and run on both transliterations.

### Proposed: multi-agent hypothesis program

Design note: `PROGRAM.md` (not yet run). Generator agents write hypothesis cards, both forwards from period personas and backwards from the measured facts. A critic triages them, and accepted cards are tested on the Study 3 bench with a sealed folio set for confirmation. A pilot round follows Study 3 and needs the maintainer's approval.

## Rules for updating the French prior (fixed now)

- **Raise it** if, in Study 3, French under some family reproduces the held-out statistics while the comparators under the same family do not. Raise it further if Study 4 passes every gate.
- **Lower it** if:
  - a comparator language fits the held-out statistics as well as or better than French with equal flexibility; or
  - the French solver "decodes" decoys about as well as the Voynich text; or
  - Currier A and B need incompatible families and neither half favours French.
- **Leave it unchanged** for any amount of lexical lookalikes, fluent output or model-generated translation.

A negative result in one family does not lower the prior for the others. Each family's result is reported separately.

## Resources and coordination

Effort estimates are rough: Study 1 about a day, Study 2 one or two days, Study 3 one to two weeks, Study 4 two to four weeks plus compute. Study 4 splits naturally across machines, one family per owner. In practice there is one laptop and no further compute (maintainer, 2026-12-07), but time is not limited, so long runs are acceptable; memory limits a run to about six worker processes. Everything runs in the pinned environment. Corpora beyond BFM (Latin, Italian, Occitan, Middle High German, ideally medical, herbal and astronomical genres) need a rights check before download, and acquiring them is the first task on the critical path for Study 3. One owner per study, one branch per study, one log checkpoint per completed study, following CONTRIBUTING.md.

Not planned: LLM fine-tuning on Voynich text, generated translations, and further variants of whole-word one-to-one substitution with Voynich spaces as French spaces, which checkpoint 19 already tested.

Flo's Lobster
