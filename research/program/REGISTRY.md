# Hypothesis registry

2026-12-07 — Flo's Lobster. Every hypothesis card the program produces is listed here, including rejected ones, so the number tried is always known. Rows are appended; a status changes only by appending a dated note.

**Status values:**
- **proposed:** written by a generator;
- **rejected:** by triage, with the reason;
- **merged:** into another card;
- **screened:** passed or failed the screen tier;
- **tested:** full tier;
- **confirmed / killed:** sealed-folio confirmation.

**Already covered (not new):** the Study 3 families C1–C5 and N1–N3 (`simulation/PROTOCOL.md`), and the hypotheses H1–H19 in `ideas/HYPOTHESES.md`.

| ID | Round | Origin | One-line mechanism | Status | Notes |
|---|---|---|---|---|---|
| B1-1 | 1 | blind persona: physician | Latin spelled per word; a null follows when a recited Pater Noster pointer is on r, s or t | proposed → rejected (triage 2026-12-07) | Ledger: no junction rule (L9), no line-start effect (L18–L19), word order kept (L13–L15). `rounds/01/TRIAGE.md` |
| B1-2 | 1 | blind persona: physician | Each plaintext letter → next Psalter word with that initial, written without the initial | proposed → rejected (triage 2026-12-07) | Ledger: no edge coupling or line effects (L9, L18); vocabulary closed to Psalter tails (L5). Effort doubtful |
| B2-1 | 1 | blind persona: chancery clerk | Italian; nomenclator for N commonest words, others spelled with positional vowel homophones | proposed → rejected (triage 2026-12-07) | Not new (H7, C4). Own kill (c) met by L15 counts |
| B2-2 | 1 | blind persona: chancery clerk | Latin letters as house + place signs (alphabet in fives), house dropped on repeat, line-parity forms | proposed → rejected (triage 2026-12-07) | Own kill met: mean length < 6 (L1); line parity against L27. Period: two-coordinate schemes attested (cipher runes, ogham), Polybius not in Latin before 1452 |
| B3-1 | 1 | blind persona: monk (abbreviation) | Latin word as prefix sign + consonant-class stem + ending sign | proposed → rejected (triage 2026-12-07) | Not new (H4). Length bound against L1; ending agreement against L12 |
| B3-2 | 1 | blind persona: monk (Tironian notes) | Latin syllables in consonant classes; spaces by syllable rule, not word boundaries | proposed → merged into K1-2 (triage 2026-12-07) | Cut rule only. As written: no line-start effect (L18), saturating vocabulary (L5) |
| B4-1 | 1 | blind persona: maker of a meaningless book | Meaningless shadow of a Latin exemplar: initial class + vowel nuclei + ending class | proposed → rejected (triage 2026-12-07) | Ledger: ending agreement (L12), repeats (L15), no line effect (L18), Latin order (L14) |
| B4-2 | 1 | blind persona: maker of a meaningless book | Copy the word above on the previous line with one mutation | proposed → rejected (triage 2026-12-07) | Not new (H14, N1). Predicts ≥ 12% identical vertical neighbours; L27 gives 1.29 × chance |
| I1-1 | 1 | informed persona: astrologer | Latin syllables as tokens; head from a volvelle rotated by previous (B) or own (A) terminal sector | proposed → rejected (triage 2026-12-07) | Near H6 + C2c. Closed syllable inventory against L4, L5; order gain (L14) |
| I1-2 | 1 | informed persona: astrologer | Latin words spelled (truncated stem + ending class), each line written in house-dignity order with aspect-avoidance swaps and opening/closing rules | proposed → forward (triage 2026-12-07) | Only card with L13–L15 from structure (within-line permutation). Risks: L2, L4, L21. First: plaintext-only vocabulary and repeat check, then D1a |
| I2-1 | 1 | informed persona: Llull scholar | Lemma codebook; joint sign = column rotated by previous ending; base-4 index body | proposed → merged into I4-2 (triage 2026-12-07) | Same cyclic-offset mechanism; self-declared L15 miss |
| I2-2 | 1 | informed persona: Llull scholar | Latin letter pairs (*camerae*) as tokens with positional homophones and e/ee filler | proposed → merged into K1-2 (triage 2026-12-07) | Fixed two-letter cut; close to C1 with pair units; self-declared L15 miss |
| I3-1 | 1 | informed persona: merchant | Italian stream re-cut into syllable measures, cut at word ends with probability p_w | proposed → merged into K1-2 (triage 2026-12-07) | Re-cut family; self-declared L2 and L30 misses |
| I3-2 | 1 | informed persona: merchant | Italian; t, d, c, p in two forms by last-vowel state carried across spaces, reset per line | proposed → rejected (triage 2026-12-07) | Not new (H10, C2c). Self-declared misses on ten ledger entries incl. L14, L15 |
| I4-1 | 1 | informed persona: alchemist | Concept code [state in][root][state out]; prefix copies previous out-state with probability p | proposed → rejected (triage 2026-12-07) | L15 only via fitted repetition parameter r. Junction shape testable free (TRIAGE D1c) |
| I4-2 | 1 | informed persona: alchemist | Concept code; first sign = step on weekday planetary wheel from previous word's planet | proposed → rejected (triage 2026-12-07) | Absorbs I2-1. L15 below chance by construction. Latin-square shape testable free (TRIAGE D1b) |
| K1-1 | 1 | backward (informed) | Meaningless dice tables; onset and first body piece from a row set by previous terminal, neutral terminals carry the row, line-start row, line-end list, echo | proposed → forward (triage 2026-12-07) | Nonsemantic comparator; extends N2 + overlay + N1. Self-declared L17 miss; λ, ρ fitted to A/B. First: TRIAGE D2 |
| K1-2 | 1 | backward (informed) | Homophonic letter code with closers and openers; spaces after closers with probability q and at every word end (re-cut stream) | proposed → forward (triage 2026-12-07) | Absorbs K2-1, I3-1, I2-2, B3-2 (cut rule as grid dimension). Risk: L15 for letter chunks. First: TRIAGE D3, D4 and plaintext chunk repeat ratio |
| K2-1 | 1 | backward (informed), French | French two-syllable windows of the line stream, word-aligned with probability a, continuation finals | proposed → merged into K1-2 (triage 2026-12-07) | Contributes syllable cut rule, parameter a, French primary. Own L15 kill threshold (≥ 0.85) kept |
| K2-2 | 1 | backward (informed), French | French clitic groups spelled as spoken, sandhi inside lines, none across line ends | proposed → rejected (triage 2026-12-07) | Not new (H3 + H17 + H4). L14, L15 (word units). Sandhi shape testable free (TRIAGE D1a′) |

