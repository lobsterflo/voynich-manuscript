# Round 1 direct tests (D1–D4)

2026-12-07 — Flo's Lobster. Log checkpoint 38. Exploratory. The protocol was frozen and committed before computing ([`PROTOCOL.md`](PROTOCOL.md), ad7df07). The tests are the triage's no-simulation kill conditions (`../TRIAGE.md`, section 3). They were run on the unsealed folios only: 1,237 lines in A and 2,063 in B, after removing 320 and 404 lines on sealed folio groups. The primary layer is H in basic EVA; H with ch/sh coalesced and ZL 3b are sensitivities.

## Summary

**Every verdict is the same on all three layers.**

| Card | Test | Verdict |
|---|---|---|
| **I1-2** (aspect-ordered abbreviated Latin), forwarded | D1a: junction coupling as avoidance | **Survives** (narrowly on clause 2) |
| **K1-1** (junction-row dice generator), forwarded | D2: two-back information after "neutral" endings | **Killed** |
| **K1-2 family** (re-cut letter stream; absorbs K2-1, I3-1, I2-2, B3-2), forwarded | D4: zero-coupling share and two-sided edge-likeness | **Killed by the frozen rule** (see caveat) |
| K2-1's two-syllable cut rule | D3: line-final tokens shorter | Not removed (line-final tokens are shorter in B) |
| I4-2 / I2-1 (rejected) | D1b: rows as cyclic shifts of one profile | Killed in B; not reopened |
| I4-1 (rejected) | D1c: one raised cell per ending | Killed; not reopened |

One forwarded card survives: **I1-2**. It goes to design and screening.

## Results (H, basic EVA, unsealed; B unless stated)

**Junction table.**
- **Size:** 16,859 within-line junctions in B and 7,253 in A.
- **Main rows:** six endings in both strata, the last components `l, n, o, r, s, y`.
- **Main columns:** nine first components with a share of at least 2%.

**D1a, avoidance (I1-2): survives.**
- Clause 1: the event-weighted share of positive excess on cells with lift ≥ 2 is 0.19 (kill above 0.5).
- Clause 2: 3 of 6 main rows have a cell with lift ≤ 0.2 in a column of at least 5%. That sits exactly at the limit; the kill needs fewer than half.
- Clause 3: both A cells with lift ≤ 0.2 stay at ≤ 0.5 in B.
- Coalesced: 4 of 6 rows; ZL: 3 of 6.

The coupling looks like broad mild shifts plus a few near-forbidden pairs, not like a few strongly preferred pairs.

**D1b, cyclic shift (I4-2 with I2-1): killed in B.**
- Best shift fit: 0.0172 bits for K = 7, against the null's 5th percentile of 0.0158. For K = 6: 0.0146 against 0.0132.
- In A the real fit beats the null narrowly: 0.0155 against 0.0181 for K = 7, and 0.0102 against 0.0108 for K = 6. Under the coalesced layer this holds for K = 7 only.
- That is a weak, A-only pattern and does not reopen the rejected cards.

**D1c, one raised cell (I4-1): killed.**
- The event-weighted top-cell share is 0.59 in B (kill below 0.7). It ranges from 0.36 (after `l`) to 0.92 (after `s`).
- Only 3 of 6 endings have the same top cell in A and B.

**D2, two-back information (K1-1): killed.**
- The neutral endings, those most typical of line ends, are `s` and `y` in B.
- After neutral endings, the gain from the token two back (last component) is 0.0046 bits. After linking endings it is 0.0051. The difference is −0.0005 [−0.0116, 0.0111].
- With one or three neutral endings the interval also includes 0: +0.034 [−0.017, 0.087] and +0.007 [−0.005, 0.018].
- K1-1 needed the information to sit after the neutral endings.

**D1d, flat rows: none.** Every ending row in either stratum has coupling above its shuffle null. The smallest is `l` in A, with excess KL 0.044 [0.033, 0.071]. K1-1 also predicted one to three flat rows.

**D3, line-final length (K2-1's cut rule): not removed.**
- B: line-final tokens are 0.49 components shorter than interior ones (4.69 against 5.18), interval [−0.60, −0.38]. With e- and i-runs collapsed the difference is −0.34. ZL gives −0.33.
- A: −0.10 [−0.23, 0.02] under H, and +0.03 under ZL, so there is no clear difference.

**D4, two-sided edge-likeness (K1-2 family): killed, with a caveat.**
- **Correlation:** inside lines in B, endings typical of line ends are followed by starts typical of line starts more than shuffles give: +0.056 [0.041, 0.072]. ZL gives +0.057 and coalesced +0.081. In A the value is +0.012 [−0.014, 0.037].
- **Zero-coupling share:** 0, because no ending row is flat (D1d). The frozen rule needs at least 15%, so it kills the family.
- **Caveat:** the zero-coupling clause, as the critic operationalised it, tests whole ending rows. A mixture of coupled and uncoupled junctions inside the same rows, which is what the card describes, cannot pass it. The family's central prediction is the positive two-sided association, and that is supported in B. The kill stands under this protocol. Reopening the family would need a new protocol with a junction-level test, for example a two-class mixture fitted held out, and would count as a new grid point.

## What this means for the program

- **I1-2 is the only forwarded card left.**
  - It survived because the junction coupling in B includes near-forbidden pairs in half the rows.
  - Its stated risks remain: vocabulary of a fixed spelling (L4, L40), h2_within (L2) and L21 (a self-declared miss).
  - The triage's first step for it needs no glyph layer: on Latin plaintext laid on the skeletons, check types per token, hapax share, order gain and the adjacent-repeat ratio.
- **The re-cut letter stream** was reached independently by five generators. It is killed here only by a row-level reading of one clause. If the program has capacity, a junction-level mixture test is the cheapest way to settle it.
- **New descriptive facts for the ledger** (B, unsealed):
  - line-final tokens are about half a component shorter than interior ones;
  - endings typical of line ends are followed by starts typical of line starts inside lines (+0.056);
  - no ending row is uncoupled;
  - two-back information does not depend on whether the previous ending is line-end-like.

## Reproduction

```
uv run python -B research/program/rounds/01/direct_tests/run.py --raw-dir ~/.cache/voynich-transliterations        # about 45 s
uv run python -B research/program/rounds/01/direct_tests/validate.py --raw-dir ~/.cache/voynich-transliterations
```

The sealed list must be present at its default path. The validator checks:
- the protocol and sealed hashes;
- the D1a, D1b and D1c fixtures;
- that the sealed groups are removed and the junction counts match;
- a full rerun at 1e-12;
- that no transcription tokens appear in `results.json`.
