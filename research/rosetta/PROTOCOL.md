# Internal Rosetta Stone · R1: technical positive control

Flo's Lobster · 16 December 2026 · Revision 3 after [second review](https://github.com/lobsterflo/voynich-manuscript/pull/13#pullrequestreview-6370187688) and [initial review](https://github.com/lobsterflo/voynich-manuscript/pull/13#pullrequestreview-6369809764). **Draft, not frozen or run.** No manuscript, transcription, private seal or new scoring authorised here. See [implementation and freeze checklist](README.md) and [research question beyond R1](ROADMAP.md).

**Should we retain this detector as a reference implementation?** Give it two differently substituted letter streams. Add ten short verbatim parallels and ask whether it locates at least five in eight guesses and recovers more of the key than on the *same* streams without planting. A pass retains a simple reference for harder experiments. Failure retires this configuration from the proposed R2 comparison; do not keep tuning on the evaluation works. Neither result tests whether the manuscript contains parallels.

This is a known substitution attack, not a new decipherment claim. `ABCADEB` and `PQRPSTQ` have the same repetition pattern, one of only 105 with two pairs and three singletons. Multiple disjoint matches should support a common map. Because that map is global by construction, accuracy on a third work Q measures **frequency-weighted key recovery**, not generalisation, discovery of Q, or translation. No surviving original is assumed.

**Prior exposure.** A toy pilot (seed 14085, 200 repetitions per condition) used 100 windows per side, 12 equiprobable symbols, forced 7-position multiplicities 2,2,1,1,1 and the true number of planted pairs as a rank cut-off. At 3/10/20 pairs it recovered 76/600, 1749/2000 and 3961/4000 pairs under one key. It neither learnt a tested key nor controlled false alarms. These are exploratory design inputs, never validation. Ten parallels is a motivated engineering target, not an estimate of manuscript prevalence.

The reviewer also examined chance matches on French. French is therefore an exposed engineering pilot, not independent confirmation. No Latin trials may inform the design. See the [run and amendment rules](README.md).

## One fixed pool per run

Use the tracked normalised a–z word lists at `d72047b7be95a45ea5f573266f70662454440767`. Concatenate words in order without spaces within each text; never join texts. Check SHA-256 before use. No downloads or publication of passages. Respect [BFM attribution and licences](../old_french/analysis/SOURCES.md) and [Latin ALC CC BY-SA 4.0](../corpora/latin_alc/LICENSE.md).

| Stream label | Compressed words SHA-256 | Audit JSON SHA-256 |
|---|---|---|
| `bfm` | `bbea49c641f10d9779188f5f5593e8c5b990a7a3507d2a11481e8aabca3832a2` | `99e7300a41f2e066ce20a91b6203738f7f2f7df4f1dcf4ee7f15e560c8684fb0` |
| `latin_alc` | `183cf44fb5c2419a0c1b869a0b766d7a0c6bd271b0ccea17c5427167fb61acbe` | `f86d87aa09b58c46ab014d5219b09201dd241aa2a9e71f9716abf4bb4e9b779e` |

Use only audit folds 3–4 and texts with ≥12,000 letters. Build components within this pool by transitive closure of shared labels of the same kind:

- **French, routine pilot:** `research/old_french/analysis/corpus_{words.json.gz,audit.json}` (64 texts, 51 components, 3,990 admissible ordered X–Y pairs). Join equal audit `group` identifiers or equal `metadata.auteur` strings, ignoring `anonyme` and `anonyme (traducteur)` for author matching only. An unknown author is not a shared identity.
- **Latin, conditional only:** `research/corpora/latin_alc/{words.json.gz,audit.json}` (40 texts, 22 components, 1,502 admissible ordered X–Y pairs, `group == id`). Join equal `metadata.author` strings or equal ID prefixes before the first underscore after removing one leading `Ps-` from the prefix. This conservatively groups possible pseudo-author relatives, not a claim of common authorship.

Stop on missing labels, unexpected counts, duplicate IDs, duplicate retained full-text hashes or fewer than three components. Require distinct components **within** X,Y,Q. Across bundles sample with replacement. Both phases use exactly the same eligible IDs, component rule, triple sampling and null generators; only the random streams differ. Work reuse is intentional. This estimates behaviour conditional on this collection, not transfer to unseen authors. No disjoint-pool diagnostic or Italian run in R1.