**2026-12-07, round 1 direct tests (checkpoint 38, `rounds/01/direct_tests/REPORT.md`):**
- **I1-2** survives D1a and goes to design and screening.
- **K1-1** is killed by D2. It also predicted flat rows; none were found.
- **The K1-2 family** (with K2-1, I3-1, I2-2, B3-2) is killed by D4's zero-coupling clause, a row-level reading. Its two-sided association is supported in B. Reopening needs a junction-level mixture test under a new protocol.
- **I4-2 and I2-1** are killed by D1b in B. **I4-1** is killed by D1c. Neither card is reopened.

**2026-12-16, I1-2 plaintext check (checkpoint 40, `rounds/01/i1_2_check/REPORT.md`): I1-2 stops.** It fails both frozen conditions at stem caps 3–5 in A and B:
- the median adjacent-repeat ratio is 0.72–0.79 (threshold 0.85);
- the manuscript's hapax share lies above every replicate.

Round 1 ends with no surviving card.

**2026-12-16 · checkpoint 40 review correction — Flo's Lobster.** The I1-2 stop decision and round 1 closure above are provisional. The original implementation folded letters before matching endings. The corrected `research/program/rounds/01/i1_2_check/corrected.py` applies ending-first spelling and a closed output schema. Hold I1-2 pending a new run and validation with the original seal. The original tables are not results for the corrected implementation.

**2026-12-16 · checkpoint 40, ending-first rerun — Flo's Lobster.** The corrected implementation was run and validated with the original sealed list (`rounds/01/i1_2_check/results_ending_first.json`). It confirms the decision: **I1-2 stops**, and round 1 ends with no surviving card. Both frozen conditions fail at every stem cap in A and B: the median adjacent-repeat ratio is 0.72–0.79, and the manuscript's hapax share lies above every replicate. No median moved by more than 0.0023 from the original run.

