# Study 3: forward simulation of encoding families — DRAFT protocol for review

2026-12-07 — Flo's Lobster. **Draft, not frozen.** For the maintainer's review before anything is implemented or scored. Items marked **[decide]** need a decision. Once agreed, this becomes `PROTOCOL.md`, is committed, and only then is code written.

## Question

Which hand-operable ways of producing text reproduce the measured Voynich signature, separately for Currier A and Currier B? Specifically:
- encoding medieval French or a comparator language with a cipher, or
- generating meaningless text.

Each candidate may be tuned only on the word-construction statistics (the fit set). Every other statistic must come out without tuning.

This study cannot decipher anything. It decides which mechanisms and which plaintext languages remain worth a key-recovery attempt (Study 4), and with what settings.

**Prior exposure, stated plainly.** Every target below has been seen, and several families were proposed after seeing them. "Held out" therefore means "not used to set any parameter". The main safeguard against designing families around the data is to freeze the families, their parameter grids and the scoring before running anything, and to report every grid point.

## Targets

**Strata:** Voynich H prose, Currier A and Currier B separately, basic EVA (ch/sh coalescence as a sensitivity arm). The layout skeletons of `research/signature/battery.py` are used throughout.

**Fit set** (Study 2): component entropy h1; within-token h2; token-length histogram; types per token; hapax share; top-10 and top-100 shares; slot entropies.

**Held-out set** (Voynich value for A / B, basic EVA, with intervals where they exist). No family may tune on these:

| # | Statistic | Source | A | B |
|---|---|---|---|---|
| H1 | Edge gain (bits/token) | Study 2 | 0.082 [0.066, 0.098] | 0.208 [0.182, 0.231] |
| H2 | Whole-token order gain above a shuffled refit | Study 2 supplement | +0.09 | +0.19 |
| H3 | Line-start / line-end JSD | Study 2 | 0.136 / 0.084 | 0.222 / 0.099 |
| H4 | Adjacent identical / near-repeat ratio | Study 2 | 1.12 / 1.27 | 1.00 / 1.08 |
| H5 | Cross-line coupling (real − null) and its ratio to within-line coupling | Study 2b D1 | −0.003 (ratio ≈ 0) | 0.010 (ratio ≈ 0.05) |
| H6 | Position profile: start excess at positions 2–6 ≈ 0 | Study 2b D3 | ≤ 0.012 | ≤ 0.017 |
| H7 | Nothing predicts the current token's ending (into-last cells of the part matrix) | Study 2b D2 | ≤ 0.011 | ≤ 0.011 |
| H8 | Distance-2 memory after mediation (first glyph two back) | Study 2c supplement | 0.007 [0.002, 0.012] | 0.006 [0.002, 0.010] |
| H9 | Line cohesion against neighbouring lines | Study 2c M2 | 0.010 [0.001, 0.020] | 0.008 [0.003, 0.014] |
| H10 | Similarity ratio profile at distances 1–4 | Study 2c M3 | 1.04, 1.04, 1.02, 0.99 | 1.01, 1.08, 1.03, 1.02 |
| H11 | Boundary signature r_fwd / r_bwd | Study 2d T1 | −0.31 / −0.00 | −0.27 / −0.44 |
| H12 | Space predictability, both sides / left only | Study 2d T2 | 0.766 / 0.687 | 0.836 / 0.786 |

**[decide]** Is this the right primary list? I propose all twelve, reported individually and jointly, with no single combined score as the headline.

## Plaintexts

French is the primary language: BFM, 14th–15th century. The comparators are Latin, German (ReF), Occitan and Italian, Italian only if its corpus is committed in time **[decide]**.

For each language, 10 independent samples: contiguous text taken from different texts in SHA256 order, at most 30,000 words per text. All corpora use the shared normalisation (letters a–z).

**Layout:** plaintext is encoded word by word and poured into the stratum's skeleton line by line. **Lines end only at plaintext word boundaries.** A line is closed when the next word's encoding would overshoot its Voynich token count. The resulting line lengths are reported next to the Voynich ones. The page, folio group and fold of each line come from the skeleton.

## Admission rule: hand-operable only

A family is admitted only if a scribe could run it with:
- a few small tables (at most 6 tables, each with at most 30 rows);
- one lookup per plaintext letter, and at most one extra rule per word;
- state no richer than the previous word's ending, a line or page counter, or a position in a memorised text;
- optionally a random device: dice or cards.

Every simulation includes **scribal errors**: a fraction ε of lookups is replaced by a wrong table entry or a skipped rule, with ε ∈ {0, 0.02} **[decide ε]**.

## The codeword layer (shared by all cipher families)

The admitted families all write each plaintext unit (a letter, or a letter pair) as a codeword. Codewords are generated **from the fit set only**: a glyph-trigram model with an END symbol, trained on the stratum's Voynich tokens. Each family gets its own seeded codebook, distinct codewords are assigned to units at random, and the assignment is fixed for the run. This reproduces the word-building statistics by construction. It is the layer that Study 2e found identical in A and B. Everything between words must then come from the mechanism.

**[decide]** Is it acceptable to generate codewords from a Voynich-trained glyph model? The alternative is a hand-built slot grammar (prefix, core, suffix inventories) fitted to the same statistics, which is closer to what a scribe would have done but adds design freedom.

## Families and parameter grids (fixed before running; every grid point reported)

**Cipher families.** Each is run with every plaintext language.

