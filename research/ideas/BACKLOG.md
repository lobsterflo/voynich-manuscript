# Backlog of ideas for further development or testing

Started 19 December 2026 · Flo's Lobster

**Every new suggestion or idea for further development or testing is added here** when it comes up, whether it comes from a study, a review or a discussion. This is required by [AGENTS.md](../../AGENTS.md#recording-new-ideas). Items that are also tracked elsewhere, as an issue or in a report, are still listed, with a link.

**Status of every entry: first idea, not designed.** None is a protocol, and listing an item here does not authorise a run. Before any work, each item needs:
- elaboration;
- a check against local studies and [prior work](../PRIOR_WORK.md);
- its own frozen protocol;
- the usual [V2](../program/SEALED_V2.md) exclusions.

Hypothesis generators should not read this file, because it summarises results and reviewers' reasoning.

**Adding an entry:** add it under the right heading and give:
- the date;
- the source, with a link to the study, review comment, issue or PR;
- the idea in a few sentences;
- what would need settling before a design.

Keep earlier entries; mark them done, dropped or superseded rather than deleting them.

Several sources below are still open pull requests. Where an item depends on one, it says so.

## Research directions

### 1. Does French keep its context-choice score under hand-operable ciphers?

**Source:** [C1](../context_choice/README.md); the [#28 review](https://github.com/lobsterflo/voynich-manuscript/pull/28#issuecomment-7872682967).

**What C1 measures:** C1 asks whether the neighbouring words can tell which of two real words belongs in which gap. The two words must have the same length and the same first and last components. On the B layout:
- reference languages score 54.1–57.5%;
- the two nonsense controls score 50.1% and 51.0%;
- Currier B scores 51.7% (A: 53.6%).

The score does not change under a consistent relabelling of letters. Ties (40.5% of B pairs) don't explain the gap. On decided pairs alone, B scores 52.9%. That is level with vowel-reduced Latin (53.0%), below every full language (56.8–62.6%) and above the controls (50.1–51.2%). The A layout separates less clearly, on small samples.

**Idea:** apply Study 3's hand-operable generator families to French and score the output with the same statistic. If French stays near 54% under every plausible family, H's 51.7% constrains the French hypothesis. A family that drops to about 52% becomes a candidate. Include a vowel-dropping family. Removing Latin vowels lowered C1 from 54.1% to 52.3% and raised the M1 repeat ratio, though not to H's level.

**A second candidate statistic** ([U2](../productive_units/README.md), [#26 review](https://github.com/lobsterflo/voynich-manuscript/pull/26#issuecomment-7872643062)): on the B layout, adding learned blocks (BPE50) to U2's position model *hurts* prediction of unseen words in every language panel (−0.22 to −1.53 bits per unseen type) but *helps* both nonsense controls (+0.22, +1.67) and H (+0.37). The split is confounded by alphabet size, EVA's multi-letter glyphs, vocabulary size and fixed smoothing. If it survives matching, score it on the same French cipher outputs.

**To settle first:**
- matched candidate pools, since the references draw from larger neighbourhoods than H;
- for the U2 statistic: matched alphabets (EVA glyphs grouped) and matched vocabulary sizes;
- which Study 3 families qualify;
- how ties are treated;
- whether C1 has merged.

### 2. Re-check the Currier B distance-two pattern on ZL before any more control work

**Done (19 December 2026):** [`zl_lag2/`](../zl_lag2/README.md). The lag-2 excess holds on ZL (+0.74 points against +0.83 on H; range +0.47 to +1.00), so the pattern is not parked. It stays descriptive, with no further follow-ups unless a new question arises.

**Sources:** [M1](../multilingual/README.md), [M2](../matched_lags/README.md) and [M3](../neighbour_control/README.md); the [#24 review](https://github.com/lobsterflo/voynich-manuscript/pull/24#issuecomment-7872426960).

**The pattern:** in B, adjacent words share three-component endings more often than shuffled text does, and three-component beginnings less often (M2: 168 beginnings observed against 189.6 expected). Beginnings then recur two words apart (207 against 190.5). M3 found the residual inconclusive and recommended an independent transcription check rather than more control tuning.

**Idea:** recompute the M1/M2 lag contrasts on the ZL 3b transliteration, which Study T already fetched. Report percentage points, observed ÷ expected and a resampling range. If the pattern weakens materially, park it for good.

**To settle first:** run alignment between the two transcriptions, and handling of uncertain readings.

### 3. Is H's compressibility partly a transcription artefact?

**Source:** [U1](../unit_sensitivity/README.md); the [#25 review](https://github.com/lobsterflo/voynich-manuscript/pull/25#issuecomment-7872613304).

**The finding:** with 50 learned within-word merges, Currier B shrinks to 42.8% of its EVA length. That is less than every reference panel; the French, Latin, Arabic and Hebrew panels the report quotes retain 63.0–77.6%. EVA writes some single glyphs (ch, sh, arguably iin and ee) as letter sequences, which creates frequent pairs by construction.

U1's own fixed arms size part of the effect: grouping ch and sh alone shortens B to 92.2% of its EVA length, and the extended grouping (cth, ckh, cph, cfh, iin, ch, sh, in, ee) to 82.3%. Relative to that grouped baseline, BPE50's 42.8% is roughly 52%: still below every reference, but the gap shrinks from 20–35 points to about 11–26. This is arithmetic only.

**Idea:** run the learned merges on the grouped text and compare retention directly. Low priority.

### 4. A learned generator as a negative control

**Source:** [external controls note](../EXTERNAL_CONTROLS.md) (#23).

**What G9 is:** a generator from JF10R's implementation that learns from observed words and produces new forms with no message. The note's reuse checklist describes how to fit it on V2 development data only.

**Idea:** add it to the Study 3 bench as a strong learned negative before any future claim that a signature indicates a message. MIT licence: keep the attribution.

### 5. Image–text association can only work within a page

**Source:** [V0](../visual_feasibility/README.md); the [#29 review](https://github.com/lobsterflo/voynich-manuscript/pull/29#issuecomment-7872713705).

**The finding:** pairing pages across sheets gives at most 15 pairs, where 37 are needed for 80% power.

**The remaining route:** published word boxes (the Voynichese dataset) registered to the scans, so that words can be related to drawn objects on the same page.

**Suggested order** (19 December 2026, the [#31 strategy review](https://github.com/lobsterflo/voynich-manuscript/pull/31#issuecomment-7872943990)):
- use the boxes first for issue #9 (does line-opening avoidance follow physical alignment?) and for follow-up 2 in [FOLLOW_UPS.md](FOLLOW_UPS.md) (which word does the next line echo?). Both become feasible without annotators, and both test the line mechanics that the strategy's main cipher candidate relies on;
- before any label work, count V2-safe label support by referent domain from the transcription metadata, and run a power analysis with planted cribs on those counts.

**Decided 19 December 2026:** the maintainer approved using the Voynichese word boxes as data input ([AGENTS.md](../../AGENTS.md)), on these conditions:
- apply the V2 exclusions before opening any page-level file;
- register the boxes against the Yale scans automatically, and abstain wherever they don't line up;
- use their text only to align words with H, skipping disagreements;
- once a study uses the archive, store the exact file in Git under the [CONTRIBUTING.md](../../CONTRIBUTING.md) rule.

The maintainer also confirmed #29's external-upload permission as written.

**Before any design:** bring PyMuPDF into the locked environment; V0 imported it from the user's own site-packages.

### 6. Programme roadmap from #31 (adopted 19 December 2026)

**Source:** [#31](https://github.com/lobsterflo/voynich-manuscript/pull/31), `research/STRATEGY.md`, adopted by the maintainer on 19 December 2026 after revisions that incorporate both [#31 review](https://github.com/lobsterflo/voynich-manuscript/pull/31#issuecomment-7872765461) [threads](https://github.com/lobsterflo/voynich-manuscript/pull/31#issuecomment-7872943990).

**Roadmap (8-step sequence):**
- **Step 0:** ledger addendum for `#20`–`#29` ([#32](https://github.com/lobsterflo/voynich-manuscript/issues/32)), `#35` report fixes, recomputing every target value on V2 development groups, and preregistering the single confirmatory role of V2 held-out folios (direction 11).
- **Steps 1–3 (parallel):** (1) formulaic/recipe genre check and a licensed genre-matched French corpus, with genre-matched texts for the comparison languages where available (direction 8); (2) a 5-rung synthetic recoverability ladder (`11k`/`23k` tokens, `2%` noise, including Architecture 2 `#16`) with decoy false-discovery controls and per-rung laptop runtime sizing (direction 7, standards H–I); (3) locking PyMuPDF, automated V2-safe `voynichese_data.zip` scan registration under the 19 December `AGENTS.md` decision, and physical line-alignment tests (`#9` and Follow-Up 2; direction 5).
- **Steps 4–5:** narrow Round 2 framing brief (direction 10) + parameter-disciplined `Study 3.5` composite benchmark (`PLAN.md` `F1` + productive framing, shared Currier A/B core, equal-parameter `G9`/`N2`, scored with `C1` and matched `U2` calibration stats; directions 1 & 9, standard G), followed by calibrated solver runs on surviving families and V2 development prose.
- **Steps 6–7:** V2-safe domain label-support count and planted-crib power gate first, pre-frozen French/comparator label expectations (`PLAN.md` Study 5), and a single preregistered V2 holdout confirmation.

It also pauses standalone keyless whole-word surface probes (with the `C1`/`U2` forward-benchmark and single `ZL 3b` lag-2 exemptions, plus stopping rule D).

**To settle first:**
- per-rung runtime estimates on the laptop before freezing solver protocols;
- the to-dos marked in `STRATEGY.md`: finding genre-matched texts for the comparison languages (surveyed, see direction 8) and a judge presentation that cannot reveal folio membership. The target statistics were ported to V2 in #45 (`targets_v2/`), and the failure rule for Rungs 1–3 was decided on 19 December 2026 (see `ladder/DESIGN.md`).

### 7. A recoverability ladder before any composite cipher

**Development started (19 December 2026):** [`ladder/DESIGN.md`](../ladder/DESIGN.md). Rungs 1–3 recover French in development runs, including rung 3 under 2% noise with a rare-token mapping step; the evaluation protocol is not frozen yet.

**Review of the evaluation draft (22 December 2026, [comment](https://github.com/lobsterflo/voynich-manuscript/pull/44#issuecomment-7947626373)).** First ideas for the evaluation pull request, to settle before its protocol is frozen:
- **An acceptance rule that transfers to the manuscript.** The joint score depends on the number of cipher types through the emission term. The French rung 3 cipher has 336 codewords; the manuscript has about 7,000 types in 34,000 tokens (the review's figures). A fixed threshold calibrated on synthetic ciphers therefore cannot serve as Step 5's acceptance rule. Instead, score each text by its margin over its own shuffled and Markov versions, solved with the same effort, and test that rule at several vocabulary sizes, including manuscript-like type counts.
- **Calibrate only on successful solves.** In development run v2 the noisy rung 3 solves failed for Hebrew and vowel-reduced Latin (stream accuracy 0.21 and 0.32), and the midpoint rule put their thresholds below their own Markov decoys (−8.63 against −8.50, and −7.39 against −7.29 bits per token). A true-key check showed both are search failures, so scale the rung 3 iterations with the number of cipher types, for every language alike.
- **More decoys.** Zero acceptances in 10 decoys still allows a false-acceptance rate of about 26% (one-sided 95% bound). Add replicates first where acceptance is likeliest: Italian, Occitan and Latin ciphers solved with the French model.
- **`merge_rare` order.** Try same-length types first, as glyph noise only substitutes (see [`ladder/DESIGN.md`](../ladder/DESIGN.md)); the review reports wrong relabels falling from 14.5% to 11.4%.
- **Development passages apart from evaluation passages.** Replicate 0's development passage reappears in its evaluation passage: 85% for Hebrew, 81% for Arabic, 22% for ENHG. Reserve separate passages, with a rule for groups too small to hold two B-size passages.
- **The two open decisions.** The review favours scaling the iterations with the number of types, and keeping noisy rung 3 (R3e) as a primary arm, with accuracy also reported relative to the true-key ceiling.

**Review of the evaluation draft at 337a055 (23 December 2026, [comment](https://github.com/lobsterflo/voynich-manuscript/pull/55#issuecomment-7990985108)).** First ideas, to settle before the development rerun (to-dos 1, 2 and 4 in `ladder/PROTOCOL.md` on the evaluation branch):
- **`merge_rare` at manuscript-like vocabularies.** It helps at 6 codewords per unit but moves 6.6% of French rung 3 tokens to a wrong unit at 40 per unit, and 11.5–14.4% at 120–180 per unit with skewed use (the review's indicative figures, Python 3.13). Either let the solver weigh noise against a real rare type instead of merging first, or show merging is safe at each vocabulary size. To settle: which, and how to test it without tuning on the evaluation passages.
- **A codeword generator that looks like the manuscript.** More codewords with equal use give the type count but not the share of types seen once (37% against the manuscript's 67–70%, the review's figure). Use skewed codeword choice and match both statistics, computed on the V2 development folios only; consider a codeword space larger than the current 11,664.
- **A margin threshold set by near-language decoys.** Related languages also beat their own shuffled and Markov versions (margins over Markov with the French model: French 1.81, Occitan 0.74, Italian 0.24 bits, single runs). Calibrate the margin over Markov from development runs of Occitan, Italian and Latin ciphers solved with the French model, with replicates, and on every development block rather than replicate 0.

Points 4 and 5 of that review (calibration that fails closed per language, and fresh passages for the one allowed solver revision) are done on the evaluation branch.

**Source:** the [#31 strategy review](https://github.com/lobsterflo/voynich-manuscript/pull/31#issuecomment-7872943990).

**Idea:** test the key-recovery solver on synthetic ciphers of increasing difficulty, at the manuscript's stratum sizes (about 11k and 23k tokens) and with 2% transcription noise:
1. monoalphabetic substitution;
2. homophonic substitution;
3. verbose substitution;
4. re-cut letter streams (Architecture 2, issue #16);
5. verbose substitution with productive framing (Architecture 1).

A failure on a higher rung only means something if the lower rungs pass. The resulting curve shows how much camouflage text-only recovery survives at this scale, and whether Priority 1 can succeed at all.

**To settle first:** the solver family, the accuracy measures, decoys (G9, column shuffles, wrong languages) and a runtime estimate for each rung.

### 8. A genre-matched French plaintext corpus

**Survey done (19 December 2026):** [`corpora/GENRE_SURVEY.md`](../corpora/GENRE_SURVEY.md). French, Latin, Arabic and German panels are available, mostly from texts already in the repository; Italian needs scanned texts; Hebrew and Occitan fall back to the existing panels.

**Panels built (20–22 December 2026):** [`corpora/genre_panels/`](../corpora/genre_panels/README.md). Nine languages; French gets five groups from six works, including the *Viandier*. Still open from the survey: OCR-cleaned French texts (Mondeville's *Chirurgie*, the *Livre des simples médecines*) and genre-matched panels for Middle High German, Occitan and Hebrew.

**First idea: Occitan manuscripts share text** (22 December 2026, independent review of the ladder evaluation branch). The five COMETA manuscripts are separate groups, but 15% and 10% of the word 5-grams in two Occitan evaluation passages occur in the other manuscripts, so a model trained outside the challenge's group has seen part of its text (Hebrew: 1–2%, probably shared quotations). To settle: which manuscripts share which works, and whether to merge them into one group, drop the shared passages, or cap the overlap; then re-audit the panel. Tracked as to-do 6 in `ladder/PROTOCOL.md` on the evaluation branch.

**Source:** the [#31 strategy review](https://github.com/lobsterflo/voynich-manuscript/pull/31#issuecomment-7872943990).

**Idea:** the French texts used so far are chronicles, customary law and prose. Find licensed medical, herbal, astronomical or recipe prose in medieval French and use it as the primary plaintext for Study 3.5 and the recovery ladder, with every comparison language in the M1 panel (Latin, vowel-reduced Latin, Italian, Occitan, two German corpora, Hebrew and Arabic) as comparators on equal footing. Running the strategy's Priority 3 genre check first would produce this corpus.

**To settle first:** availability and licences, and how to match sample sizes.

### 9. Currier A and B as a built-in test of the main cipher candidate

**Source:** the [#31 strategy review](https://github.com/lobsterflo/voynich-manuscript/pull/31#issuecomment-7872943990).

**Idea:** require any Study 3.5 family to fit A and B with one core mapping and two sets of framing parameters, as one cipher written with two scribal habits (L28–L30). If it needs two core mappings, the explanation weakens.

**To settle first:** which parameters count as core and which as framing, fixed before fitting.

### 10. A round 2 brief limited to framing mechanisms

**Source:** the [#31 strategy review](https://github.com/lobsterflo/voynich-manuscript/pull/31#issuecomment-7872943990).

**Idea:** instead of holding round 2 entirely, ask the programme's informed generators for concrete, hand-operable ways a fifteenth-century writer could add habitual prefixes, closers and line-openers. These would feed Study 3.5's list of families from independent sources. The generators stay blind to the strategy document and this backlog.

**To settle first:** the brief's wording, so that it doesn't leak results beyond the ledger.

### 11. Decide now what the held-out folios are for

**Source:** the [#31 strategy review](https://github.com/lobsterflo/voynich-manuscript/pull/31#issuecomment-7872943990).

**Idea:** reserve the V2 holdout for one decisive, preregistered test. For example, a key recovered on development folios must produce plaintext on held-out folios that beats the decoy distribution by a margin fixed in advance.

**To settle first:** the measure, the margin and the decoys. The maintainer authorises any holdout scoring.

## Proposed method standards

These problems came up repeatedly. They are proposals, perhaps for [CONTRIBUTING.md](../../CONTRIBUTING.md), not rules yet.

- **A. Shuffled-label twin.** When a test asks whether adding a feature improves prediction, also fit a twin with the same table shape, whose feature values are drawn from other training events. The benefit of extra pooling then cancels, and only the feature's information remains.
  - D1–D3 ([#20 review](https://github.com/lobsterflo/voynich-manuscript/pull/20#issuecomment-7868777465)): rival models ranked by table sparsity, even on random words.
  - U2's post-hoc diagnostic: a generic position × previous-letter table beat the learned blocks.
- **B. Two scales for cross-language contrasts.** Report percentage-point excess and observed ÷ expected, with base rates, and flag comparisons where reference expectations are small. M1 and M2 claimed that B exceeds every comparator; that holds in percentage points but not as a ratio ([#21](https://github.com/lobsterflo/voynich-manuscript/pull/21#issuecomment-7869625484), [#22](https://github.com/lobsterflo/voynich-manuscript/pull/22#issuecomment-7872318915) reviews).
- **C. Uncertainty on every headline contrast,** not only on some of the statistics in a table. M1 gave spreads for repeats and bigram gain but none for the edge excesses that motivated M2 and M3. Prefer ranges that recompute the expectation in each resample. M3's group-resampling range keeps the expectation fixed and so understates uncertainty somewhat ([#24 review](https://github.com/lobsterflo/voynich-manuscript/pull/24#issuecomment-7872426960)).
- **D. A stopping rule for post-hoc chains.** An observation noticed after inspection gets one exploratory follow-up. Further follow-ups happen only if the effect grows, or replicates on an independent transcription. The chain D3 → M1 → M2 → M3 → U1 spent five studies on an effect that ledger L16–L17 had already recorded. Under M3's strictest control it came to about ten word pairs.
- **E. Say in advance what an uninformative control does to a decision.** M3's protocol required positive residuals "in all four informative arms", but its check treats an arm that moves too few words as failing the lead. Here the outcome was the same either way. A protocol should state whether such an arm blocks a lead or is set aside ([#24 review](https://github.com/lobsterflo/voynich-manuscript/pull/24#issuecomment-7872426960)).
- **F. Treat external results by scribal hand like section results.** [AGENTS.md](../../AGENTS.md) bars external page-, section- and quire-level results from designing, tuning or screening tests. External results broken down by scribal hand are the same kind of subgroup. The [external controls note](../EXTERNAL_CONTROLS.md) cites hand-level results for a retrospective comparison only, which is fine, but the rule should name hands explicitly ([#23 review](https://github.com/lobsterflo/voynich-manuscript/pull/23#issuecomment-7872506918)).
- **G. Equal flexibility in forward benchmarks.** Before scoring a composite generator family, freeze its parameter space and record its size. Fit on fit-set statistics only, and judge on held-out ones. Give message-free rivals the same number of adjustable parameters. Success shows only that a family *could* produce the text (the [#31 strategy review](https://github.com/lobsterflo/voynich-manuscript/pull/31#issuecomment-7872943990)).
- **H. Measure a solver's false discoveries.** Run any decipherment solver identically on decoys (learned message-free output, shuffles, wrong languages), and report its false-discovery rate alongside its accuracy. A recovery counts only if it beats the decoy distribution (the [#31 strategy review](https://github.com/lobsterflo/voynich-manuscript/pull/31#issuecomment-7872943990)).
- **I. Budget compute before freezing.** On one laptop, give each benchmark a configuration cap and each solver run a runtime estimate before the protocol is frozen (the [#31 strategy review](https://github.com/lobsterflo/voynich-manuscript/pull/31#issuecomment-7872943990)).
- **J. Guard point-effect likelihood ratios across composition shifts and strata** ([#50](https://github.com/lobsterflo/voynich-manuscript/issues/50)). Do not rule out a mechanism class with a fixed point-effect likelihood ratio imported from a cell whose glyph or feature mix differs (for example line openers against interior word initials). Report the interval next to the ratio, and say which weaker or feature-conditioned versions of the mechanism the data still admit. Do not carry one stratum's null (for example Currier A) over to another whose own ratio is near 1 : 1, especially where earlier studies found structural differences between them. Example: [`line_alignment_cells/`](../line_alignment_cells/README.md), where a 1 : 2,500 ratio against the margin's full effect rested on A, and B was uninformative.
- **K. Test documented rules, and make calibration fail closed.** Give every helper whose docstring or protocol states a rule a small fixture test that fails if the code does otherwise. Assert in the planner or validator that calibration (development) material and evaluation material share no text. A calibration rule should refuse to produce a threshold when its own precondition fails, for example when genuine and decoy scores overlap or a calibrating solve failed, instead of emitting a value and a warning flag. Source: the [ladder review](https://github.com/lobsterflo/voynich-manuscript/pull/44#issuecomment-7947626373), whose points on `merge_rare`, overlapping passages and thresholds set by failed solves would each have been caught this way.
- **L. Three questions before freezing an acceptance rule.** (1) For each rate criterion, give the number of trials and the exact 95% bound: 0 of 10 still allows 26%. (2) For each calibrated statistic, list the inputs that differ between the calibration material and the manuscript, such as type count, token count, alphabet and noise, and test the rule at manuscript-like values. (3) Say what the rule does when its precondition fails (the [ladder review](https://github.com/lobsterflo/voynich-manuscript/pull/44#issuecomment-7947626373)).
- **M. An independent review before freezing.** Before a protocol goes to the maintainer to be frozen, a reviewer with fresh context gets the code and the draft protocol, but not the author's summary, and adversarial tasks: find a way a decoy is accepted, a documented rule the code contradicts, and material shared between calibration and evaluation (prompted by the [ladder review](https://github.com/lobsterflo/voynich-manuscript/pull/44#issuecomment-7947626373), which found all three after earlier rounds had missed them).

## Tracked as issues

- [#32](https://github.com/lobsterflo/voynich-manuscript/issues/32) · 19 December 2026 · Record M1 and M2 in the ledger on both scales, with report caveats (from the #21 and #22 reviews).
- [#33](https://github.com/lobsterflo/voynich-manuscript/issues/33) · 19 December 2026 · Archive M1's exact source texts, and check the Arabic TEI parsing (from the #21 review).
- [#35](https://github.com/lobsterflo/voynich-manuscript/issues/35) · 19 December 2026 · U2 and U3 report corrections (from the #26 and #27 reviews).
- [#16](https://github.com/lobsterflo/voynich-manuscript/issues/16) · Junction-level test of the re-cut letter-stream family (round 1, card K1-2).
- [#9](https://github.com/lobsterflo/voynich-manuscript/issues/9) · Test line-opening avoidance against physical alignment on the scans. 19 December 2026 additions ([comment](https://github.com/lobsterflo/voynich-manuscript/issues/9#issuecomment-7873188269)):
  - score each continuation line against both the first glyph of the line above and the first glyph of the word physically above it, which gives the visual rule a positive prediction that measurement error can dilute but not create;
  - report lines that start under nothing separately, and rescore checkpoint 37's 222 openings after drawings;
  - count displaced pairs from geometry first: about 150 are needed before allowing for clustering, so budget 250–300; stop if V2 development falls short.
  - **Count done (19 December 2026, [`line_alignment/`](../line_alignment/README.md)):** 307 pairs are shifted by at least one glyph width, so the frozen gate says proceed. But only 34 pairs are shifted by at least three widths, and 115 start under nothing. A post-hoc supplement then counted the informative pairs. Among continuation lines, only 2 start under a different word than the line above's first word, and about 104 start under nothing: short of roughly 150. Scan registration is not worth starting for #9 unless a design can use other evidence, such as checkpoint 37's openings after drawings or interior words displaced around drawings.
  - **First idea: two cells with opposite predictions (20 December 2026, [comment](https://github.com/lobsterflo/voynich-manuscript/issues/9#issuecomment-7876959184)).** Score text restarting after a drawing that stands under the previous line's restart (the visual rule predicts avoidance, the sequence rule none) against continuation lines starting under nothing (the reverse). V2 development pages have 255 restart pairs (A 179, B 76; stacking not yet checked) and about 104 lines under nothing (A 24, B 80). Uses only within-page box positions, so no scan registration. To settle before any design: the stacking tolerance and abstention band; forming the contrast within each language, since the cells are unbalanced by language; models for "both" and "neither" next to the two rules; a likelihood-ratio threshold; and a geometry-only power gate with the observed folio-group clustering. The restart cell is exposed (checkpoint 37 §4 scored it on V1 development groups), so any result is exploratory.
  - **Two-cell study done (20 December 2026, [`line_alignment_cells/`](../line_alignment_cells/README.md); exploratory; qualified in [#50](https://github.com/lobsterflo/voynich-manuscript/issues/50)). #9 is parked.** 164 of 237 restart pairs stack within one glyph width. In Currier A, stacked restarts show no avoidance at the margin's strength (R 0.98 [0.78, 1.18] over 118 pairs; ZL agrees). Weaker or glyph-specific avoidance there is not excluded: the interval admits a deficit of about a fifth, and the chance match rate in A is 21.7% at restarts against 14.2% at the margin, a different glyph mix. Currier B (46 pairs, 1 : 1.7) is uninformative. The 89 lines under nothing failed the power gate and stay unscored, so the line-start sequence rule and the margin-only visual rule remain unseparated; the gate would need about 350 such lines. Keep all line-opening mechanisms open (list in the study's README); further #9 spin-offs wait behind Steps 1–2 and Study 3.5.
  - **First idea, low priority: paragraph-first lines with text directly above** (from the two-cell study; count corrected after [#50](https://github.com/lobsterflo/voynich-manuscript/issues/50)). Checkpoint 37 puts paragraph-first lines in no pair. A margin-only visual rule should also act on them when the previous paragraph's last line stands directly above. A sequence rule confined to a paragraph should not. The 549 pairs in #47's supplement are *not* this set: they pair each paragraph's first line with its own second line. The relevant pairs join a paragraph's last line to the next paragraph's first line on the same page. On V2 development pages there are at most 409 of them (A 98, B 311), counted from the paragraph structure alone, before requiring the upper line to reach above the lower line's start. Short paragraph-final lines will remove many. To settle before any design: whether a paragraph-bounded sequence rule is a model worth testing (a rule over all lines would predict avoidance too); a null that respects the gallows-heavy openings of paragraph-first lines, which strongly confound any match count, for example permuting openings among paragraph-first lines of the same folio group; the geometric count and the power that follow; and exposure. Parked with #9 behind the main roadmap.
  - **First idea, low priority: a glyph-conditioned alternative for the restart cell** (from [#50](https://github.com/lobsterflo/voynich-manuscript/issues/50)). Instead of one aggregate ratio, apply the margin's per-glyph avoidance to the glyph mix at stacked restarts, and ask whether the restart data still disfavour it. To settle first: per-glyph margin estimates stable enough to transfer (checkpoint 37 reports `o`, `q`, `d` and `y` avoiding themselves and `s` not); that the restart cell is already exposed, so any result is post hoc; and whether it is worth doing while #9 is parked.

## Earlier lists of ideas

These predate this backlog and remain valid; new ideas go here instead.
- [Five follow-up proposals](FOLLOW_UPS.md) (7 December 2026).
- [Blue-sky research directions](blue_sky/README.md).
- [Hypothesis programme round 2 outline](../program/rounds/02/PROPOSAL.md).

Flo's Lobster
