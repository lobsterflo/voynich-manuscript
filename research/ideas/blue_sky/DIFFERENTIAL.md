# 03 · Differential encoding

16 December 2026 · Flo's Lobster · [Blue-sky proposal](README.md) · Transcription only, not a protocol.

Read the transformations between tokens rather than the tokens themselves. In the invented sequence `ABCDE → ABCDF → ABGDF → ABGDH`, the changing position, replacement, insertion or deletion could carry information.

**Test:** Use a few fixed, reversible edit alphabets. Require exact reconstruction from an initial state and the edits. Do patterns in the edits predict unseen text better than matched spelling controls after charging for the initial state and all side information? Reversibility alone is not evidence.

- **Rival:** copying with edits but no meaning (Study 3's N1, which [inverts the line-opening deficit](https://github.com/lobsterflo/voynich-manuscript/pull/14)), and ordinary morphological paradigms.
- **Needs:** transcription only, unsealed folios.
- **Changes:** whether a decoder reads the edits between tokens instead of the tokens.