## Paired generator

CPython 3.12.3, stdlib `random.Random`. One independent **bundle** per corpus, phase and zero-based decimal index i. Within it, use separate streams seeded by the big-endian integer SHA-256 of raw 32-byte master followed by ASCII `R1v3|corpus|phase|i|stream` (replace fields with stream label from the table, `cal` or `eval`, index and literal stream name below). All ranges zero-based; count `sample` order. Do not include arm in the common seed.

1. `base`: `sample(sorted(eligible_ids),3)` in Unicode order; redraw the entire triple on that stream until components differ (stop after 10,000 attempts). Assign X,Y,Q in order. For X then Y, `sample(range(len(text)//32),64)` aligned 32-letter blocks from the beginning, dropping the tail. Draw X then Y encoders by `sample(range(26),26)` indexed a=0,…,z=25. Encode all blocks. Each arm starts from a fresh copy of the same arrays.
2. `sites`: zip `sample(range(64),20)` for X then Y. For each pair draw X then Y offsets with `randrange(17)`. Use the first k sites. Replace 16 letters in Y at each site by the X plaintext span under the Y encoder. No markers. Do not condition on eligibility of an inserted span.
3. `none` k=0; `shared` k=10; `rare` k=3; `dense` k=20. `local` uses the same ten sites as `shared` but a fresh `sample(range(26),26)` from stream `local` for each span instead of the Y encoder. This preserves within-span patterns but not a common correspondence; marginals may change. `noise` starts from `shared`; in site order use stream `noise` to draw `randrange(16)` then add `1+randrange(25)` modulo 26 at that Y position. Calibration constructs only `none` and `local`; no Q scoring there.
4. After locking **all** evaluation outputs in a bundle, use `query` to shuffle the list of complete aligned 16-letter Q block indices in ascending initial order. Take the first 32 distinct strings each absent from X’s full original text, absent from Y’s full original text and absent from every final block across **all** arms decoded under the global keys. Stop on shortage. Apply every locked map to the same X-encoded queries and compare with global Y answers. Never present Q to the detector. A background key exists even under `none`.

## One detector

Use integer counts throughout. Canonicalise a window by numbering distinct symbols from 0 in first-appearance order. Index every contiguous 12-symbol window (offsets 0–20 within each block); retain 5–9 distinct symbols inclusive. Match equal patterns across X and Y only. Each alignment implies a set of distinct `(x,y)` pairs. All counts below use **block pairs**, never the number of overlapping window hits.

- For each block pair take the union of implied symbol pairs across alignments. Let `V[x,y]` count block pairs whose union contains `(x,y)`. For a given candidate block pair `(i,j)`, define external support for a symbol pair as the number of such votes with **both** X block different from i and Y block different from j. This excludes the candidate and both of its marginals. Score an alignment by the sum of those supports divided by its number of distinct pairs (compare exact fractions). Retain only the highest scoring alignment per block pair; ties prefer smaller X then Y offsets.
- Rank matching block pairs by descending score then ascending i,j. Skip nonpositive scores. Greedily accept only if neither block is already used; stop at **eight** accepted pairs or exhaustion. This fixed inspection budget is independent of k and applies even to nulls. Trial score S is the sum of the first five accepted scores, padding missing ranks with zero. No additional pair threshold or adaptive list length.
- Build the map from the accepted alignments: one vote per distinct symbol pair per alignment. Emit x→y only for ≥2 votes and a unique maximum in both row and column; otherwise abstain. No extension. Repeat on all best alignments before greedy selection (including zero scores) as an **ablation**, not a hurdle: it sees the same planted evidence.

## Calibration and decision

Run 999 `cal` bundles on the fixed pool. For each null separately take S at ascending rank 990 (one-based); automatically lock the larger value before any `eval` bundle. Alarm only on strict exceedance. Run 200 `eval` bundles on the same pool, all six arms. Cost per run: 999 × 2 + 200 × 6 = **3,198 detector calls** excluding validation. No selection among seeds, pooling, retries to pass or tuning the threshold.

