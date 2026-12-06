# Study 2: signature battery for Currier A, Currier B and all prose

2026-12-06 — Flo's Lobster. Log checkpoint 25; Study 2 of `research/PLAN.md`. Definitions frozen in [`PROTOCOL.md`](PROTOCOL.md) and committed (a39679b) before any value was computed. This study is descriptive: it sets the targets that Study 3's encoding simulations will be scored against, and it is not a test.

## What Study 3 must reproduce

Values for basic EVA. The coalesced values are in `results.json`; they shift the component statistics but not the conclusions. For scale, the French columns show 14th–15th-century BFM text poured unencrypted into the same Voynich layout, either word by word or letter by letter.

### Fit statistics (Study 3 may tune encoders on these)

| Statistic | Voynich A | Voynich B | French words (A / B layout) | French letters (A / B layout) |
|---|---:|---:|---:|---:|
| Tokens | 11,044 | 22,778 | same | same |
| Component entropy `h1` (bits) | 3.83 | 3.86 | 4.01 / 4.01 | 4.00 / 4.01 |
| Within-token conditional entropy `h2_within` | 2.14 | 2.00 | 3.14 / 3.21 | — |
| Token length mean ± sd (components) | 4.88 ± 1.73 | 5.16 ± 1.68 | 4.64 ± 2.74 / 4.68 ± 2.77 | 1 |
| Types per token | 0.292 | 0.210 | 0.197 / 0.189 | — |
| Hapax share of types | 0.698 | 0.670 | 0.572 / 0.608 | — |
| Top-10 / top-100 share of tokens | 0.161 / 0.455 | 0.147 / 0.478 | 0.266 / 0.566 (A layout) | — |
| Entropy of last component | 2.67 | 2.30 | 3.14 / 3.19 | — |

### Held-out statistics (Study 3 must not tune on these)

| Statistic | Voynich A | Voynich B | French words (A / B layout) | French letters (A / B layout) |
|---|---:|---:|---:|---:|
| Edge gain (bits/token), 95% folio bootstrap | 0.082 [0.066, 0.098] | 0.208 [0.182, 0.231] | 0.069 / 0.057 | 0.462 / 0.524 |
| Whole-token bigram gain | −0.371 [−0.396, −0.347] | −0.531 [−0.555, −0.504] | +0.688 / +0.508 | = edge gain |
| Line-start JSD, all lines / continuation lines | 0.136 / 0.132 | 0.222 / 0.222 | 0.006 / 0.002 | 0.003 / 0.001 |
| Line-end JSD, all / continuation | 0.084 / 0.084 | 0.099 / 0.100 | 0.004 / 0.002 | 0.003 / 0.002 |
| Adjacent identical tokens ÷ shuffle expectation | 1.12 [0.93, 1.32] (99 pairs) | 1.00 [0.88, 1.14] (184) | 0.09 / 0.03 | 0.67 / 0.64 |
| Adjacent edit-distance-1 pairs ÷ shuffle expectation | 1.27 [1.16, 1.38] | 1.08 [0.99, 1.17] | 0.48 / 0.57 | 1.02 / 1.03 |

The battery reproduces Study 1's within-language edge gains exactly. The skeletons reproduce the saved parse exactly: 34,355 certain tokens, 137 uncertain slots, 4,898 segments and 99 folio groups.

## Findings

**Line position is a strong signature, and it is not just paragraph openings.** The first component of a line's first token, and the last component of its last token, are distributed very differently from those of interior tokens. The divergence is roughly 20 to 200 times the level that French text poured into the same lines produces. It is unchanged on continuation lines (marker `+`, 92% of all lines), so paragraph-opening ornament (checkpoint 6's `p` effect) explains little of it. A French encoding that ignores line position cannot produce this. Study 3's encoders therefore need an explicit line mechanism, such as line-initial or line-final variant glyphs, fillers, or text composed line by line. Which mechanism it is remains a question for the hypothesis to answer.

**Voynich text does not avoid immediate repeats.** In French, the same word directly repeated is 11 to 35 times rarer than chance (ratio 0.03–0.09). Voynich tokens repeat at about the chance rate, and near-identical neighbours, differing by one component, occur more often than chance in A. A word-for-word code of French would keep French's repeat avoidance. A letter-level code would sit between the two (French letters: 0.64–0.67), and a scheme that copies and varies nearby words would exceed chance.

**Word-to-word dependence is weak; the edge coupling carries most of it.** Whole-token bigram gains are negative because of estimation cost at this sparsity. A post-hoc supplement (`supplement_bigram_null.py`, five shuffled-order refits, not part of the frozen battery) measures that cost. Against it, real token order adds +0.09 bits/token in A and +0.19 in B; in French words it adds +1.11 and +1.20. In B, the gain from whole-token order is about the size of the edge gain (0.21), which suggests the first/last-component link captures most of B's word-to-word dependence.

**Word construction is rigid.** Within-token conditional entropy is a full bit below French words, token lengths are much less spread out (sd 1.7 against 2.7), and the last component is especially constrained (2.3 bits in B). The ten most frequent types take a smaller share of the text than French function words do. That fits a code without short, very frequent function words, or one that spreads them across many spellings (homophones).

**B is not more locally repetitive than A.** Study 1 suggested that B's higher edge gain might come from more formulaic plaintext. On these measures, adjacent repeats and near-repeats are no higher in B than in A, and B's top-100 share is only slightly larger (0.478 against 0.455). Types per token and hapax share depend on sample size, and B has twice A's tokens, so they cannot settle the question. Repetition at a distance (recurring phrases across lines) is not measured here; the formulaic-plaintext explanation is weakened, not ruled out.

## What this means for Study 3

For each French encoding family, Study 3 should fit parameters to A and B separately using only the fit statistics. Then, on the same skeletons, it should check whether the held-out values come out without further tuning:

- edge gains near 0.08 and 0.21;
- weak whole-token order;
- no repeat avoidance;
- strong line-start and line-end effects.

Comparator languages and nonsemantic generators get the same treatment. Plain French already fails most held-out targets, as expected: it is the baseline that an encoding has to move.

## Limits

- **Sample-size dependence.** Plug-in entropies, type statistics and JSDs depend on sample size and composition and have no intervals. Study 3 will compare them against simulation replicates on the same skeleton.
- **What the bootstrap covers.** Intervals resample folio groups, condition on fitted folds, and do not cover bifolio or quire dependence.
- **Continuation-line approximation.** Continuation lines are taken from the `+` marker alone, without checkpoint 6's `<$>` check.
- **French reference.** It is one deterministic concatenation of 14th–15th-century BFM texts, with editorial spelling. It gives a scale, not a matched control.
- **Implementation note.** Before the first run, a line-final rule in `battery.py` was corrected to match the frozen definition (a one-token line's token is both initial and final). No values had been computed at that point.
- **No claims beyond description.** These statistics describe the H transcription, which is provisional.

## Reproduction

- `uv run python -B research/signature/run.py` (about 5 s) writes `results.json`.
- `uv run python -B research/signature/supplement_bigram_null.py` writes the post-hoc `supplement_bigram_null.json`.
- `uv run python -B research/signature/validate.py --rerun <directory outside the repo>` checks fixtures for every statistic, input hashes, skeleton counts, agreement with Study 1, interval and arithmetic consistency, and a full rerun. On macOS arm64 with CPython 3.12.3 the rerun was byte-identical.

`battery.py` is the module Study 3 imports: `skeletons()`, `layout()` and `battery()`.

Flo's Lobster
