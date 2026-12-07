# Study T: second transliteration (Zandbergen–Landini)

2026-12-07 — Flo's Lobster. Log checkpoint 36. Exploratory. The protocol was frozen and committed before any comparison was computed ([`PROTOCOL.md`](PROTOCOL.md), 2b288c0).

Every earlier result rests on one transcription, the H layer of the interlinear archive. There is no human annotator to check the scans, so this study uses a second, independent transliteration of the whole manuscript: Zandbergen–Landini (ZL), version 3b of 13 May 2025. The file is not committed. `fetch.py` downloads it and checks its hash.

## Summary

- **The two transliterations agree on 98.0% of aligned glyphs.** Even so, only 34% of prose lines are identical, and 88.5% of H's tokens appear unchanged at the same position in ZL. One token in nine differs somewhere.
- **The doubtful distinctions are a short, consistent list.** In order of frequency:
  - a/o;
  - r/s;
  - ch against ee;
  - k/t;
  - ch/sh;
  - o/y;
  - g/m (rare, but the least stable).

  ZL's own markings of doubtful readings name the same pairs (Spearman 0.52 over 91 glyph pairs). Two independent sources agree on where the text is hard to read.
- **About 5% of word spaces differ.** ZL has a space H lacks twice as often (1,103) as the reverse (553). Currier A disagrees more than B on every measure.
- **Most measured targets are robust.** Three crossed the frozen threshold:
  - **Edge coupling in A:** 0.082 → 0.101 bits.
  - **Space predictability (both sides):** in A 0.766 → 0.748, in B 0.836 → 0.818.

  One statistic without an interval moved a lot: **whole-token order gain in A** went from 0.083 to 0.131, about 57% more. The vocabulary statistics hardly move.
- **The A/B contrast survives, smaller.** B's edge coupling is 2.2 times A's under ZL, against 2.5 times under H.
- **Study 3's outcome is unchanged.** Rescoring all 9,136 simulated runs against the ZL targets leaves nothing reproducing the signature. The best match counts are 14 of 19 in A and 13 of 19 in B.
- **ZL's own doubts barely matter.** Swapping every alternative reading for its second option moves no target past the threshold.

## Part 1: where the transliterations disagree

Prose loci present in both: 4,117 of H's 4,119. Five lines align so poorly (edit distance above half the line) that they are excluded from the tallies. ZL has 4,130 prose lines; 11 lie on pages without a folio group and are excluded from Part 2.

| | All | Currier A | Currier B |
|---|---:|---:|---:|
| Loci | 4,117 | 1,557 | 2,465 |
| Identical lines | 34.0% | 27.4% | 38.1% |
| Aligned H glyphs | 173,837 | 53,855 | 117,343 |
| Glyph agreement (per 1,000) | 980.2 | 975.9 | 982.6 |
| Substitutions (per 1,000) | 10.9 | 12.6 | 9.7 |
| H glyph absent in ZL (per 1,000) | 8.9 | 11.5 | 7.7 |
| Extra glyph in ZL (per 1,000) | 3.7 | 5.9 | 2.6 |
| H tokens identical in ZL | 88.5% | 87.1% | 89.4% |
| Space positions disagreeing | 5.4% | 6.8% | 4.7% |
| Space in H only / in ZL only | 553 / 1,103 | 209 / 436 | 337 / 645 |

Loci on pages without a Currier label count only under "All".

**Substitutions.** The rate is per 1,000 H occurrences of either glyph of the pair; all strata.

| Pair | Count | Per 1,000 | ZL marks as alternative |
|---|---:|---:|---:|
| a ↔ o | 490 | 13.9 | 141 |
| r ↔ s | 230 | 17.5 | 91 |
| e ↔ h | 176 | 5.1 | ch/ee: 24 |
| c ↔ e | 152 | 5.0 | (as above) |
| k ↔ t | 117 | 7.3 | 16 |
| c ↔ s (ch/sh) | 80 | 4.2 | — |
| o ↔ y | 78 | 2.0 | 43 |
| e ↔ o | 52 | 1.3 | — |
| g ↔ m | 44 | 41.1 | 19 |
| a ↔ y | 41 | 1.4 | 20 |

The alignment scores ch against ee as two substitutions, c ↔ e and h ↔ e, which is why both pairs appear in the table. Glyphs most often present in only one transliteration: e (263 in total), i (246), o (225), h (217), c (189) and y (179). The i and e differences are mostly run lengths, as in `in`/`iin` and `e`/`ee`.

**ZL's own uncertainty.** ZL marks 656 alternative readings in prose, at 650 tokens. Over the 91 single-glyph pairs seen in either tally, the rank correlation between ZL's alternative counts and the H–ZL substitution counts is 0.52.

## Part 2: do the targets move?

The Study 3 held-out components, computed identically on H and on ZL (primary readings). **Sensitive** means the ZL value lies outside H ± the Voynich half-width used in Study 3.