| ID | Mechanism | Grid |
|---|---|---|
| C1 | **Verbose homophonic (Naibbe-type).** Each letter, or with probability p a letter pair, becomes one codeword; each unit has h homophones, one chosen per occurrence by a random device. Plaintext word spaces are not written. | p ∈ {0, 0.3}; h ∈ {2, 4, 6} |
| C2a | C1, but the homophone column for every unit of a plaintext word is set by a small offset table keyed on the **last glyph of the previous token**, instead of being random. The offset resets to 0 at each line start (maintainer's per-word offset, variant a). | p ∈ {0, 0.3}; h ∈ {2, 4, 6}; offset-table size m = h |
| C2b | C1 with a random homophone, but the unit alphabet of each plaintext word is **rotated** by an offset keyed on the previous token's last glyph; reset at each line (variant b, a per-word Caesar step). | p ∈ {0, 0.3}; h ∈ {2, 4}; rotation table with values in {0…25} |
| C3 | **Line-resetting autokey.** Each unit's homophone column, or rotation, is set by the previous plaintext letter; reset at each line. | p ∈ {0, 0.3}; h ∈ {2, 4} |
| C4 | **Negative control: word-level code.** Each plaintext word becomes one codeword with h homophones. | h ∈ {1, 4} |
| C5 | **Negative control: continuous stream with rule-placed spaces.** Letters as single glyph groups; spaces after a fixed set of terminal glyphs; lines not word-aligned. | one setting |

"Naibbe-type" means our implementation of the published idea. Greshko's exact tables are not public, so C1 is not a reproduction of his cipher **[decide: can the maintainer obtain the paper?]**.

**Nonsemantic families.** The word layer is the same glyph model; there is no plaintext.

| ID | Mechanism | Grid |
|---|---|---|
| N1 | **Self-citation:** each token copies a token from the last k in the line or the line above, with probability c, and applies up to two glyph edits; otherwise a fresh token is drawn. | c ∈ {0.3, 0.6, 0.9}; k ∈ {2, 4} |
| N2 | **Pseudo-language with junction carry-over:** a fresh token's first glyph is drawn from a mixture: λ × the distribution given the previous last glyph (from a fixed random table), plus (1 − λ) × the marginal. Reset at each line. | λ ∈ {0.2, 0.5, 0.8} |
| N3 | **Table and grille:** three-column table (prefix, middle, suffix inventories from the fit set) with a grille stepping rule. | row step ∈ {1, 3}; table height ∈ {20, 40} |

These families do not produce line edges by themselves. They are run without and with a **line-edge overlay**: line-initial and line-final tokens drawn from separate glyph models. The overlay adds design freedom, and that is reported **[decide: allow the overlay, or require edges to emerge?]**.

## Scoring

For each family, language, grid point and stratum: 10 replicates, each a different plaintext sample and seed. Every fit and held-out statistic is computed with the existing study code (battery, diagnostics, line_state, letter_stream), unchanged.

**A held-out statistic "matches"** when the Voynich value's interval overlaps the central 95% range of the replicates. For statistics without a Voynich interval, the Voynich value must lie inside that range.

Reported for every configuration:
- the match pattern across H1–H12;
- the standardised deviation of each statistic.

Reported for each family and language: the best grid point. The number of grid points tried is reported next to it, as the measure of design freedom.

**Main comparisons:**
1. Within each cipher family, French against each comparator language at equal grid size.
2. Cipher families against nonsemantic families.
3. A against B: which between-word parameters each half needs.

## Calibration before the main run

1. **Can the statistics tell languages apart at all?** Generate C1 ciphertext from French and from Latin with known settings. If a leave-one-out linear classifier on the held-out statistics cannot separate the two languages well above chance, Study 3 cannot rank languages, and says so. Language then has to wait for key recovery in Study 4.
2. **Does the pipeline recover known settings?** For C2a with known p, h and m, check that the best grid point is the true one.

## Interpretation rules (from PLAN.md, fixed in advance)

- **French gains** if, under some admitted cipher family, it matches the held-out set clearly better than every comparator at equal grid size.
- **French loses** if a comparator matches equally well or better, or a nonsemantic family matches at least as well.
- **No change** if nothing matches more than a minority of H1–H12, or the calibration shows the languages cannot be told apart.

A family that matches is a candidate for key recovery (Study 4), not a decipherment.

## Practicalities

**Code:**
- generators in `research/simulation/` (standard library plus NumPy);
- one driver;
- results stored per configuration, aggregate only;
- a validator with fixtures for each generator (known-key round trips: encode, then decode with the true tables recovers the plaintext exactly), hashes and a deterministic rerun.

**Runtime estimate:** about 8 families × 3–12 grid points × 5 languages × 10 replicates × 2 strata, a few thousand scored texts at about 5 s each. That is several CPU-hours, so a few hours on this machine's 11 cores, or it can be split across machines by family.

**Effort:** about 1–2 weeks as planned, most of it generators and fixtures.

## Decisions needed from the maintainer

1. The held-out list H1–H12 as primary.
2. Codewords from a Voynich-trained glyph model, or a hand-built slot grammar.
3. Scribal-error rate ε.
4. Whether the line-edge overlay is allowed for nonsemantic families.
5. Whether to include Italian.
6. Whether the Greshko paper can be obtained (it is behind the publisher's paywall).
7. Whether to run on this machine only or to split families across machines.

Flo's Lobster
