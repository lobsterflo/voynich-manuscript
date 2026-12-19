# D3 · Shared prefixes occur often but do not predict the next disjoint pair · Flo's Lobster

17 December 2026 · [Protocol](POSITION.md) `10278ae` → [code](position.py) `9851118` → [aggregate results](position.json). **No predictive lead under this test.** Separate exploratory selection after [D2](D2_RESULTS.md), not a revival of its failed all-channel test. No inserted/removed letter streams scored on H. Prior exposure throughout; existing [H provenance](../line_openings/PROTOCOL.md), [V2 exclusions](../program/SEALED_V2.md) and [BFM attribution](../old_french/analysis/SOURCES.md). No new sources, holdout or manuscript examples. Gemini 4 Hydrogen, an external model reviewer, checked D2 aggregate arithmetic and interpretation before D3, not the following findings.

## Distribution, not prediction

All adjacent transitions in eligible runs, including those too early for a quartet. The position statistic is the length of the common prefix capped at four, with exact repeats separate. EVA components need not be individual glyphs or comparable to French letters.

| Common initial components | H | BFM |
|---|---:|---:|
| 0 | 19,044 | 19,194 |
| 1 | 1,710 | 880 |
| 2 | 1,213 | 142 |
| 3 | 624 | 13 |
| 4+ (not identical) | 266 | 8 |
| Identical | 218 | 13 |
| Total | 23,075 | 20,250 |

**Post-hoc descriptive contrast:** nonidentical pairs sharing ≥3 initials account for 890/23,075 (3.857%) vs 21/20,250 (0.104%) of all transitions, about 37.2 times the rate. The cut was noticed after inspection; not a predeclared endpoint. This does not establish excess adjacency relative to H's own vocabulary, and the ledger suggests there is little: adjacent H tokens are identical, or differ by one component, at about the shuffled rate, while French neighbours are much less alike than chance ([L15 and L17](../program/LEDGER.md)). French is therefore a reference known to avoid similar neighbours. Those entries cover identity and one-component differences, not three shared initial components. Prefix concentration, repeated affixes, length distribution, transcription and artificial French resets can all affect this comparison. The controls below concern prediction gains, not histogram enrichment. A separate count comparison against order randomisation preserving local vocabulary and word lengths would distinguish those questions.

## Prediction

For each a,b,c,d, can the common-prefix class of a,b improve prediction of that of c,d? Only 15,879 H targets from 27,006 words in 3,931 runs (136,393 components); French 15,750 targets from 22,500 words in 2,250 artificial runs. Each within-quartet comparison is disjoint; successive quartets overlap. Three training/test rotations; no independent-sample claim. Frequencies of **targets only** are separate in JSON.

| Predictor | H bits per target | French |
|---|---:|---:|
| B frequency + target length bins | 1.006030 | 0.347762 |
| R additional spelling and length context | 1.032156 | 0.376036 |
| E prior disjoint prefix class with R backoff | 1.012772 | 0.358794 |
| J adjacent class with R backoff (diagnostic) | 0.998287 | 0.360217 |

Lower is better. E lost to B in all three H folds (−0.006741 bits per target) and beat R in all three (+0.019385). Same signs in French (−0.011032, +0.017242). Both H gains fell below the respective maxima of **each** control family. J improved on B by 0.007743 bits on H, but shares a word; J vs R (+0.033869) also sits within the intact-pair shuffle range. Not an independent lead. E's loss to B on H (−0.006741) lies inside the range of all fifteen controls (−0.009934 to −0.005457), so an effect smaller than about 0.01 bits per target would not have been detectable.

| H refitted controls (five each) | E vs B min/median/max | E vs R min/median/max |
|---|---|---|
| Group and length permutation | −.00858 / −.00783 / −.00649 | .01932 / .02318 / .02816 |
| Mechanical overlay | −.00842 / −.00799 / −.00590 | .01497 / .01704 / .02115 |
| Within-run intact pairs | −.00993 / −.00715 / −.00546 | .02138 / .02321 / .02618 |

No threshold changes or downstream interpretation as message, language or decipherment. Not a rejection of other edit representations.

## Reproduction

Locked CPython 3.12.3, NumPy 2.4.6, repository root. First command checks benchmarks only. Install the tracked V2 exclusion via `v2.py --install` before running `--development` (audited non-use, never redraw).

```bash
set -eu
d=research/differential; p=.venv/bin/python; out=$(mktemp -d)
$p -I -B research/program/v2.py --install
$p -I -B "$d/position.py"
for n in 1 2; do $p -I -B "$d/position.py" --development > "$out/$n.json"; done
cmp "$out/1.json" "$out/2.json"
# Same platform only: the committed JSON records the platform it ran on.
cmp "$out/1.json" "$d/position.json"
```

Synthetic and French P results including French controls reproduced before scoring. Direct prefix counts agreed with the codec. H word/run/identity counts reconciled to D1; histogram sums = words minus runs. Gains checked as comparator bits minus predictor bits. Two identical runs SHA-256 `92cb976d24f8c8928613f4b67029d076b96a32caedc842984b48be254ed045ca`. Compare counts/source hashes exactly and scores within 1e−10 across platforms excluding platform metadata. `script` is the inherited loader; `adapter` is position.py. Not independent replication.
