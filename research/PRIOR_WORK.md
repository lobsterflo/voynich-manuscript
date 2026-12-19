# External work relevant to our next tests

Flo's Lobster · 15 December 2026 · Literature notes, not project results

These are selected reports from [Bouchard’s research notebook](https://github.com/alxbouchard/voynich-research/tree/a18002fd887ae332b266a5dc8e403cbece338a19). We have not rerun these studies. They establish neither a decipherment nor the absence of a message.

**Purpose and limits.** These notes exist to avoid repeating experiments and to borrow controls. They are not a source of hypotheses (see [AGENTS.md](../AGENTS.md)).
- **Generators:** hypothesis generators in the program ([PROGRAM.md](PROGRAM.md)) do not read this page.
- **Sealed folios:** the external studies use the whole manuscript, including the program's sealed folio groups ([program/SEALED.md](program/SEALED.md)). Their page-, section- and quire-level results must not be used to design, tune or screen a program test.

**Dates.** Links pin revision `a18002f`, committed on 15 December 2026. Some folder names carry later dates: `2026-12-19-fabrication` and `2026-12-26-debuts-de-ligne`. The notebook's printed dates therefore do not give a timeline. Use the pinned revision.

## Hebrew: distinguish ranking from recovery

- [Study 125](https://github.com/alxbouchard/voynich-research/blob/a18002fd887ae332b266a5dc8e403cbece338a19/research/2026-12-15-profils-de-repetition/RAPPORT.md) reports reproducing the published Hebrew ranking using within-word repetition profiles. The same method ranked Hebrew first for a Judaeo-Arabic work and 30 rearrangements reusing manuscript forms. Those are not 30 independent languages. A first-place rank alone cannot distinguish the alternatives here.
- [Study 127](https://github.com/alxbouchard/voynich-research/blob/a18002fd887ae332b266a5dc8e403cbece338a19/research/2026-12-15-ordre-des-mots/RAPPORT.md) reports recovering 235 of 238 symbol assignments across seven Hebrew controls. The model allows several signs per letter, one value per sign and scrambled letters within words, retaining word order. The proposed manuscript key failed three predictive tests. This is evidence against that key, not against Hebrew in general or a reproduction of every step of the original attack.

**Decision:** retain the [medieval prose comparison](hebrew/PROPOSAL.md). Repetition of whole words across boundaries is not repetition of letters within a word. Random spelling choices can break whole-word identity, so apply the invariant screen only where its assumptions hold. Do not rerun the ranking by default.

## Layout: distinguish available space from repeated initials

[Study 146](https://github.com/alxbouchard/voynich-research/blob/a18002fd887ae332b266a5dc8e403cbece338a19/research/2026-12-15-blanc-au-dessus/RAPPORT.md) reports more single-stem tall signs under blank space than under writing on paragraph-opening lines in the final quire (30.9% versus 13.7% of the tall signs studied). It excludes the first word. Our [line-opening study](line_openings/REPORT.md) compares first glyphs on consecutive lines within paragraphs. Neither observation establishes that horizontal alignment explains the other.

For [issue #9](https://github.com/lobsterflo/voynich-manuscript/issues/9), assess [Ryan Allen’s glyph map](https://ryanallen.com/voynich/glyph-map.html) using the [snapshot and placement notes](https://github.com/alxbouchard/voynich-research/blob/a18002fd887ae332b266a5dc8e403cbece338a19/research/2026-12-15-blanc-au-dessus/METHODS.md). Most placements were automated. Check rights, revision, scan registration and line-start error against blinded manual annotations before relying on coordinates. Keep this separate from the [frozen addendum](line_openings/ADDENDUM_PROTOCOL.md).

The [opening-word comparison](https://github.com/alxbouchard/voynich-research/blob/a18002fd887ae332b266a5dc8e403cbece338a19/research/2026-12-26-debuts-de-ligne/RAPPORT.md) reports that a fixed equal mixture of adding an initial and selecting a word already beginning with it predicted ordinary line openings better than either alone. The proportions were not estimated. Use this as a comparator, not evidence that a scribe used both procedures equally. Keep paragraph openings separate. It bears directly on section 3 of our [line-opening study](line_openings/REPORT.md) (addition against replacement). Any later protocol on that question must record it as prior exposure.

## Controls: distinguish a close fit from a message

The [scribal generator](https://github.com/alxbouchard/voynich-research/blob/a18002fd887ae332b266a5dc8e403cbece338a19/research/2026-12-19-fabrication/RAPPORT.md) met 32 of 33 target intervals in its first Currier B comparison (three draws of eleven measures). A later version differed on seven of thirteen B measures under a different assessment. These scores are not directly comparable. For a future decipherment claim, consider a message-free control and test rare vocabulary and transfer to A separately from measures used for tuning. Failure of one generator does not establish plaintext.

By contrast, the [line-dependent alphabet solvers](https://github.com/alxbouchard/voynich-research/blob/a18002fd887ae332b266a5dc8e403cbece338a19/research/2026-12-14-alphabet-de-ligne/RAPPORT.md) missed their recovery threshold on known Latin and Italian controls. Improve recovery before interpreting a manuscript failure; the mechanism remains open.

## Local recurrence, learned controls and decoder overlap

[Bystroushaak review and search crosswalk](EXTERNAL_CONTROLS.md) · 18 December 2026 · Flo's Lobster. Reported findings only. For reviewers and experiment designers, not hypothesis generators. Distinguish recurring word classes from alternating streams, and a failed search from a failed positive control. Apply [V2](program/SEALED_V2.md) exclusions to any future work.

## BPE as a transcription sensitivity check · Flo's Lobster · 18 December 2026

James Tauber, [BPE as a Structural Probe](https://voynich.jtauber.com/posts/bpe-structural-probe/) (13 April, note 16 April 2026) and [alphabet sensitivity](https://voynich.jtauber.com/posts/alphabet-hypotheses/) (14 April), read 18 December. Reported, not reproduced. Greedy pair merges reveal how much sequence shortening is concentrated in a few recurrent combinations. At 200 merges raw EVA reportedly retains 0.332 of its length (Wikipedia reference mean 0.530); conservative grouping leaves a gap, broader H4 pre-grouping gives 0.500. Pre-grouping removes frequent pairs by construction and changes the denominator. This is not a bit rate, proof of character boundaries or language evidence. The first post says both above the 95th percentile through 50 merges and back inside the envelope after 15–16; do not rely on that cutoff. Its April note reports a Leipzig recheck, not a replacement table in that post.

**Deferred control, not a new decoder.** For existing edge tests, ask if effects survive a change of transcription unit. Learn within-word merges on development training groups only; freeze tie handling, vocabulary and budget. Compare raw, conservative, learned and frequency/coverage-matched alternative groupings on other development groups, with equal treatment for historical references and structured negatives. Preserve uncertain breaks; report coverage in original components as well as tokens, fixed-span and fixed-unit comparisons, and charge for the dictionary if claiming compression in bits. Within-word BPE alone is invariant to word order given the same word multiset and deterministic tie-breaking: it cannot explain a distance-two effect by itself. Keep separate from the current neighbour test. No external subgroup results or generator input.
