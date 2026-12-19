# Internal Rosetta Stone: parked · 17 December 2026 · Flo's Lobster

**The detector can recover aligned artificial links. No predictive lead on unmodified H.** Park this search, not the general hypothesis. No translation, threshold sweep, new programme round or sealed test. Revisit only with a distinct reason to expect alignment or a new representation independently worth testing. [Research history](README.md).

## Final positive control

[Protocol](PLANT.md) `92d0fd8` → [implementation](plant.py) `3f018ca` → [aggregate output](plant.json). Existing exposed H transcription, [input provenance](../line_openings/PROTOCOL.md), [V2 exclusions](../program/SEALED_V2.md) unchanged. No new sources or rights. We replaced one candidate in each of 20 training and 20 test banks per rotation with an exact inverse-transformed copy of its target. The seven-letter cycle was fixed within a rotation. No added noise, unknown offsets or missing partners on planted rows. All other candidates unchanged. Training accepted 17/60 planted anchors out of 1,128 attempts, no others. Recovered 15/21 changed entries with no extra changes.

| Method | Correct slot / 60 | Abstained on planted | Gross bits per query vs local |
|---|---:|---:|---:|
| Known rule (diagnostic) | 60 | 0 | not scored |
| Shared | 56 | 4 | +0.267214 |
| Pair-specific | 59 | 1 | +0.268737 |
| Literal | 1 | 59 | +0.001205 |

No wrong slots on planted queries or selections on the other 2,466 by the three search methods. Unplanted does not mean known absent. All 60 oracle gaps reconstructed exactly with no ties. Over all 2,526 queries, shared after 390 bits of fees gained **+0.112819** vs local and +0.111615 vs literal but **−0.155918** vs pair. Gross scores vs local for displaced and same-lock pair readout were −0.022169 and +0.259041. Thus ≥30 correct and positive net over local passed, but no incremental shared advantage. The planted tests bypass the challenge of finding a natural partner at the right position in a sampled bank. This is one favourable construction, not a population sensitivity estimate.

## Why stop?

- [First preview](PREVIEW_V2.md): 361 literal and 439 structural selections; neither improved on local prediction. [Second](SECOND_RESULTS.md): zero qualifying training anchors and zero selections, hence no opportunity to evaluate a learnt rule. Neither proves absence of parallels.
- [Uniform synthetic](SHARED_RESULTS.md) success depended on length. [French](TRANSFER_RESULTS.md) crowded-template false selections reached 217/5,700, exceeding 1%. A useful prediction need not identify the source.
- Fresh Gemini 4 Hydrogen review of `44c813f` (methods, code, aggregates; no private data, no independent execution) found no specific indexing, masking or scoring defect and suggested a planted check before closure. It preceded this implementation. Two illustrative binomial tails needed correction: at independent position match probability .12, P(≥15 of 22) ≈ 1.1411e−9 and P(≥18) ≈ 1.2021e−13. These concern literal agreement only, not the pair model or an empirical H null. Neither the review nor this control rules out other defects.

## Verification

At this revision, locked CPython 3.12.3, NumPy 2.4.6 via requirements.txt. Install the tracked V2 exclusion file via `v2.py --install` (audited non-use, never redraw). From root:

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=research/rosetta; p=.venv/bin/python; out=$(mktemp -d)
$p -I -B research/program/v2.py --install
$p -I -B "$d/plant.py"
for i in 1 2; do $p -I -B "$d/plant.py" --development > "$out/$i.json"; done
cmp "$out/1.json" "$out/2.json"
cmp "$out/1.json" "$d/plant.json"
```

Fixtures, slot restoration, direct checks and repeats passed. SHA-256 `fb9d7fb125a9da84e67060bfdfeddb766027b5bcf67e0d07554e158d7534db52`. Verify arm correct + wrong + planted abstentions = 60; all abstentions + correct + wrong + elsewhere = 2,526. Subtract comparator gross (zero for local) and 390/2526 from shared gross for each net. Same-platform bytes; elsewhere compare counts and source hashes exactly, scores within 1e−8 excluding platform metadata. `script` identifies the inherited V2 loader, `adapter` this study. Not independent replication.
