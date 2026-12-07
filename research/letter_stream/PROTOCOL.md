# Study 2d: are Voynich tokens letters of a continuous plaintext? — frozen protocol

2026-12-07 — Flo's Lobster. Log checkpoint 29. Tests the maintainer's question whether the text is continuous letter by letter. Frozen before any value in this study is computed.

**Exploratory.** It is motivated by checkpoints 27–28, and by an informal check, made after seeing them, that word-initial and word-final letters in French, Latin, German and Occitan differ from word-internal letters by JSD 0.14–0.27 bits, comparable to the Voynich line-edge effects.

**Data and settings.**
- Public H prose skeletons (`research/signature/battery.py`), Currier A and B separately.
- Basic EVA is primary; ch/sh coalescence is a sensitivity arm.
- Comparison plaintexts, 14th–15th-century BFM French and the checkpoint 26 corpora (Latin, German ReF, Occitan), each concatenated in SHA256-of-text-ID order with at most 30,000 words per text.
- Physical-folio folds; seeds derive from 29061408; bootstraps are 2,000 folio-group draws (numpy PCG64, seed 29061408).
- Aggregate output only.

Two readings are tested:
- **(a)** The Voynich glyph stream is itself continuous and spaces are placed by glyph context (T2).
- **(b)** Each Voynich token encodes a plaintext letter or letter group, and lines end at plaintext word boundaries (T1).

## T1. Boundary signature (primary, reading b)

**Junction events:** within-segment junctions as in Study 2b D1, with x = the previous token's last component and y = the current token's first component.

**Held-out coupling:** the checkpoint 21 model (additive .1 / strength 20) fitted out-of-fold. For each event, g = log2 q(y | x) − log2 p(y).

- **Forward coupling of an ending x:** I(x) is the mean g over events with that x.
- **Backward coupling of a start y:** J(y) is the mean g over events with that y.

**Line-edge likeness**, from all lines of the stratum, with add-0.5 smoothing over the stratum's component alphabet:
- f(x) = log2 P(x as the last component of a line-final token) − log2 P(x as the last component of an interior token);
- h(y) = log2 P(y as the first component of a line-initial token) − log2 P(y as the first component of an interior token).

**Statistics:**
- r_fwd: the event-weighted Pearson correlation between f(x) and I(x), over endings with at least 30 events;
- r_bwd: the same between h(y) and J(y), over starts with at least 30 events.

**Prediction of reading (b):** both correlations are negative. Endings typical of line ends mark plaintext word ends, after which coupling is weak, and starts typical of line starts mark word beginnings. A line-level writing habit makes no such prediction.

**Uncertainty:** folio bootstrap, recomputing I, J, f and h from per-group sums in each draw.

**Rule:** the **boundary signature is present** in a stratum if both r_fwd and r_bwd are negative with intervals excluding zero (basic EVA).

**French letter reference (calibration, not a test).** The French word stream is laid out as lines of single-letter tokens. For each Voynich line, in order, whole words are appended until the line's letter count first reaches its certain-token count, so lines break only at word boundaries. Each line is a single segment with the Voynich line's folio group and fold. On this reference compute r_fwd and r_bwd, the line-start and line-end JSD of Study 2, and the Study 2b D1 cross-line versus within-line coupling (real minus order null, 19 replicates, same procedure). This shows what reading (b) gives without homophones; homophones would dilute every value toward zero.

## T2. How predictable are spaces? (reading a)

Within each run of consecutive certain tokens in a segment, concatenate the tokens' components. Every boundary between adjacent components is labelled space or no space.

**Context:** the two components to the left and the two to the right, padded at run edges.

**Model:** P(space | L2, R2) estimated by backoff (L2, R2) → (L1, R1) → the marginal, each level additive with strength 5 toward the next. Out-of-fold over the five folds. Left-only (L2) and right-only (R2) variants use the same scheme.

**Metric:** the fraction of space uncertainty removed, 1 − H(model) / H(marginal), from held-out log loss in bits per boundary. Accuracy at threshold 0.5 is also reported.

**Comparison:** each plaintext's word stream (letters as components, words as tokens) is laid onto the same skeleton with Study 2's `layout()` and scored identically.

**Rule (descriptive):** report whether the Voynich fraction exceeds every comparison language's fraction on the same skeleton, for A and B.

**Interpretation:** far higher predictability than in natural word spacing means token boundaries are fixed by the glyph system: tokens behave as codewords or generated units, or spaces are rule-placed (H16). Predictability no higher than natural word spacing argues against a closed token grammar.

## Validation

The validator only reads and recomputes:
- fixtures for f/h smoothing, the weighted correlation, the word-aligned layout (every line ends at a word boundary and letter totals reconcile), space labelling and backoff;
- that T1's held-out gains averaged over all events equal Study 2b's `within_all` gain (1e-12);
- hashes;
- an optional full rerun outside the repository at 1e-12 relative tolerance.

Flo's Lobster
