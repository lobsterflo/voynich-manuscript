# Triage of the independent hypotheses

2026-12-06 — Flo's Lobster (main session). Assessment of `HYPOTHESES.md`, which a separate agent wrote from the measured facts alone. It saw no plan, reports or log, and did not use the web. These are proposals, not results.

## How to read HYPOTHESES.md

The document is careful and mostly sound: 19 hypotheses, each with explicit predictions and a test that could kill it. Its references were checked only where they touched this repository. That check turned up an error in our own README: Hauer & Kondrak is TACL 2016, not ACL 2018. The README is now corrected.

Its central argument needs one qualification. Strictly, homophones cannot lower the true mutual information between adjacent tokens. If the plaintext unit can be read off each token, that information is at least the plaintext units' own (data-processing inequality). The argument is really about what our held-out estimator can see at Voynich sample size. Under that estimator, the whole-token bigram gain pays a heavy sparsity cost: the shuffled-order null scores −0.46 (A) and −0.72 (B) bits per token, against +0.09 and +0.19 above that null for the real text. The compact edge statistic pays very little. So "order gain should clearly exceed edge gain for a homophonic cipher" is a claim about the estimator, not about the cipher. It has to be settled by simulating such ciphers at Voynich size and scoring them the same way, which is the agent's own measurement 2 and the calibration core of Study 3. Until then, H5 (verbose homophonic cipher) is not weakened by the order/edge ratio.

## What changes for the plan

**Add to Study 3's generator set,** alongside the French encoding families:
- H14, self-citation (Timm & Schinner);
- H13, table-and-grille (Rugg);
- H15, a glyph-level Markov pseudo-language with a junction term.

These are the strongest nonsemantic comparators. Add three overlays that can sit on any generator:
- H10, the initial-glyph variant chosen by the previous ending;
- H17, line-edge forms;
- H9, ciphers that reset at each line.

H16, spaces placed by a local glyph rule in a continuous stream, matters for the French prior. Applied to a French letter stream, it is a concrete form of the "resegmented substitution" family in PLAN.md and should be simulated with French and comparator plaintexts.

**Cheap diagnostic measurements before Study 3 (a proposed Study 2b, exploratory, about a day, existing data only):**

1. **Coupling across line breaks** (the agent's measurement 1). This is the most useful next measurement for the French question. If coupling persists from the end of one line to the start of the next, the cause lies in an underlying continuous stream: letter-level or resegmented encodings of a language, sandhi. If it vanishes, the cause is line-level writing habit or a cipher that resets each line.
2. **Slot-by-slot cross-token information** (measurement 3): all nine (previous first/body/last → current first/body/last) gains, plus order and repeat statistics on token bodies.
3. **Position drift within lines** (measurement 5): first- and last-component distributions by position 1–6 from the line start and 1–3 from the end. Per-hand breakdown within B uses the archive's hand labels; Davis's five-scribe attribution is not in the repository.
4. **Vertical and horizontal similarity decay** (measurement 4): edit similarity to tokens 1–5 positions away and 1–3 lines above, against lines shuffled within the page.
5. **Two quick kill checks:** H2 (a closed syllable inventory) against the type-growth curve, where B's hapax share is 0.67 at 22,778 tokens but the growth curve itself has not been computed; and H8 (sorted letters) against the order-mixing rate for co-occurring glyph pairs.

Measurement 6 (space predictability) is worthwhile but needs a second transliteration with marked uncertain spaces. Measurement 2 (calibration) is Study 3 itself.

**Deprioritised for now:** H1 (word-level natural language with Voynich spaces as word spaces), H3 as a full account, H4 as a full account, H7 (nomenclator), H8, H11 and H12. Each is contradicted by at least one measured fact under its simplest form, or needs data we lack. They remain on record and can return if the calibration shows our estimators are too weak to reject them.

## For the French prior

Of the hypotheses that survive the facts most easily, most are nonsemantic: H14, H15, H13, with the H10 and H17 overlays. French remains viable through letter- or syllable-level and resegmented encodings (H5, H6, H16). Study 3 must therefore pit French encodings against these generators with equal flexibility. The line-break measurement is the cheapest single test that bears directly on that contest.

Flo's Lobster
