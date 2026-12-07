# Study 3: forward simulation of encoding families — frozen protocol

2026-12-07 — Flo's Lobster. Log checkpoint 32. Frozen before any generator is written or any simulation scored. The draft (commit 710b2ee) was reviewed by the maintainer, who delegated the open decisions; the decisions taken are recorded under "Decisions".

## Question

Which hand-operable ways of producing text reproduce the measured Voynich signature, separately for Currier A and Currier B? Candidates are encodings of medieval French or a comparator language, and meaningless generators. Each candidate may be tuned only on the word-construction statistics (the fit set); every other statistic must come out without tuning. This study does not decipher anything. It decides which mechanisms, settings and plaintext languages are worth a key-recovery attempt in Study 4.

**Prior exposure:** every target below has been seen, and several families were proposed after seeing them. "Held out" means only "not used to set any parameter". The safeguards are fixed in advance:
- families, grids and scoring are frozen before running;
- every grid point is reported;
- the number of grid points tried is reported beside every best result.

## Decisions (maintainer delegated, 2026-12-07)

1. **Primary targets:** H1–H12 below, scored as 19 components, all reported.
2. **Codewords** come from glyph models trained on the stratum's Voynich tokens (fit layer). Two construction types are crossed with every cipher family:
   - **K1, closed:** a fixed codebook.
   - **K2, compositional:** a letter-carrying body, with head and tail glyphs chosen per occurrence.

   K2 was added at freezing. A closed letter codebook cannot reach the Voynich type count (7,028 types; hapax share 0.67–0.70).
3. **Scribal error rate:** ε ∈ {0, 0.02}.
4. **Line-edge overlay** is allowed for the nonsemantic families. Because it is fitted to line-edge data, H3 is excluded from their count when it is on, so they are scored out of 17.
5. **Plaintexts:** French (primary), Latin, German, Occitan and Italian.
6. **C1 is "Naibbe-type"**, our implementation: Greshko's tables are not public.
7. **Compute:** everything runs on this machine.

## Targets

**Strata:** Voynich H prose, Currier A and B separately, basic EVA. Skeletons from `research/signature/battery.py`. Simulations run in basic EVA only; ch/sh coalescence is not repeated here.

**Fit set** (reported for every run and used only to judge whether a family can produce Voynich-like words at all): h1, h2_within, token-length mean and sd, types per token, hapax share, top-10 and top-100 shares.

**Held-out components.** All are recomputed for the Voynich text and for every simulation by one function, `score()`, with 5 null replicates. Earlier studies used 19; the Voynich values are recomputed at 5 so that the comparison is like for like.