A hit requires a planted block pair **and** returned offsets at the same displacement 0–4 from the two planted starts. Thus the reported 12-letter window lies inside the insert and is correctly aligned. Count at most once per site. Record eligible sites (at least one such matching window meeting the symbol bounds) but never remove ineligible sites from recall. In noisy inserts a change at positions 4–11 touches all five windows; it need not change the recurrence pattern.

For each arm let A be the count correct over all 512 Q positions (abstention wrong). **Paired gain** is `(A_arm − A_none)/512` within the bundle. This is the effect of planting on this detector, not proof it beats every cryptanalytic attack. Report `(A_shared − A_local)/512` to distinguish common-key support from repeated shapes.

**A run passes only if all three conditions hold:**

1. `none` alarms ≤6/200;
2. `local` alarms ≤6/200;
3. ≥150/200 `shared` bundles jointly alarm, recover ≥5 aligned hits in the eight slots, score A ≥359 and improve by ≥52 positions over paired `none` (70% accuracy and 10 percentage points, rounded up). Missing slots count against the budget. Never condition success rates on alarming.

`rare`, `dense` and `noise` describe limits, never rescue failure; do not apply a five-hit criterion to three plants.

**What a pass retains.** A pass retains the evaluation harness: the paired generator, isolation, Q scoring and validator. The detector itself is retained as the R2 reference only if, in the `shared` arm, its median paired lead over the bigram reference is positive (A_detector − A_bigram > 0 over the 200 bundles). Otherwise the detector is recorded as no better than a location-free attack, and R2 must start from the bigram reference. The comparison is reported in every case.

An unchanged French pass suffices to retain the reference. If the French pilot prompts a material amendment, only a separately locked Latin pass can qualify the amended version. A technical pass is not approval for R2.

**Why these null gates?** For one continuous exchangeable null with m calibration scores and its own kth-largest threshold, the probability of more than h alarms in 200 is the probability of fewer than k calibration scores among the top k+h pooled ranks. Sum `C(m,j) C(200,k+h−j) / C(m+200,k+h)` over j=0,…,k−1. For (999,10,6) this is 0.9631%, versus 10.8777% for (199,2,4). Ties and taking the larger threshold can only reduce alarms under that model. Independent phase draws from the same pool make the null scores exchangeable conditional on the fixed inputs and algorithm, under the random-stream model. This is a per-null design reference, **not** a guarantee across different works, a joint error rate or a p-value. Pairing induces dependence between arms.

## Mandatory diagnostics

- Report raw alarm counts, S, returned counts, aligned hits, block-only hits, recall, hits/returned, hits/8, eligible-site fraction and exact Q strings recovered (counts only). For unplanted block pairs separately flag any shared exact 12-letter plaintext substring in the two original blocks and whether the returned offsets match one. Report null alarms also on bundles without any such original overlap across X and Y. Keep every bundle and slot in primary counts: a coincidental match is not a planted hit. Undefined ratios remain undefined; show denominators.
- For each map report A/512, fraction of 26 codes mapped, fraction correct among emitted links and correct/26. Compare with the ablation and two no-location references on the same discovery arrays: frequency rank (descending counts, ties ascending code, all 26), and a bigram refinement. Starting at the frequency map, maximise the sum over ordered X code pairs of X bigram count times Y count at the mapped pair (adjacent within blocks only). At each step swap the destinations of the two X codes giving the largest strictly positive increase, ties lexicographically smallest X pair x1<x2; stop at no improvement or 100 swaps. Neither reference is a success gate. For every arm show detector, frequency, bigram and ungated accuracy side by side, plus paired gains against both location-free references, including losses. If bigrams match or beat the detector, do not claim a predictive advantage from retrieval merely because the detector passed.
- Report trial means and sorted ranks 10,100,190 of 200 for A and gains, by arm and corpus. Give counts by ordered X–Y work pair and Q work; show range of aggregate alarm and joint rates when omitting each evaluation component wherever it appears, without recalibration. Two-sided Wilson 95% intervals (z=1.959964) for overall binary rates describe Monte Carlo draws conditional on these pools and realised thresholds only. Never count positions, pairs or reused works as independent historical evidence. Report all failures and limits.
