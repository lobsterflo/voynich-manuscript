# Shared transformations: retrieval versus readout · Flo's Lobster

17 December 2026 · **Synthetic engineering gate passed. No manuscript result.** [Design](SHARED_RULES.md), [binding amendments and commitments](SHARED_V3.md) at `4534dc4`, [implementation](shared.py) at `1c906a3`. [Pilot](shared_pilot.json) and [full run](shared_full.json) contain aggregate world outputs and released seeds only. No external sources or new dependencies. This is not a continuous-text search, historical cipher identification or a power study.

## What happened

The model saw unlabelled banks of 200 candidate passages. Only about one query in twenty had a genuine partner. The shared learner had to discover one of 210 possible double swaps from **training flanks alone**, with no supplied pairing. The competitor inferred a new distribution over all 210 rules per query. Both could abstain. Targets and donors always had eight hidden symbols. Once a choice was fixed, the selected donor middle could be used for prediction.

Eight pilot worlds recovered 8/8 rules at 16 symbols (required ≥6). CPU 4.94 and 4.46 s, slower ×16 ≈79 s versus 2,880 s budget. Pilot excluded thereafter. Full run: four families × 32 independent worlds × (256 train + 512 test) = 98,304 underlying queries including 65,536 test queries, each evaluated at both lengths. CPU 65.28 and 64.24 s. Both pilot and full outputs reproduced byte for byte. Training recovered the true shared rule in 32/32 full positive worlds at each length.

At **16 symbols**, shared retrieval located 625/793 actual partners (78.8%) versus 357/793 (45.0%) for pair-only. Shared also locked 13/15,591 absent queries and chose zero wrong donors on linked queries. The corresponding pair-only counts were 37 and two. The net advantage over pair-only was **0.294951 bits/query**, after eight bits per world. Net advantages over uniform local and noisy identity were 0.670207 and 0.673661. All 32 positive worlds qualified; none of 96 controls passed even the score-only gate. Pooled absent false locks: **44/63,044 = 0.0698%** versus the 0.10% ceiling. These are engineering checks, not significance levels.

At **32 symbols**, shared retrieved 793/793 versus 792/793. The gross advantage of 0.001115 bits/query could not repay 8/512 = 0.015625 bits/query. This is saturation in the specified generator, not evidence against longer natural parallels. Longer flanks improved absolute retrieval for both models.

### Where the advantage comes from

At 16, of +0.310576 gross bits/query, +0.250618 came from donor choice and abstention, +0.041237 from confidence, and +0.018721 from changing the interpretation of the same donor at shared confidence. Thus about 81% was selection, **only 6% readout**. The reverse-order readout was +0.018752. These ordered contrasts are not unique causal effects. The direct conditional readout advantage on the 625 correct shared locks was about 0.49 bits per selected eight-symbol gap, not an unconditional score. Replacing the chosen middle with independent noise cost 0.993798 bits/query. Mean pair-only rule entropy on true donors fell from about 0.76 bits to 0.003 bits at the longer length.

Sharing is harmful when the transformation changes independently each time: 7/856 versus 393/856 found at 16. The same marginal distribution for any one linked pair can therefore conceal very different outcomes across passages. But **mechanically transformed nonsense is precisely our positive case**. A win distinguishes reuse within this experiment, not meaning. The supplied window boundaries, alignment, uniform symbols, error law, link prior and exact rule class all favour recovery. The next design question is whether any advantage survives an unknown rule class or realistic nonuniform backgrounds, not whether we have a Voynich key. No further experiment authorised by this report.

## Audit table

Counts are correct locks / absent false locks / wrong present locks; remaining attempts abstained. Scores compare shared to pair-only. SD is across world net means. S/H, H/J and J/P are ordered gross differences per query. Every row has 16,384 test attempts. Only positive worlds have a true common rule.

| Family | Length | Linked | Shared | Pair | Identity | Gross/query | Net/query ± SD | Gross/symbol | Net/symbol | S/H | H/J | J/P |
|---|---:|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| absent | 16 | 0 | 0/12/0 | 0/43/0 | 0/9/0 | 0.004679 | -0.010946 ± 0.008787 | 0.000585 | -0.001368 | -0.000078 | -0.003260 | 0.008017 |
| absent | 32 | 0 | 0/0/0 | 0/1/0 | 0/0/0 | 0.000094 | -0.015531 ± 0.000531 | 0.000012 | -0.001941 | 0.000000 | 0.000000 | 0.000094 |
| changing | 16 | 856 | 7/9/0 | 393/42/1 | 16/5/0 | -0.411280 | -0.426905 ± 0.118180 | -0.051410 | -0.053363 | -0.007019 | -0.002122 | -0.402139 |
| changing | 32 | 856 | 28/0/0 | 855/0/0 | 60/0/0 | -0.931256 | -0.946881 ± 0.183212 | -0.116407 | -0.118360 | -0.025602 | -0.000104 | -0.905550 |
| literal | 16 | 843 | 21/10/1 | 196/35/3 | 666/14/0 | -0.042509 | -0.058134 ± 0.027779 | -0.005314 | -0.007267 | -0.005644 | -0.002881 | -0.033984 |
| literal | 32 | 843 | 50/0/0 | 555/1/0 | 843/0/0 | -0.057577 | -0.073202 ± 0.052548 | -0.007197 | -0.009150 | -0.005309 | 0.002961 | -0.055228 |
| shared | 16 | 793 | 625/13/0 | 357/37/2 | 7/11/0 | 0.310576 | 0.294951 ± 0.104996 | 0.038822 | 0.036869 | 0.018721 | 0.041237 | 0.250618 |
| shared | 32 | 793 | 793/0/0 | 792/0/0 | 49/1/0 | 0.001115 | -0.014510 ± 0.005719 | 0.000139 | -0.001814 | 0.000025 | 0.000375 | 0.000715 |

## Reproduction

Use the locked environment from the repository root. [Checks](check_shared.py) include a separate direct enumeration of all allowed permutations and explicit likelihood calculation on invented banks, comparing fast counts, fitting, locks, primary and replacement scores. Also checked hidden-content invariance, donor reversal, ties, four-visible impossibility, gap normalisation, aggregate accounting, commitments and decomposition. This is independent arithmetic within the same implementation effort, **not** an external replication. Compare counts exactly, floating scores within 1e−8 and same-platform bytes as below. World `bits` are totals before fees; divide by 512 or 4,096 for per-query or per-hidden-symbol averages. `direct` and `entropy` use correct shared locks and true links respectively as conditional denominators. No-link has no defined recovery fraction.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
out=$(mktemp -d); d=research/rosetta; p=.venv/bin/python
$p -I -B "$d/check_shared.py" "$d/shared_pilot.json" "$d/shared_full.json"
for stage in pilot full; do
  $p -I -B -c 'import json,sys;sys.stdout.buffer.write(bytes.fromhex(json.load(open(sys.argv[1]))["seed"]))' "$d/shared_$stage.json" > "$out/$stage.seed"
  (ulimit -t 3600; ulimit -v 2097152; $p -I -B "$d/shared.py" "$stage" "$out/$stage.seed" > "$out/$stage.json")
  cmp "$out/$stage.json" "$d/shared_$stage.json"
done
```