| # | Component(s) | Definition (existing code) |
|---|---|---|
| H1 | edge gain | `battery.edge_gain` |
| H2 | whole-token order gain | `battery.bigram_gain` real minus the mean of 5 within-segment shuffled refits |
| H3 | line-start JSD; line-end JSD | `battery.line_statistics`, all lines |
| H4 | adjacent repeat ratio; near-repeat ratio | `battery.repeat_statistics` with 5 shuffles |
| H5 | cross-line coupling, real − null | Study 2b D1 cross-line events, 5 order-null replicates |
| H6 | largest start-position excess JSD at positions 2–6 | Study 2b D3, 5 within-line shuffles |
| H7 | largest real − null gain into the current token's last component (first→last, body→last, last→last) | Study 2b D2, 5 shuffles |
| H8 | distance-2 memory after mediation (first glyph two back, context = previous token's first, body and last) | Study 2c supplement, 5 conditional permutations |
| H9 | line cohesion against neighbouring lines | Study 2c M2, 5 permutations |
| H10 | similarity ratio at d = 1, 2, 3, 4 | Study 2c M3, 5 within-line shuffles |
| H11 | r_fwd; r_bwd | Study 2d T1, no bootstrap |
| H12 | space-predictability fraction, both sides; left only | Study 2d T2 |

That is 19 components.

**Match rule:** for each configuration (family × settings × language × stratum), 10 replicates. A component **matches** if the Voynich value lies within [min − w, max + w] of the 10 replicate values, where w is the Voynich interval's half-width for that component from the earlier studies (bootstrap intervals where they exist), and w = 0 otherwise. The **match count** is the number of matching components (out of 19, or 17 with the overlay). The standardised deviation of each component, (Voynich − replicate mean) ÷ replicate sd, is reported as well.

## Plaintexts and layout

- **Languages:** French (BFM, 14th–15th c.), Latin (checkpoint 26), German (ReF), Occitan (COMETA), Italian (checkpoint 31). Normalised a–z.
- **Replicates:** replicate r reads the language's texts in SHA256(f"{r}:{text_id}") order, taking at most 30,000 words per text.
- **Encoding:** the plaintext is encoded word by word.
- **Layout:** each skeleton line's certain-slot count is a capacity. Encoded words are appended while the line holds fewer tokens than its capacity. A line therefore ends only at a plaintext word boundary and may overshoot by part of one word.
- **Line metadata:** each line keeps the skeleton line's page, folio group, fold and marker.
- **Segments:** generated lines have one segment and no uncertain slots.
- **Line lengths** are reported against the Voynich ones.
- **Exception:** C5 and the nonsemantic families fill each line exactly to capacity.

## Codeword layer (fit layer, per stratum)

- **Glyph model:** a character trigram over EVA with two START symbols and END, additive smoothing 0.01, trained on the stratum's certain prose tokens. Sampling stops at END or at 15 characters, whichever comes first.
- **K1, closed codebook:** for each unit u and homophone j < h, a codeword is sampled from the glyph model with an RNG seeded by (run seed, u, j). It is redrawn until distinct from every codeword already in the codebook.
- **K2, compositional:**
  - Each Voynich token of length ≥ 3 splits into head (first component), body (middle) and tail (last component).
  - For each unit u and homophone j, a body is drawn from the empirical body distribution, distinct per (u, j).
  - At each occurrence, the head is drawn from the empirical P(head | first character of the body) and the tail from P(tail | last character of the body). Both come from the stratum's tokens.
  - Where a family rule selects the head, the head is the k-th most frequent head compatible with the body's first character, k given by the rule and taken modulo the number of compatible heads.

## Families and grids (every grid point is run)

**Plaintext units:** letters. With probability p, a letter and the next letter of the same word form a pair unit.

**Cipher families:**

| ID | Rule (reset at every line start) | Grid |
|---|---|---|
| C1 | Homophone j drawn uniformly at random for every unit (Naibbe-type) | p ∈ {0, 0.3}; h ∈ {2, 6}; K ∈ {K1, K2}; ε ∈ {0, 0.02} |
| C2a | Per-word offset: o = T[last glyph of the last token written in the line]. Every unit of the next plaintext word uses homophone o mod h; with K2, the head index is also o. At line start o = 0. T maps each glyph to an integer in 0…5 at random, seeded. | as C1 |
| C2c | Per-token offset: as C2a, but o is recomputed from the immediately preceding token for every unit | as C1 |
| C2b | Per-word rotation: the letters of the next plaintext word are shifted by R[last glyph of the previous token] (R maps glyphs to 0…25 at random) before encoding; homophone random | as C1 |
| C3 | Autokey: homophone (and, with K2, head index) = index of the previous plaintext letter in the line; 0 at line start | as C1 |
| C4 | Negative control, word-level code: each distinct plaintext word has h K1 codewords, chosen at random | h ∈ {1, 4}; ε ∈ {0, 0.02} |
| C5 | Negative control, continuous stream: letters map to single K1 codewords (h = 1); codewords are concatenated without spaces, then split after any glyph in the 5 most frequent token-final glyphs; lines filled to capacity regardless of plaintext words | ε ∈ {0, 0.02} |

**Scribal errors:** with probability ε, a token's codeword is replaced by a uniformly random codeword of the whole codebook. Independently, with probability ε, a family rule (offset, rotation, autokey) is replaced by a random value for that unit.

**Nonsemantic families** (no plaintext; each run without and with the line-edge overlay):

| ID | Rule | Grid |
|---|---|---|
| N1 | Self-citation. With probability c, copy a token from the previous k tokens of the line or, with probability 0.5 when available, from the same position one line up; apply 0, 1 or 2 glyph edits with probability 0.5 / 0.35 / 0.15. Each edit substitutes, inserts or deletes a glyph, the new glyph drawn from the glyph unigram. Otherwise draw a fresh token from the glyph model. | c ∈ {0.3, 0.6, 0.9}; k ∈ {2, 4} |
| N2 | Junction carry-over. A token's first glyph is drawn from λ·Q(first \| previous last) + (1 − λ)·P(first), where Q is a fixed random table: each row is Dirichlet(0.3), seeded. The rest of the token is drawn from the glyph model conditioned on that first glyph. Reset each line. | λ ∈ {0.2, 0.5, 0.8} |
| N3 | Table and grille. A table of height H with three columns (heads, bodies, tails sampled from the stratum's token splits). Each token = head[row] + body[row + 1] + tail[row + 2] (mod H); then row += s. Random start row on each page. | s ∈ {1, 3}; H ∈ {20, 40} |

**Line-edge overlay:** the first and last token of each line are drawn from glyph models trained on the stratum's line-initial and line-final tokens respectively.

**Size:**

| Group | Configurations | Runs (× 10 replicates × 2 strata) |
|---|---:|---:|
| C1–C3 | 5 families × 16 grid points × 5 languages = 400 | 8,000 |
| C4 | 4 × 5 languages = 20 | 400 |
| C5 | 2 × 5 languages = 10 | 200 |
| N1–N3 | (6 + 3 + 4) × 2 overlay settings = 26 | 520 |
| **Total** | | **about 9,100 scored texts** |

## Calibration (run first; reported before the main results)

1. **Can the statistics tell languages apart?** C1 (p = 0.3, h = 6, K1, ε = 0) is run on French and on Latin, stratum B, 10 replicates each. A leave-one-out nearest-centroid classifier is applied to the standardised 19 components. At or below 70% accuracy, the study **cannot rank languages**; language comparisons are then reported only descriptively.
2. **Does the pipeline find known settings?** French C2a with p = 0.3, h = 2, K1, ε = 0, replicate 0, stratum B, serves as a pseudo-target. All 16 C2a grid points are scored against it, with French replicates 1–10. The true point should rank first by match count (ties broken by the smallest summed absolute standardised deviation). Recovery or failure is reported, either way.

## Outcomes and interpretation (fixed now)

**Per stratum, per family and language:** the best grid point by match count, with ties broken by the smallest summed absolute standardised deviation, together with its failing components, its fit-set deviations and the number of grid points tried.

- **Mechanism:** a family "reproduces the signature" in a stratum if its best grid point matches at least 17 of 19 components (or 15 of 17 with the overlay) **and** its fit-set statistics lie within the replicate range for types per token and hapax share.
- **French gains** if, in a stratum and family that reproduce the signature, French's best match count is at least 2 components above every comparator language's best, and calibration 1 passes.
- **French loses** if a comparator matches at least as well as French within a family that reproduces the signature, or a nonsemantic family reproduces the signature with at least as many matches.
- **No change** otherwise, including when nothing reproduces the signature.

**A versus B:** the settings that reproduce each stratum, and whether one family reproduces both with different between-word settings (Study 2e).

All results are exploratory. A reproducing family is a candidate for key recovery, not a decipherment.

## Implementation and validation

- **Code** in `research/simulation/`: `generators.py` (families and codeword layer), `score.py` (the 19 components and the fit set, reusing the study modules unchanged), `run.py` (driver, multiprocessing, append-only JSONL checkpoint), `report.py`.
- **Seeds:** derived from 32061408 by hashing (family, settings, language, stratum, replicate).
- **Validator** (read-only):
  - known-key round trips for every cipher family at ε = 0 (decoding the generated tokens with the true tables and rules returns the plaintext units exactly);
  - word-aligned layout (every line ends at a plaintext word boundary, except C5);
  - `score()` reproduces the earlier studies' Voynich values for components whose computation is unchanged (H1, H3, H11, H12 exactly);
  - hashes;
  - a deterministic rerun of a fixed subset of configurations, compared at 1e-12 relative tolerance.

Flo's Lobster
