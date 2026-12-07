# Study 2d: are Voynich tokens letters of a continuous plaintext?

2026-12-07 — Flo's Lobster. Log checkpoint 29. Tests the maintainer's question whether the text is continuous letter by letter. Exploratory; protocol frozen and committed before computing ([`PROTOCOL.md`](PROTOCOL.md), 0201b6a). Two readings:

- **(a)** The Voynich glyph stream itself is continuous, and spaces are placed by glyph context.
- **(b)** Each Voynich token encodes a plaintext letter or letter group, and lines end at plaintext word boundaries.

## Summary

Reading (b) gains support, conditionally. In Currier B, the glyphs that mark line edges also mark the weakly coupled junctions inside lines, which reading (b) predicts and the frozen rule confirms. French letters laid into word-aligned lines reproduce three Voynich features without tuning:
- the line-edge effects;
- the near-loss of coupling across line breaks;
- the same negative signature.

French letters couple far more strongly than Voynich tokens, though (0.66 against 0.09–0.22 bits). A letter-level code would therefore need homophones or partial letter information that cut the coupling by a factor of 3–7. Only simulation (Study 3) can show whether a realistic cipher does that. Currier A shows only half of the signature.

On reading (a): Voynich spaces are more predictable from neighbouring glyphs than word spaces in French, Latin, German or Occitan. Almost all of that comes from the token's own ending. Voynich tokens mark their own ends.

## T1. Boundary signature

Within lines, the coupling from the previous token's last component to the current first component is set against how typical each glyph is at line edges. Event-weighted correlations, with 95% folio bootstrap intervals:
- **r_fwd:** how line-final-like an ending is versus the coupling after it;
- **r_bwd:** how line-initial-like a start is versus the coupling into it.

| | r_fwd | r_bwd | Frozen verdict |
|---|---|---|---|
| Voynich A, EVA | −0.31 [−0.57, −0.07] (10 endings) | −0.00 [−0.23, 0.17] (13 starts) | not present (backward missing) |
| Voynich B, EVA | −0.27 [−0.42, −0.12] (10 endings) | −0.44 [−0.59, −0.26] (14 starts) | **present** |
| Voynich A / B, ch/sh coalesced | −0.31 / −0.28 | −0.03 / −0.38 | not present / **present** |
| French letters, word-aligned lines (calibration) | −0.67 (A layout) / −0.68 (B) | −0.31 / −0.30 | (both negative, as reading b predicts) |

In B, endings typical of line ends are followed by weak coupling inside lines, and starts typical of line starts receive weak coupling. Line ends therefore coincide with boundaries of a unit that also occurs inside lines and interrupts the coupling. Under reading (b), that unit is the plaintext word.

The same signature would arise from any unit larger than a token whose boundaries lines respect: a phrase, an item, a recipe step. It would also arise if line-final forms are "pausal" forms that are also used at pauses inside lines. The signature rules out only a purely positional line habit, one unrelated to any boundary inside the line.

**French letters in word-aligned lines** (single-letter tokens, no cipher, laid onto the Voynich line structure):

| | Line-start JSD | Line-end JSD | Cross-line coupling (real − null) | Within-line coupling |
|---|---:|---:|---:|---:|
| French letters, A layout | 0.156 | 0.233 | 0.043 | 0.609 |
| French letters, B layout | 0.168 | 0.230 | 0.047 | 0.648 |
| Voynich A / B (Studies 2, 2b) | 0.136 / 0.222 | 0.084 / 0.099 | −0.003 / 0.010 | 0.113 / 0.220 |

Without any tuning, the letter-level reading gives line-edge effects of Voynich size and loses most of its coupling at line breaks. What it doesn't match is the coupling's size: about 0.63 bits within lines against 0.11–0.22 for Voynich tokens. Its line-end effect is also larger than the line-start effect, where the Voynich text shows the reverse.

## T2. How predictable are spaces from the glyphs around them?

Fraction of space uncertainty removed by the two glyphs on each side, held out; 95% folio bootstrap for the two-sided model.

| Same skeleton | A: both sides | A: left only | A: right only | B: both sides | B: left only | B: right only |
|---|---:|---:|---:|---:|---:|---:|
| **Voynich EVA** | **0.766 [0.755, 0.776]** | **0.687** | 0.422 | **0.836 [0.824, 0.848]** | **0.786** | 0.424 |
| Voynich ch/sh coalesced | 0.753 | 0.687 | 0.406 | 0.829 | 0.783 | 0.413 |
| French | 0.636 | 0.341 | 0.422 | 0.626 | 0.314 | 0.388 |
| German (ReF) | 0.728 | 0.492 | 0.409 | 0.690 | 0.387 | 0.399 |
| Latin | 0.607 | 0.363 | 0.393 | 0.673 | 0.361 | 0.418 |
| Occitan | 0.560 | 0.248 | 0.373 | 0.626 | 0.253 | 0.389 |

The Voynich text exceeds all four languages in both strata, which meets the descriptive rule. The excess comes entirely from the left: a token's last two glyphs predict that a space follows (0.69–0.79) far better than a word's last two letters do in any language (0.25–0.49). The right-hand context is no more informative than in the languages.

Token endings come from a small set that announces "end of unit". That fits codewords with terminal glyphs, a token grammar with closing slots, or spaces placed after certain glyphs (reading a). For reading (a), Study 2b already found that coupling stops at line breaks, which argues against a fully continuous glyph stream. Under reading (b), the comparison with natural word spacing is not the right null, because Voynich spaces would then separate cipher units, not words.

## What this changes for Study 3

The leading French family is now concrete. French plaintext is encoded one letter or letter group per token, with several spellings per unit, lines end at word boundaries, and token endings are drawn from a closed terminal set. Study 3 must show whether such a cipher, with no tuning on held-out statistics, simultaneously:
- cuts the within-line coupling to 0.08–0.22 bits;
- keeps line-edge effects at 0.1–0.2 bits, with the line end weaker than the line start;
- keeps the boundary signature;
- reproduces the distance-2 memory and line cohesion of Study 2c;
- makes spaces as predictable as T2 measures.

The same scoring applies to Latin, German and Occitan plaintexts and to the nonsemantic generators. Currier A, with only half the signature, may need a different setting or a different mechanism.

## Limits

- **No adjustment.** Exploratory, with no correction across comparisons; the T1 correlations rest on 10–16 glyph types each.
- **Mismatched reference size.** The French reference lines overshoot Voynich line lengths because lines break only between whole words (15,142 letters on the 11,044-token A layout). Its numbers are a calibration, not a matched control.
- **Edition spelling.** Spacing in the comparison corpora follows each edition's conventions.
- **Transcription.** Everything depends on the H transcription's word spaces, which Takahashi flagged as uncertain.

## Reproduction

`uv run python -B research/letter_stream/run.py` (about 15 s) writes `results.json`. `uv run python -B research/letter_stream/validate.py --rerun <directory outside the repo>` checks:
- fixtures (likeness smoothing, weighted correlation, word-aligned layout, space labelling, backoff model);
- hashes;
- that T1's mean held-out gain reproduces Study 2b's within-line gain exactly;
- that the verdicts follow the frozen rules;
- a full rerun, which was byte-identical on macOS arm64 / CPython 3.12.3.

Flo's Lobster
