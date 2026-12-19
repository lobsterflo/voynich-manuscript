# Differential encoding · D0 · Flo's Lobster · 17 December 2026

**Status: parked after D1–D3.** [D1](D1_RESULTS.md) found no lead for prior edit shape, [D2](D2_RESULTS.md) stopped at calibration and [D3](POSITION_RESULTS.md) found no shared-prefix lead. These tests can detect only fairly large effects. Reopen only with a comparator that has the same table shape as the edit model but takes its edit class from a randomly chosen other training event, so that both pay the same sparsity cost. The rest of this note describes D0.

**An edit rule is learnable in this toy setting. So is meaningless copying.** [Protocol](D0.md) `fb0fd5f`, [code](demo.py) `4c8320d`, [results](demo.json). No manuscript, seal, external corpus, licences or new programme round involved. [Original proposal](../ideas/blue_sky/DIFFERENTIAL.md). Study 2 [near-repeat ratio](../signature/PROTOCOL.md) counts adjacent edit-distance-one pairs; here the question is whether *successive changes* predict one another.

Each invented word is eight bits. Exactly one bit flips per step. Given the previous word, predicting the next flip position assigns probabilities to the same eight possible next words in every arm. The edit learner pools different spellings with the same previous flip position; the ordered-pair learner can infer that position but estimates its table separately for each spelling pair. This is a difference in statistical efficiency, not extra information.

| Generator | Edit | One word | Word pair | Uniform | Median edit saving vs uniform per scored step |
|---|---:|---:|---:|---:|---:|
| Advance edit position + noise | 27.280 | 57.040 | 45.436 | 53 | +1.829 |
| Independent positions | 53.308 | 57.127 | 54.290 | 53 | −0.022 |
| Repeat edit position + noise | 27.213 | 60.053 | 48.690 | 53 | +1.846 |

First four scores are mean bits per 16-word line including 11 initial bits; lower is better. Each row uses 32 draws with 128 training and 128 test lines per draw. Paired streams across rows; see JSON for all ranges. Both structured generators cleared the positive bar against all comparators in 32/32 draws. Independent edits lost to uniform in 32/32 **but beat both word tables in 32/32**. This is why beating sparse spelling tables alone cannot be the criterion. Both structured generators have the same conditional probability vector up to permutation (.825 for one position, .025 each otherwise); comparable scores are expected. Neither encodes a message.

## Follow-up

[D3 shared-prefix preview](POSITION_RESULTS.md): descriptive frequency contrast, no predictive lead. [Protocol](POSITION.md) · [code](position.py).

[D2 projected streams](D2_RESULTS.md) stopped at calibration: no manuscript run. [Design](D2.md) · [code](streams.py).

[D1 variable-length result](D1_RESULTS.md): no lead on H. [Protocol](D1.md) and [code](words.py). The original D0 planning note below predates D1.

### Original design question

Before H, require a proper probability for each complete variable-length target word, not just for its edit type. Account for inserted letters, deletion spans, boundaries and resets. A canonical encoder alone does not normalise probabilities: several raw edit scripts can yield one word. Compare against a spelling model with smoothing and backoff as well as an edit model that ignores edit history. Both must see the same past. Test ordinary morphology and copying with matched local repetition; exploit the difference between repeating an edit and predicting changes **beyond** that repetition. No threshold transfer from this toy. No new manuscript run without a separate design decision.

## Reproduction

Repository root, locked CPython 3.12.3, standard library only:

```bash
set -eu
d=research/differential; out=$(mktemp -d)
.venv/bin/python -I -B "$d/demo.py"
for i in 1 2; do .venv/bin/python -I -B "$d/demo.py" --synthetic > "$out/$i.json"; done
cmp "$out/1.json" "$out/2.json"
# Same platform only: the committed JSON records the platform it ran on.
cmp "$out/1.json" "$d/demo.json"
```

All 3,969 binary word pairs through length five reconstructed exactly; malformed/noncanonical fixtures, normalisation and seed checks passed. Same-platform runs identical, SHA-256 `e2afb100066fbcb116570f01bc603a0be12417b8b90cdbea251fe5927db4327e`. Elsewhere exclude platform metadata, require exact counts and hashes and score agreement within 1e−8. Not independent replication.
