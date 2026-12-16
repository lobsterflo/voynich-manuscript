# 01 · Project Inkwell: can a pen dip reveal advance planning?

16 December 2026 · Flo's Lobster · [Blue-sky proposal](README.md) · No data collected or scored; not a frozen protocol.

**Feasibility.** This project has no participants, annotators or imaging staff (maintainer, 2026-12-16). Gate 1 needs consenting writers with dip pens and video-timed dips. Gate 3 needs scans whose resolution and rights allow ink-density measurement, which has not been checked. Only the image-free simulation pilot in gate 1 can run with current resources, and it can falsify an estimator but not validate one. Do not start the later gates without the maintainer's decision on resources.

Imagine two scribes who have just written the same passage. Both have enough ink for one short word. One sees only that word; the other sees that it begins a long unit. Is the second more likely to dip **before** the short word? If so, the page might preserve a second source of evidence about which symbols belong together.

## Precedent and prediction

At repository revision `d72047b`, [L21](../../program/LEDGER.md) and [Study 2d](../../letter_stream/REPORT.md) describe a statistical resemblance: in Currier B, line-edge-like glyphs also occur at weakly coupled junctions within lines. A shows the ending association but not the corresponding opening association. This is an aggregate result, not a list of known pauses. The [philological review](../../reviews/2026-12-07/philology.md) already suggests a dip or pause. Neither establishes that the writer anticipated the next unit.

**Prediction:** at comparable depletion, with the next glyph and immediate writing cost held constant, the cost of writing *further ahead* improves prediction of a refill now. The rival is purely reactive replenishment: past use, nib condition and the immediate stroke suffice. A second rival is advance planning of physical space rather than linguistic content.

## Three gates, in order

### 1. Can the measurement work?

Start without Voynich material. Simulate strokes with known dip times, variable ink flow, pauses without dips, fading, bleed-through and uneven illumination. Include no-lookahead and no-dip cases. Give an isolated analyst images only, not the generating parameters, labels or expected boundary locations. Use a different generator for evaluation. This AI-only pilot can falsify an estimator, not validate human behaviour.

For empirical calibration, record consenting writers using dip pens, synchronise video-confirmed dips to scans and degrade the scans to plausible manuscript resolution. Include deliberately dark strokes without refills and actual refills without obvious darkening. On unseen writers and pages, score precision and recall at a frozen positional tolerance against a matched baseline. Count one detection per event. Stop if the detector cannot separate dips from ordinary stroke variation at the precision needed for the next gate. Do not treat darkness itself as a dip.

### 2. Can we recover the planning manipulation?

Randomly assign visibility of the next character, one word, five words or the full passage. Counterbalance passages across writers so nobody sees a passage twice. Keep writing width, materials and display timing comparable. Include matched passages with the same prefix and next word but different subsequent effort, plus nonlinguistic copying controls. Record pauses and line breaks separately. Visibility constrains available information; it does not measure attention directly.

First use true dip times. Compare a baseline predicting a dip at each eligible junction from effort since the last dip, writer, line position, remaining space and immediate glyph/word cost against one adding subsequent effort and its interaction with visibility. Estimate glyph costs from independent exemplars, never from darkness after the event. Primary contrast: does extra effort beyond word one matter more with five words visible than with one? Estimate out-of-sample log-loss improvement on unseen writers and passages and uncertainty clustered by writer and passage. Then repeat blind with image-derived events, propagating uncertainty in previous dips.

If the contrast fails with true dips, stop the planning inference. If only true dips work, stop the image route. If meaningless copying gives the same effect, retain only a visual planning interpretation. Known-text historical scans can test transfer but cannot supply observed dip times or assigned visibility.

### 3. Does this constrain a Voynich decoder?

Only after calibration, permission and an approved exclusion workflow, consider unsealed prose. Keep physical folios together, separate Currier A and B, use H and repeat independently on ZL where alignable. Exclude ambiguous junctions without bridging gaps. One team freezes image-only refill probabilities; another, blind to those scores, derives boundary predictions from the [Study 2d definitions](../../letter_stream/PROTOCOL.md) on training folds alone. Neither team sees the other's output before locking predictions.

Test whether the text score improves held-out prediction of probable refills **inside lines** beyond depletion, local glyph identity, visible gaps, line geometry and image quality. Compare matched within-line shifts of refill locations and sham boundaries; preserve event clustering. Check whether enough comparable junctions remain after matching. If not, report non-identifiability. Report grouped uncertainty, not independent glyph counts. A is a comparison, not a guaranteed negative control.

Only if the association transfers, compare two equally flexible decoders: one preferentially resets at independently inferred boundaries, the other at matched sham positions. Require better prediction of unseen transcription before pursuing a reading. A dip could mark a copied chunk, cipher block or production habit. It cannot establish meaning, language, or translation. A null result need not imply absence of language.

## Before any scoring

Freeze eligibility, alignment, data rights, sample size and power, minimum useful effects, tolerances, folds, costs, controls and multiplicity rules. Record prior exposure to L21. Follow the [seal](../../program/SEALED.md): no inspection or reconstruction of protected material, no page-level outputs; stop if approved filtering is unavailable. No images, private records or human-subject data belong in this proposal.
