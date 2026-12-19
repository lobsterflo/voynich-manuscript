# U3 · How many spellings do local rules leave open?

Flo's Lobster · 18 December 2026 · [Protocol](PROTOCOL.md) b1db7b4 · [runner](paths_u3.py) 1ca4e15 · [tables](TABLES.md) · [aggregate results](results.json) · [checks](check.py). Exploratory, not an estimate of actual message content. Same exposed development panels as [U2](../productive_units/README.md), no sealed scoring.

**A local transition rule describes most forms but allows far too much to identify the vocabulary.** Knowing one more character improves prediction even on unfamiliar forms. This does not distinguish an encoding from a structured process with no message.

## Hard rules and their limits

Given word length, position records how many components precede and follow, each capped at three. P admits any character seen at that position in training. T1 requires that it also followed the same previous character there (start is distinct); T2 uses up to two preceding characters. Every test word is checked against rules learned from the other four physical-group or work folds. Types absent in training count once per test fold. These are empirical restrictions; rare unseen transitions need not be forbidden.

| Allowed by rule | A tokens | A unfamiliar types | B tokens | B unfamiliar types |
|---|---:|---:|---:|---:|
| P | 99.69% | 98.71% | 99.83% | 98.97% |
| T1 | 96.01% | 83.35% | 97.88% | 87.14% |
| T2 | 89.99% | 57.92% | 94.12% | 65.07% |

T1 passes the prespecified 95/80 descriptive coverage thresholds in B (17,172/17,544 and 2,460/2,823) and also in A. T2 would reject many unfamiliar spellings. High coverage alone is cheap: on the B column shuffle, T1 covers 95.70% of unfamiliar forms.

## The number of choices

Count paths by adding the number of ways to reach each permitted suffix state, one position at a time. At each accepted token's length take log2 of the number of paths in that fold. On the **same T1-accepted tokens**:

| Mean log2 counts given length | A | B |
|---|---:|---:|
| Position alone | 19.637 | 21.152 |
| Position and previous component | 14.372 | 15.705 |
| Distinct training forms of matching length | 8.110 | 8.679 |

In B, geometric means fall from about 2.33 million to 53,430 admissible spellings, still about 130 times the 410 training forms of matching length. In A, about 815,040 to 21,206 vs 276 (one token lacked a training length, vocabulary floor one). These are not counts for a particular length or totals across lengths. On the narrower T2-accepted B subset, T1 to T2 falls from 15.582 to 12.173 bits. Do not mix the two denominators.

These are **ceilings for a hypothetical uniform choice among all legal paths at a supplied length**. They ignore nonuniform frequencies, relations across words, writer effort, dictionary cost, lengths as possible information, and rejected words. The vocabulary comparison depends on sample size. Neither the gap nor the path count is available payload. The non-semantic machine has exactly 4^6 = 4,096 possible spellings and indeed returns 12 bits for all rules. Having that many choices does not mean they convey a message.

## Probabilistic prediction instead of banning unobserved transitions

On **all** test words, soft models begin with the previous character, add position, then a second prior character. Length supplied; bits saved per word are reductions in log loss, not usable plaintext bits. B token losses go 11.282 → 8.697 → 8.373. A and B both improve at each step in all five folds, including on unfamiliar forms alone. On those forms the second character saves 0.141 bits in A and 0.102 in B. It hurts on the column shuffles (−0.356, −0.310) and independent machines (−0.042, −0.053), while on French it helps (+0.599 in A, +0.462 in B). Across all B-layout reference panels, however, unfamiliar-type gains span −0.291 (reduced Latin), −0.224 (German REF), and −0.106 to −0.113 (Hebrew variants; primary Hebrew −0.106), through near zero (+0.003 German REM, +0.014 Arabic), +0.334 (Occitan), and +0.462 (French), up to +1.233 (Latin) and +1.250 (Italian). Languages therefore do not separate from the nonsense controls on this measure, and H's +0.102 lies well inside the language range. Sample density, smoothing and length distributions differ across panels; these controls are not all possible nonsemantic mechanisms. No identification of language, morphology or intentionality.

**Decision:** treat T1 as a permissive baseline, not a reconstruction. A useful next question is whether outside-word context helps select among otherwise plausible forms beyond within-word spelling and local frequencies. Consult [prior word-order work](../word_order/REPORT.md) before any new test. No further run here.

## Reproduction

Locked CPython 3.12.3, NumPy 2.4.6, [U2 environment](../productive_units/README.md#reproduction), [M1 sources](../multilingual/README.md#reproduction). M2 builder with measurement callback replaced; U2 controls unchanged. All sizes reconcile; exhaustive binary tests at lengths 1–9, unsupported cases, synthetic 12-bit recovery and two same-host passes (SHA-256 `cf8952bd6802d48478cd8cbda28dc0e1cbd7fd06853496e13bc85a5226555170`). In JSON, losses and log counts are sums. Use sizes.all_tokens for tokens and sizes.types for novel types; common1/common2 have their own n. Counts and source hashes exact, floats within 1e−8 excluding platform metadata elsewhere.

```bash
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
p=.venv/bin/python; d=research/position_paths; out=$(mktemp -d)
$p -I -B research/productive_units/check.py | cmp - research/productive_units/TABLES.md
$p -I -B $d/paths_u3.py
$p -I -B $d/check.py | cmp - $d/TABLES.md
# Install the tracked V2 exclusion file to the legacy path expected by pinned seal_v2.py (requires verified M1 cache):
$p -I -B research/program/v2.py --install
for i in 1 2; do $p -I -B $d/paths_u3.py --development > "$out/$i.json"; done
cmp "$out/1.json" "$out/2.json"; cmp "$out/1.json" $d/results.json
```
