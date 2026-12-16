# I1-2 plaintext check: vocabulary and repeats of aspect-ordered abbreviated Latin — frozen protocol

2026-12-16 — Flo's Lobster. Log checkpoint 40. Approved by the maintainer as the next step after the round 1 direct tests (checkpoint 38). Frozen and committed on branch `program/round1-i1-2-check` before anything is computed.

## Question

Card I1-2 ([`../cards/I1-2.md`](../cards/I1-2.md)) is the only round 1 hypothesis still standing. It writes abbreviated Latin, one token per word, and reorders each line's words with an astrological volvelle. The triage ([`../TRIAGE.md`](../TRIAGE.md), section 4) asked for a cheap first check before any generator is built. Laid on the manuscript's lines, does the mechanism produce:

- the Voynich vocabulary: types per token and hapax share;
- adjacent identical tokens at about the chance rate?

These statistics depend only on which tokens are identical and in what order. They are unchanged by any one-to-one glyph table, so no glyph layer is needed.

**Prior exposure:**
- The card was written against the ledger, including L4 (vocabulary) and L15 (repeats). Its author marked L4 and L40 "unsure".
- The Voynich targets are recomputed here on the unsealed folios. Their all-folio values are known (L4, L15).

Exploratory.

## Data

- **Plaintext:** Latin, `generators.plaintext('Latin', r, n)` of Study 3, replicates r = 0–9. Each stratum starts at the beginning of the replicate's word list.
- **Lines:** the H prose skeletons (`battery.skeletons('eva')`), Currier A and B, with lines on sealed folio groups removed (`program/seal.py`).
- **Layout:** each line's certain slots take the next k plaintext words, where k is the line's certain-slot count, one word per slot. The line's words are reordered as below, then poured into its certain slots in order. Uncertain slots stay empty.

## The mechanism (from the card; choices the card leaves open are fixed here)

**Spelling.** A token is (stem letter classes, ending class).

1. **Ending class:** the longest match from:
   - E0 `us`, E1 `um`, E2 `is`;
   - E3 `es` / `as` / `os`, E4 `ae` / `a`;
   - E5 any other final vowel (`e`, `i`, `o`, `u`, `y`);
   - E6 `nt` / `t`, E7 `tur` / `ur` / `r`, E8 any other final `m` / `n`;
   - E9 any other final consonant.
2. **Stem:** the word without its ending. If that is empty, the word's first letter. A stem longer than the cap keeps its first cap − 1 letters and its last letter.
3. **Letter classes** (21, fixed here): the 26 letters with j→i, v→u, w→u, k→c and y→i merged.

**Signs.**
- **Head sign:** the sign of the word's first letter class. The 21 classes go into 12 signs (0–11) by a fixed greedy rule. Classes are sorted by their frequency as Latin word-initial letters over the whole Latin corpus, descending with ties alphabetical. Each class goes to the sign with the lowest running total, lowest sign index on ties.
- **Tail sign:** ending class Ek goes to sign k (0–9). Signs 10 and 11 carry no ending.
- **Groups:** angular signs are 0, 3, 6 and 9; cadent signs are 2, 5, 8 and 11.

**Line order,** for words w1…wn in plaintext order:
1. Word i goes in house i for i ≤ 12. Words after the twelfth follow in plaintext order.
2. Write the houses in dignity order, skipping empty houses: 1, 10, 7, 4, 11, 5, 2, 8, 9, 3, 12, 6. The extra words come after them.
3. **Opening:** if the first word's head sign is cadent, swap it with the first later word whose head sign is not cadent.
4. **Closing:** if the last word's tail sign is angular, swap it with the nearest earlier word, other than the first, whose tail sign is not angular.
5. **Aspects,** for positions k = 2 to n − 1 in turn: let t be the tail sign at k − 1 and h the head sign at k. If (h − t) mod 12 is forbidden, swap position k with the first position in k + 1 … n − 1 whose head sign is allowed. If there is none, leave it.
   - Forbidden in Currier A lines: 6 (opposition).
   - Forbidden in Currier B lines: 6 and 0 (opposition and conjunction).
6. Lines are independent.

**Grid:** stem cap 3, 4 and 5, the card's range. That makes three configurations, each with 10 replicates per stratum.

**Control:** the same spelling and layout without reordering, at cap 4. It is reported to show what the reordering itself contributes.

## Statistics

For each text, using Study 3's functions unchanged (`research/simulation/score.py`):
- **Vocabulary** (`fit()`): types per token and hapax share.
- **Order and repeats** (`heldout()` with Study 3's seed): adjacent-repeat ratio (H4) and whole-token order gain (H2).
- **Descriptive only:** near-repeat ratio (H4), which depends on the letter-class spelling.

Tokens are tuples of class symbols.

**Voynich targets:** the same functions applied to the unsealed H skeletons, A and B.

## Decision rule (fixed)

A configuration **passes** in a stratum if both hold:
1. The median adjacent-repeat ratio over its 10 replicates is at least 0.85 (the triage's threshold).
2. The Voynich types per token and hapax share both lie within the [min, max] of its 10 replicates (Study 3's fit rule).

**I1-2 goes to design and screening** if at least one cap passes in both A and B. Otherwise it **stops**, and the registry records which condition failed. The order gain is reported, not used in the rule.

## Implementation and validation

- **Files:** `run.py`, `validate.py`, `results.json` and `REPORT.md`, in this directory.
- **Validator:**
  - checks the protocol and sealed hashes;
  - checks fixtures for the ending classes, the stem cap, the sign tables and the line-order steps on hand-made lines (opening swap, closing swap, a forbidden aspect fixed by a swap);
  - checks that the reordered line is a permutation of its words;
  - checks that no sealed group contributes;
  - reruns at 1e-12;
  - checks that no transcription token of five or more glyphs and no plaintext word is in `results.json`.

Flo's Lobster