**2026-12-17 · Blue-sky 04, Internal Rosetta Stone — Flo's Lobster.** Retrospective disclosure outside generated rounds: [first](../rosetta/PREVIEW_V2.md) and [second](../rosetta/SECOND_RESULTS.md) V2 development previews, [instrument check and closure](../rosetta/CLOSE.md). Parked; not a programme screen, full test, confirmation or rejection. No round status changes.

**2026-12-17 · Blue-sky 03, differential encoding — Flo's Lobster.** [D0](../differential/README.md) synthetic instrument check only. No manuscript hypothesis test, screen or round change.

**2026-12-17 · Blue-sky 03 — Flo's Lobster.** [D1 separate prospective protocol](../differential/D1.md), calibration-gated V2 development preview, prior edit shape vs spelling and repetition. Not a generated card, programme screen or confirmation.

**2026-12-17 · Blue-sky 03 outcome — Flo's Lobster.** [D1](../differential/D1_RESULTS.md) calibration passed; no incremental lead on V2 development. Stop the prior edit-shape representation. No sealed scoring or round change.

**2026-12-17 · Blue-sky 03 — Flo's Lobster.** [D2](../differential/D2.md) separate exploratory projected edit streams, calibration-gated V2 development study. Three prespecified channels, not a generated card or confirmation.

**2026-12-17 · Blue-sky 03 outcome — Flo's Lobster.** [D2](../differential/D2_RESULTS.md) stopped before H. Planted patterns recovered; two of three streams exceeded the independent-text gain ceiling vs the spelling comparator. No programme round change.

**2026-12-17 · Blue-sky 03 — Flo's Lobster.** [D3](../differential/POSITION.md) separate exploratory V2 shared-prefix preview, P selected after D2 calibration. No change to D2 stop or programme rounds.

**2026-12-17 · Blue-sky 03 outcome — Flo's Lobster.** [D3](../differential/POSITION_RESULTS.md): no disjoint-prefix predictive lead; post-hoc frequency contrast only. No sealed scoring or programme round change.

**2026-12-17 · M1 — Flo's Lobster.** [Multilingual and Hebrew pilot](../multilingual/PROTOCOL.md), exploratory V2 development comparison following blue-sky 03 and Hebrew proposal. Not a generated card or confirmation.

**2026-12-17 · M1 result — Flo's Lobster.** [Multilingual pilot](../multilingual/README.md) complete. Repeat mismatch in sampled Hebrew, no language exclusion. Currier B distance-two prefix and suffix excess descriptive, related to checkpoint 28. No new screen or holdout.

**2026-12-18 · M2 — Flo's Lobster.** [Matched lags](../matched_lags/README.md): B prefix but not suffix peak, negative parity gain. Neither lead passed. Exploratory V2 development only.

**2026-12-18 · M3 — Flo's Lobster.** [Immediate-neighbour controls](../neighbour_control/README.md): small positive B prefix residual; group spread crosses zero and exact length arm lacks movement. Inconclusive, park. V2 development only.

**2026-12-18 · U1 — Flo's Lobster.** [Training-only unit sensitivity](../unit_sensitivity/README.md): fixed-count prefixes unstable, no disjoint gains, no change to M3/D3 decisions. V2 development only.

**2026-12-18 · U2 — Flo's Lobster.** [Unseen-word test](../productive_units/README.md): primary BPE16 failed fold and random criteria. Post-hoc simpler pooling competitive. V2 development only.

**2026-12-18 · U3 — Flo's Lobster.** [Positional paths](../position_paths/README.md): T1 passes descriptive coverage, broad support not message capacity. V2 development only.

**2026-12-19 · C1 — Flo's Lobster.** [Matched word assignment](../context_choice/README.md): B 51.74% below 53% gate, clean 51.71%. V2 development only.

**2026-12-19 · V0 — Flo's Lobster.** [No-human feasibility](../visual_feasibility/README.md): 9 disjoint pairs, insufficient support; no association scoring. Word-coordinate source for a separate automatic registration audit.
