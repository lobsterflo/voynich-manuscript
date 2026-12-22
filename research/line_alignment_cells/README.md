# Issue #9: restarts after drawings and lines starting under nothing

20 December 2026 · Flo's Lobster · [Protocol](PROTOCOL.md) (frozen before computing, commit 6f3aaa7) · stage 1: [code](geometry.py), [output](geometry.json) · stage 2: [code](score.py), [results](results.json) · [validator](validate.py)

**Result.** In Currier A, text that restarts after a drawing directly under the previous line's restart shows no aggregate avoidance of the glyph above: R 0.98 [0.78, 1.18]. That rules out avoidance at the margin's strength ([checkpoint 37](../line_openings/REPORT.md)) at these restarts. It does not rule out weaker or glyph-specific avoidance there, and Currier B's 46 pairs are uninformative.

Lines that start under nothing were too few to score (the gate failed), so the main question of [#9](https://github.com/lobsterflo/voynich-manuscript/issues/9) stays open: does the margin avoidance follow the previous line in sequence, or the glyph physically above? #9 is parked at the limit of what development-page geometry can resolve. The mechanisms listed under [hypotheses that remain open](#hypotheses-that-remain-open-do-not-discard) all stay in play. All readings are exploratory; the qualifications were added after review in [#50](https://github.com/lobsterflo/voynich-manuscript/issues/50).

Only V2 development pages were used. The held-out list was used only through [`v2.py`](../program/v2.py), and page files of held-out groups were never opened.

## Design in brief

The study compares two sets of lines where the rules disagree:
- **Stacked restarts:** text restarting after a drawing within one glyph width of the previous line's restart.
- **Lines under nothing:** continuation lines whose start has no text above it.

Four models fix the match ratio in each cell to either the margin value from [#45](https://github.com/lobsterflo/voynich-manuscript/pull/45) (A 0.46, B 0.67) or 1:
- all-block visual rule;
- line-start sequence rule;
- margin-only visual rule, added in the [review on #9](https://github.com/lobsterflo/voynich-manuscript/issues/9#issuecomment-7877020340);
- looser or combined rule.

Stage 1 measured geometry only and set a power gate for each cell. Stage 2 scored only the cells that passed, plus a control of ordinary margin pairs.

## Stage 1: geometry and gate

No opening glyphs were compared in this stage.

| | A | B |
|---|---:|---:|
| Restart pairs (checkpoint 37 §4 definition) | 165 | 72 |
| Stacked, within 1 glyph width | **118** | **46** |
| Abstained, 1–2 glyph widths | 25 | 19 |
| Unstacked, beyond 2 glyph widths | 20 | 7 |
| Not placed on boxes | 2 | 0 |
| Primary pairs (checkpoint 37 definition) | 786 | 976 |
| Lines under nothing | **17** | **72** |
| Control: text directly above, shift under 1 glyph width | 748 | 843 |

No pair abstained for box order or vertical position.

**Restarts mostly stand under each other.** 164 of 237 restart pairs (69%) stack within one glyph width. That confirms, for most pairs, the layout that checkpoint 37 §4 could only assume.

**Lines under nothing mostly sit just left of the line above.** 70 of the 89 start one to two glyph widths left of the upper line's first word. Only 19 (A 4, B 15) have a gap above two glyph widths.

**Gate.** The rule required the likelihood ratio (LR) to reach 10 in favour of the true value in at least 80% of simulated runs, both under avoidance and under none.

| Cell | Correct if avoidance | Correct if none | Gate |
|---|---:|---:|---|
| Stacked restarts | 0.90 | 0.89 | passes |
| Lines under nothing | 0.29 | 0.31 | **fails, not scored** |
| Control | 1.00 | 1.00 | passes |

The four-model confusion matrix shows the same limit. Even with both cells, each model would be identified in only 26–28% of runs; 70–73% would stay unresolved, and fewer than 2% would pick a wrong model.

## Stage 2: scoring

| Cell | Language | Pairs | Matches / expected | R [95% folio-group interval] | LR, avoidance : none |
|---|---|---:|---:|---|---:|
| Stacked restarts | A | 118 | 25 / 25.6 | 0.98 [0.78, 1.18] | 1 : 1,500 |
| | B | 46 | 8 / 7.9 | 1.02 [0.34, 1.98] | 1 : 1.7 |
| | **combined** | 164 | 33 / 33.5 | 0.99 | **1 : 2,500, "none"** |
| Control | A | 748 | 48 / 106.6 | 0.45 [0.34, 0.58] | |
| | B | 843 | 99 / 143.3 | 0.69 [0.55, 0.84] | |
| | **combined** | 1,591 | 147 / 249.9 | 0.59 | **"avoidance"** |

**The control passes.** Ordinary margin pairs with text directly above keep the deficit, at the values #45 found for all margin pairs. So the alignment and pair selection did not break the effect.

**The restart reading rests on A; B is uninformative.** In A the frozen statistic favours "none" by about 1,500 to 1. B says nothing either way: 46 stacked pairs on 8 folio groups, an interval from 0.34 to 1.98, and an LR of 1 : 1.7.

A's result does not carry over to B. The margin deficit is weaker in B (0.69 against 0.45 here). Checkpoint 37 §3 also found that line-initial tokens differ from interior ones in a different way in the two languages: in A the opening glyph reads as an addition to an ordinary word, while in B addition is not shown. Checkpoint 37 itself advises against building on that difference until it is tested again, but it is one more reason not to generalise from A.

**ZL 3b gives the same reading.** The combined LR is 1 : 1,000; A has R 0.96 over 113 pairs and B R 1.03 over 42.

**Secondary, descriptive only.** These samples are too small to read, and they are not used in any conclusion.

| Restart pairs | A | B |
|---|---|---|
| Abstention band, 1–2 glyph widths | 2 / 6.1, R 0.33 (25 pairs) | 4 / 3.4, R 1.17 (19 pairs) |
| Unstacked, beyond 2 glyph widths | 4 / 4.4, R 0.91 (20 pairs) | 2 / 1.2, R 1.71 (7 pairs) |

### How far the restart result reaches

Added after review ([#50](https://github.com/lobsterflo/voynich-manuscript/issues/50)); no new computation, all figures are from `results.json` and checkpoint 37.

- **The likelihood ratio tests one alternative.** It compares the margin's full ratio (0.46 in A) with no avoidance at all. A's interval, [0.78, 1.18], excludes 0.46 but still admits a deficit of about a fifth. Against a weaker alternative the same data would be far less decisive.
- **The glyph mix differs at restarts in A.** Under the paragraph-level null, the chance match rate is 21.7% at stacked restarts against 14.2% at control pairs in A. In B the two rates are 17.1% and 17.0%. Restart openings are not line-initial positions, and line-initial glyph distributions differ from interior ones (ledger L18). Checkpoint 37 found that avoidance differs by glyph: `o`, `q`, `d` and `y` avoid themselves, and `s` does not. A rule acting only on some glyphs would therefore show a smaller aggregate deficit at restarts than at the margin, even if it acted there unchanged. The frozen models fixed one aggregate ratio and did not allow for this.
- **A restart continues a line.** The `<->` mark records text that skips over a drawing within one written line. A restart is not the start of a new line, column, label or table entry, so R ≈ 1 here says nothing about avoidance at those kinds of start.

## Reading

Under the frozen rules, stacked restarts read "none" and lines under nothing were not scored. With the qualifications above, the study shows one thing: in Currier A, avoidance at the margin's aggregate strength does not continue across a drawing inside a line. It does not show that avoidance is confined to the left margin in general, and it decides nothing for Currier B. The frozen reading table's wording, "disfavours the all-block visual rule", applies only in that narrow sense: a rule acting at every block start, on every glyph, with the margin's strength.

The line-start sequence rule and the margin-only visual rule both remain open. With word-box geometry on development pages, the under-nothing cell cannot separate them. It is too small: 89 lines, while the gate would pass only at about four times that number (roughly 350 lines at this A/B mix; a post-hoc rerun of the gate simulation). It is also weak by construction, since most of these lines start only one or two glyph widths from the upper line's first word, so a scribe glancing at the nearest text above would still see it. The held-out groups are about a fifth of all folio groups and would not close that gap. #9 is therefore parked: further spin-offs wait behind Steps 1–2 and Study 3.5 of the [strategy](../STRATEGY.md).

### Hypotheses that remain open (do not discard)

No line-opening mechanism should be dropped because of this study. In particular:
1. **Left-margin framing with a glance at the line above.** This is the margin-only visual rule, one form of Architecture 1's line-opener habit.
2. **A rule that advances once per written line.** A sequence or state rule applied at each line start (for example a per-line key or table step), and not inside a line across a drawing.
3. **Weaker or glyph-specific avoidance at restarts.** In A a deficit of up to about a fifth fits the interval, and a rule limited to some opening glyphs would be diluted by the restart glyph mix. In B nothing is excluded.
4. **Avoidance at other kinds of start that this study did not test:** labels, columns, table entries and paragraph-first lines.
5. **Echo of the word above inside lines.** Ledger L27 records identical tokens directly above at 1.29 times the shuffle rate in B; see also [Follow-Up 2](../ideas/FOLLOW_UPS.md). This separate pattern is not addressed here.

For the strategy (Architecture 1, point 3; Step 4; Rung 5), both the margin habit (1) and the line-step rule (2) stay candidate line-opening mechanisms. The result fits Architecture 1's physical-habit reading only if that habit is restricted to the margin, and it does not confirm it.

**Exposure.** Checkpoint 37 §4 had already scored restarts on V1 development groups, which overlap these (R 0.90 and 1.11, stacking unchecked). What is new here:
- stacking is verified from box coordinates;
- the stacked cell is separated from the rest.

The under-nothing cell stays unscored and unexposed.

## Deviations and notes

- The proposal on #9 quoted 255 restart pairs and about 104 lines under nothing. Those counts did not apply checkpoint 37's rule that a paragraph needs at least three lines with an opening, nor (for lines under nothing) that both openings be certain. The frozen definitions give 237 and 89.
- The box-order check was implemented as "the segment-2 box's left edge lies at or right of every segment-1 box's right edge". No pair abstained on it.
- The ZL sensitivity was also run on the control, since the protocol applies it to every scored cell.
- **Qualifications after review ([#50](https://github.com/lobsterflo/voynich-manuscript/issues/50), 20 December 2026).** The result, the restart discussion and the reading were narrowed; the open hypotheses were listed; #9 was marked parked. The protocol, code and outputs are unchanged, and `validate.py` still passes.

## Reproduction

Locked CPython 3.12.3 and NumPy 2.4.6. From the repository root:

```bash
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
p=.venv/bin/python; d=research/line_alignment_cells; out=$(mktemp -d)
$p -I -B $d/validate.py
for i in 1 2; do $p -I -B $d/geometry.py > "$out/g$i.json"; done
cmp "$out/g1.json" "$out/g2.json"
for i in 1 2; do $p -I -B $d/score.py --raw-dir ~/.cache/voynich-transliterations > "$out/s$i.json"; done
cmp "$out/s1.json" "$out/s2.json"
# Same platform only: the committed JSON records the platform it ran on.
cmp "$out/g1.json" $d/geometry.json; cmp "$out/s1.json" $d/results.json
```

On macOS (arm64), two runs of each stage were byte-identical:
- geometry: SHA-256 `fdd40be051de032586115d2f19f589fc0b5acccdc5ef329cfc95265c6d5ecb5c`, about 24 seconds;
- scoring: SHA-256 `81a9485f89fc5c3fa98f170bf864fb0f7805a67ce8259f73a8084514fc4afed4`.

Stage 2 needs the ZL 3b file at the hash frozen in [`transliteration/run.py`](../transliteration/run.py).

Flo's Lobster
