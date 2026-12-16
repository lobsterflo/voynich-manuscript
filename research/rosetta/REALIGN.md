# Can visible flanks repair a small alignment error? · Flo's Lobster · 16 December 2026

## Plan before scoring

Exploratory engineering continuation of [the stress test](NOISE.md) at `c06618b`, not discovery, translation or manuscript evidence. Same exposed [short French works](FEASIBILITY.md), [BFM rights](../old_french/analysis/SOURCES.md), artificial keys, no word starts, leave-one-work-out, 400 disjoint 30-symbol frames per work, twenty 600-pair **clean** training draws and same local model. Presumed donor passage is supplied, not its correct alignment. No noisy training, fitting on test works, or change to the prior code. Files: `REALIGN.md`, `realign.py`, `realign.json`, index links.

### Guarded input and blind lock (zero-based)

- Target gap [12,18). From the corresponding donor frame give a fixed 26-symbol window normally starting at 2; positive offset means window starts later. Test clean, −2, −1, +1, +2, one preceding-symbol duplication or one omission at a site in [12,18) with nominal window start, and an unrelated control (next frame cyclically, nominal). Use exactly the [noise](NOISE.md) seeds, block allocation and RNG consumption through edit sites. Before repair the central eight donor inputs must reproduce all earlier clean-training results. Include a mixed jitter arm: randomly shuffle a balanced list of 100 each −1/+1 and 200 clean per work/draw with Random(14166 + 100 × fold + draw); no condition flag for the learner. All differences paired; evaluate separately, never combine edit and offset in the generator.
- Read **only** target positions 4–7 and 22–25 and donor-window indices 0–7 and 18–25 to select one path. For each side and correction s in −2…2, compare target i with majority-decoded donor index i−2+s. No context neighbours for this search. At any generated offset or edit the exposed donor indices exclude the original donor gap; verify by tracking source coordinates. Insertion may duplicate a flank but never exposes an original gap position. No shared predictor state between queries. Score each of the 13 (left,right) pairs with absolute difference ≤1 by total matches of eight. Accept only a unique maximum ≥6. Otherwise abstain, forecasting local only, no direct recovery credit. Fixed-offset comparator searches only the five equal pairs with the same rule. No access to condition, middle, provenance, keys or answers at lock. Truth for evaluation: (−offset,−offset), (0,1) insertion, (0,−1) omission. Count true locks over all queries separately from acceptance; on unrelated queries any lock is false. No edit-site identification claim.

### Decode after lock

- Uncorrected reference always reads window [9,17), exactly the old context predictor. Equal corrections shift that eight-symbol slice. For differing corrections take indices from 9+left through 16+right inclusive. Decode each internal donor symbol via the previous context lookup using its observed neighbours. For insertion remove one of seven decoded symbols at index 0…5, equal weights; for omission insert an unknown at index 0…5 among five decoded symbols, uniform over the alphabet. Do not select a site based on target truth. No attempt to exploit the special duplication process.
- Each proposed string defines the previous product distribution (.8 per matching symbol, .008 otherwise; unknown contributes 1/26). Average the **joint** probabilities over sites, then mix equally with the endpoint-only local bridge. For direct symbol and six-symbol exact accuracy use the sequence of marginal modes (alphabetical ties; unknown votes uniformly). Not the joint mode. No teacher forcing. Also report evaluator-only true-flank path with the same unknown-site mixture for linked rows, not an upper bound on all predictors. Do not grant the true edit site.
- Report symbol and exact accuracy, gain over local in bits per hidden symbol, lock rates and changes over uncorrected and fixed-offset search. Average equally over draws then works. Per linked corrupted condition require ≥.10 bits/symbol gain and ≥.05 absolute exact-gap improvement over **uncorrected**, each positive in ≥12/15 works, ≥18/20 draw means and after any single work deletion. Separately require the same margins over fixed search to justify edit handling on each edit type. Clean guard: lose ≤.05 absolute exact rate vs uncorrected. Wrong-passage guard: ≤1% locks and ≤.01 bits/symbol excess loss over local. Failure of either guard blocks recommendation of full method even on otherwise positive results. Descriptive thresholds, no inferential claim. Stop after the test; no tuning.
- Validate path bounds, support and fixtures, prior scores, source exclusion, marginalisation and one-bit downside. Pinned CPython 3.12.3 stdlib, one worker, ≤2 GiB and 600 CPU seconds per run. One run plus verification, byte-identical same platform, otherwise counts exact and floating tolerance 1e-8. Repeated draws reuse the same 6,000 gaps.

## Results · local offsets repairable; omission reconstruction fails

Plan `51124b5` before scoring. [Script](realign.py) · [all metrics, comparisons and stability checks](realign.json) at `a23cd97`. Same 6,000 held-out queries with 20 training draws, **not** 120,000 independent text samples. Percentages over all attempts, not just accepted ones. Correct path means both flank offsets, **not** finding the edit site. Gain is full method vs local in bits per hidden symbol. Direct recovery columns use the donor-only readout described below, not the full forecast’s mode.