| Component | A: H | A: ZL | A status | B: H | B: ZL | B status |
|---|---:|---:|---|---:|---:|---|
| H1 edge gain | 0.082 | 0.101 | **sensitive** | 0.208 | 0.220 | robust |
| H2 order gain | 0.083 | 0.131 | no interval | 0.188 | 0.211 | no interval |
| H3 line-start JSD | 0.136 | 0.144 | no interval | 0.222 | 0.226 | no interval |
| H3 line-end JSD | 0.084 | 0.085 | no interval | 0.099 | 0.097 | no interval |
| H4 adjacent repeat ratio | 1.120 | 1.053 | robust | 1.008 | 0.968 | robust |
| H4 near-repeat ratio | 1.312 | 1.266 | robust | 1.084 | 1.108 | robust |
| H5 cross-line coupling | −0.011 | −0.014 | robust | 0.003 | 0.003 | robust |
| H6 start-position drift | 0.013 | 0.013 | no interval | 0.017 | 0.018 | no interval |
| H7 gain into last component | 0.014 | 0.011 | no interval | 0.013 | 0.013 | no interval |
| H8 distance-2 memory | 0.007 | 0.008 | robust | 0.007 | 0.005 | robust |
| H9 line cohesion | 0.009 | 0.008 | robust | 0.007 | 0.006 | robust |
| H10 similarity d = 1–4 | 1.048, 1.041, 1.014, 0.994 | 1.046, 1.041, 1.022, 0.981 | robust (all) | 1.011, 1.083, 1.030, 1.019 | 1.009, 1.077, 1.026, 1.020 | robust (all) |
| H11 r_fwd | −0.307 | −0.414 | robust | −0.270 | −0.267 | robust |
| H11 r_bwd | −0.005 | −0.100 | robust | −0.438 | −0.429 | robust |
| H12 space predictability, both sides | 0.766 | 0.748 | **sensitive** | 0.836 | 0.818 | **sensitive** |
| H12 space predictability, left | 0.687 | 0.677 | no interval | 0.786 | 0.765 | no interval |

**Fit set** (H → ZL):

| | Types per token | Hapax share | h2 within token | Mean token length |
|---|---|---|---|---|
| A | 0.292 → 0.286 | 0.698 → 0.688 | 2.137 → 2.143 | 4.88 → 4.79 |
| B | 0.210 → 0.207 | 0.670 → 0.678 | 2.003 → 1.996 | 5.16 → 5.09 |

ZL has slightly more certain tokens (A 11,194 against 11,044; B 22,989 against 22,778). Its extra spaces give more, shorter tokens.

**ZL alternative against ZL primary:** all 13 components with an interval are robust. The largest move is in the B adjacent-repeat ratio: 0.968 → 1.048, inside its half-width of 0.129.

**Reading.** The changes follow from where the transliterations differ. ZL's extra word spaces cut tokens at places H joins them. That lowers space predictability, because more spaces fall where the neighbouring glyphs do not announce them. It also changes which glyphs meet at token junctions, which moves edge gain and order gain, mostly in A, where the space disagreement is largest. This is an inference from the pattern, not a separate test.

## Consequences (rules fixed in the protocol)

1. **Ledger.** Qualifying entries are appended for the sensitive statistics:
   - edge gain in A (L9, L28);
   - space predictability (L8, L30).

   The large order-gain change in A, which has no interval, is noted with them (L13, L14). Existing entries are not edited.

2. **Study 3.** The deciding components H1 (A) and H12 (A and B) are sensitive, so the protocol makes a Study 3 rerun on ZL targets a follow-up. No re-simulation is needed, because only the targets change. The post-hoc supplement [`supplement_study3_rescore.py`](supplement_study3_rescore.py) applies the frozen Study 3 rule to every simulated run, with the ZL targets.
   - **Nothing reproduces** the signature in either stratum.
   - Best matches: 14 of 19 in A and 13 of 19 in B. The meaningless generator N2 reaches 14 of 19 in A without the line-edge overlay; with it, the best are 12 of 17 (A) and 13 of 17 (B).
   - Only word-code configurations pass the vocabulary check (2 in A, 3 in B).
   - The mean match count changes by −0.05 (A) and +0.16 (B).

   Study 3's conclusions hold under either transliteration.

3. **For key recovery (Study 4) and the transcription workstream:**
   - The uncertain distinctions are a/o, r/s, ch/ee, k/t, ch/sh, o/y, g/m, and i and e run lengths.
   - About 5% of word spaces are uncertain, more in A.
   - A solver should treat these as noisy channels, not fixed symbols, and should be run on both transliterations.

## Limits

- **Two transliterations are not ground truth.** Where both agree, both can be wrong. How far ZL drew on earlier transcriptions, including Takahashi's, was not assessed. If it did, agreement overstates reliability.
- **The alignment is mechanical.** Minimum edit distance with a fixed tie-break can split one reading difference into several glyph events, as with ch against ee. Rates are indicative.
- **Uncertain tokens** (`?`, rare glyphs, odd joins) are excluded from the glyph tallies in both transliterations. Their treatment follows H's parser.
- **Exploratory.** Several post-hoc readings are flagged as such, including the Study 3 rescoring.

## Reproduction

```
uv run python -I -B research/transliteration/fetch.py --raw-dir ~/.cache/voynich-transliterations
uv run python -B research/transliteration/run.py --raw-dir ~/.cache/voynich-transliterations           # about 20 s
uv run python -B research/transliteration/supplement_study3_rescore.py
uv run python -B research/transliteration/validate.py --raw-dir ~/.cache/voynich-transliterations
```

The validator checks:
- the hashes and parser fixtures;
- that the H-side targets equal Study 3's;
- that the tallies are consistent;
- that a full rerun equals `results.json` at 1e-12;
- that no transcription token of five or more glyphs appears in `results.json`;
- that the supplement reproduces.