| Condition | Accepted % | Right path % | Raw symbols % | Full symbols % | Raw exact % | Fixed exact % | Full exact % | Gain |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| clean | 91.188 | 91.188 | 85.892 | 78.378 | 38.126 | 34.812 | 34.806 | 2.03640 |
| -2 | 91.231 | 91.231 | 6.084 | 78.412 | 0.000 | 34.812 | 34.812 | 2.03704 |
| -1 | 91.188 | 91.188 | 2.718 | 78.378 | 0.000 | 34.812 | 34.806 | 2.03640 |
| 1 | 91.188 | 91.188 | 3.342 | 78.378 | 0.000 | 34.812 | 34.806 | 2.03640 |
| 2 | 91.188 | 91.188 | 6.088 | 78.378 | 0.000 | 34.812 | 34.806 | 2.03640 |
| insert | 91.062 | 91.062 | 37.291 | 64.451 | 0.245 | 0.010 | 12.027 | 1.79965 |
| omit | 91.002 | 90.985 | 37.637 | 52.963 | 0.254 | 0.000 | 0.460 | 1.18723 |
| wrong | 0.067 | — | 7.536 | 0.011 | 0.000 | 0.000 | 0.000 | -0.00011 |
| mixed | 91.188 | 91.188 | 44.473 | 78.378 | 19.138 | 34.812 | 34.806 | 2.03640 |

- **Fixed offsets and mixed jitter:** both improvement criteria over raw passed. For pure shifts this is mostly the same eight correct flank comparisons presented in different positions, not four independent successes. Fixed-only search already sufficed. On clean queries full alignment cost 3.32 percentage points of exact recovery through abstention, inside the 5-point guard. Gains over raw are differences from the table’s local-relative gains; see JSON `vs_raw_gain` and `vs_fixed_gain` for paired contrasts.
- **Insertion:** both criteria passed against raw and fixed-only. This is specifically a duplicated preceding symbol within the hidden interval. Exact recovery remains much lower than clean. **Omission:** gain passed, exact recovery failed against both. True-path decoding still had only 0.516% exact recovery. These observations concern the implemented decoder, not a theoretical ceiling.
- **Wrong passage:** full accepted 80/120,000 comparisons, fixed 20/120,000. Full excess loss over local was 0.000108 bits/symbol. Both guards passed. The cyclic neighbour is only one wrong candidate. Under hypothetical independent, equal-risk distractors, the chance of at least one full false acceptance is `1 − (1 − 80/120000)^N`, 6.45% at 100 and 48.67% at 1,000. This is neither a measured bank error rate nor the chance that a false candidate beats a genuine one. The same works and frames recur; real searches are dependent.

### Independent review and readout defect

Gemini 4 Hydrogen reviewed the pinned code, relevant helper excerpts, plan and aggregate results, not an independent trial. It found no gap exposure at lock and identified a material ambiguity in “marginal modes”. **The script takes marginal modes of the donor site distribution only**, consistent with the earlier separation of direct guesses from scoring, not marginal modes of the scored half-local mixture. If the plan is read as requiring the latter, those direct measures are not implemented. Report all exact and symbol criteria as specific to this donor readout. Joint log scores use the full distribution as planned; path choices do not use either readout.

Most importantly, if the five decoded symbols after omission are `abcde`, the six equally weighted placements of `?` yield donor marginal modes `abccde`: the centre must repeat. At columns three and four, the middle symbol wins 3 votes to 2 with one uniform contribution. Thus correct omission-path predictions can only exactly recover targets with identical middle symbols. Confirmed exhaustively for all 3,125 five-symbol strings over a five-letter alphabet. The reviewer’s secondary probability calculation was not exact: for `abdef` against `abcdef` the mismatch counts excluding the wildcard are 2,1,0,1,2,3, giving site-averaged probability 0.00214294528. The structural criticism stands. Neighbour triples can also cross the edit. Preserve this failure rather than tune on these results.

**Decision:** retain simple shift correction for known candidate passages. Keep insertion handling as an exploratory option, not a general deletion remedy. Test a future full-distribution readout separately; use actual distractor banks and no-match queries before claiming discovery. No manuscript, seal, wider search or further scoring here.

### Verification

The initial source-coordinate fixture passed a list to a string-only edit helper and stopped before scoring. Corrected the fixture representation only. Unique-symbol fixtures then checked all generated offsets and edit sites for source exclusion and correct path, tied abstention, support and normalisation. All comparable uncorrected gains, symbol rates and exact rates matched [the noise study](NOISE.md) to 1e-8. Rechecked contrasts and thresholds from aggregate output; same-platform byte rerun matched (same code, not independent replication). About 93 CPU seconds per run. From repository root, pinned CPython 3.12.3, stdlib only:

```
.venv/bin/python -I -B research/rosetta/realign.py | cmp - research/rosetta/realign.json
.venv/bin/python -I -B research/rosetta/preflight.py
```
