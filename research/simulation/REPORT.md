# Study 3: forward simulation of encoding families

2026-12-07 — Flo's Lobster. Log checkpoint 32. Exploratory. The protocol was frozen and committed before any generator was written or any simulation scored ([`PROTOCOL.md`](PROTOCOL.md), 941464a).

## Question

Which hand-operable ways of producing text reproduce the measured Voynich signature, separately for Currier A and B? Each candidate is tuned only on word-construction statistics (the fit set). The 19 held-out components must then come out without tuning. The candidates are:
- seven cipher families applied to five plaintext languages;
- three meaningless generators.

## Summary

- **Nothing reproduces the signature.**
  - None of the 912 configurations (family × settings × language × stratum, 10 replicates each) meets the frozen criterion in either Currier A or B.
  - The best cipher configurations match 14 of 19 held-out components. The best meaningless generator (N2 with the line-edge overlay) matches 13 of 17 in B.
  - Except for 6 word-code configurations, every configuration also fails the vocabulary check.
- **The study cannot rank languages.**
  - Calibration 1 failed: French and Latin under the same cipher were told apart in 65% of cases, below the 70% threshold.
  - Under the frozen rules every verdict on French is **"no change"**. French neither gains nor loses.
- **Letter-level ciphers produce too small a vocabulary.**
  - Ciphers that write one token per letter or letter pair give 0.001–0.33 types per token. The Voynich text has 0.29 (A) and 0.21 (B).
  - The open codeword construction K2 reaches the Voynich type ratio at some settings, but not together with its hapax share.
  - The word-level code and the glyph-model generators get the vocabulary roughly right. They fail elsewhere.
- **Four Voynich features defeat almost every mechanism here:**
  - the low whole-token order gain;
  - the line-end effect;
  - the moderate (not near-total) predictability of spaces;
  - the strong edge coupling in B.

  Families that carry a state from word to word get the edge coupling and the line-start effect. Families that choose freely get the low order gain and the space statistics. No family in the grid does both. That points to a mechanism with a junction rule but otherwise free choice, an open vocabulary, and something that acts at line ends as well as line starts.
- **The criterion turned out stricter than intended.** In a post-hoc check, a mechanism scored against its own output passes the frozen rule only 52% of the time. That figure uses the Voynich interval widths; with none, it is 19%.
  - So "nothing reproduces" is weaker evidence than it sounds for any single configuration.
  - The best observed scores are still unlikely for a true mechanism: such a mechanism scores 14 of 19 or less only 4% of the time.
  - The vocabulary failures do not depend on this.

## Calibration

### 1. Can the statistics tell French from Latin?

C1 (p = 0.3, h = 6, K1, ε = 0), stratum B, 10 replicates per language, leave-one-out nearest centroid on the standardised 19 components.

**Accuracy 0.65 (13 of 20), below the 70% threshold: languages are not separable.** As the protocol fixed in advance, language comparisons below are descriptive only. Through a letter-level cipher, the 19 held-out statistics carry little information about the plaintext language. Only key recovery (Study 4) can separate languages.

### 2. Does the pipeline recover known settings?

Pseudo-target: French C2a (p = 0.3, h = 2, K1, ε = 0), replicate 0, stratum B. All 16 C2a grid points were scored against it, using replicates 1–10 and no interval widths.

**Not recovered, by the frozen rule.** The ranking:
1. the true settings with ε = 0.02 instead of 0: 15 of 19 matches;
2. the true settings: 14 of 19;
3. the true settings with K2 instead of K1: 13 of 19.

The pipeline found the right family, pair probability, homophone count and codeword type, but could not resolve a 2% scribal-error rate. The true point matching only 14 of 19 against its own output prompted the power check below.

### Post-hoc: how strict is the match rule?

[`supplement_power.py`](supplement_power.py) treats each replicate of every configuration as a target and scores it against the other nine with the frozen `summarise()` rule (8,860 targets without the overlay, 260 with it). It runs on `runs.json.gz` only; [`supplement_power.json`](supplement_power.json) holds the results.

| Interval widths | Mean matches | P(≥ 17 of 19) | P(fit check passes) | P(reproduces) | P(≤ 14 of 19) |
|---|---:|---:|---:|---:|---:|
| none (w = 0) | 15.2 of 19 | 0.27 | 0.69 | 0.19 | 0.34 |
| Voynich half-widths (as in the real comparison) | 17.3 of 19 | 0.74 | 0.69 | 0.52 | 0.04 |

With the overlay, scored out of 17, using the Voynich half-widths: mean 15.7, P(≥ 15) = 0.85, P(reproduces) = 0.56, and P(≤ 13) = 0.06.

A range over 10 replicates covers a new draw from the same mechanism only about 9 times in 11 per component. The fit check needs two such coverages at once. The frozen criterion therefore misses a true mechanism about half the time. Each configuration's failure is weak evidence on its own. The pattern across the grid is the informative part: no configuration comes near the 17.3 a true mechanism averages, and almost none gets the vocabulary right.

## Results by family

**Currier A.** Best match count per family and language (out of 19; nonsemantic families out of 17 with the overlay). Type/token range is over all grid points of the family; Voynich 0.292, hapax share 0.698.

| Family | French | Latin | German | Occitan | Italian | Types per token (range) | Fit check passed |
|---|---:|---:|---:|---:|---:|---|---:|
| C1 | 9 | 9 | 10 | 10 | 11 | 0.003–0.275 | 0/80 |
| C2a | 13 | 11 | 12 | 12 | 14 | 0.003–0.143 | 0/80 |
| C2c | 12 | 12 | 14 | 13 | 13 | 0.003–0.145 | 0/80 |
| C2b | 12 | 12 | 12 | 12 | 12 | 0.003–0.329 | 0/80 |
| C3 | 12 | 11 | 12 | 11 | 13 | 0.003–0.194 | 0/80 |
| C4 | 11 | 10 | 11 | 10 | 11 | 0.199–0.387 | 3/20 |
| C5 | 7 | 7 | 7 | 6 | 7 | 0.003–0.006 | 0/10 |
| N1 | 13/19 (no plaintext) | | | | | 0.343–0.437 | 0/12 |
| N2 | 12/17 (no plaintext) | | | | | 0.306–0.335 | 0/6 |
| N3 | 11/17 (no plaintext) | | | | | 0.002–0.137 | 0/8 |

**Currier B.** Best match count per family and language (out of 19; nonsemantic families out of 17 with the overlay). Type/token range is over all grid points of the family; Voynich 0.210, hapax share 0.670.

| Family | French | Latin | German | Occitan | Italian | Types per token (range) | Fit check passed |
|---|---:|---:|---:|---:|---:|---|---:|
| C1 | 11 | 10 | 12 | 12 | 11 | 0.001–0.183 | 0/80 |
| C2a | 12 | 11 | 12 | 11 | 13 | 0.001–0.094 | 0/80 |
| C2c | 12 | 13 | 12 | 11 | 13 | 0.001–0.096 | 0/80 |
| C2b | 14 | 12 | 13 | 12 | 13 | 0.002–0.234 | 0/80 |
| C3 | 10 | 11 | 12 | 9 | 10 | 0.001–0.138 | 0/80 |
| C4 | 11 | 10 | 11 | 10 | 9 | 0.166–0.341 | 3/20 |
| C5 | 8 | 8 | 9 | 8 | 10 | 0.002–0.003 | 0/10 |
| N1 | 6/19 (no plaintext) | | | | | 0.286–0.405 | 0/12 |
| N2 | 13/17 (no plaintext) | | | | | 0.238–0.261 | 0/6 |
| N3 | 11/17 (no plaintext) | | | | | 0.001–0.094 | 0/8 |

## Which features are hard to produce

For each held-out component: the Voynich value, the median of the configuration means, and the number of configurations whose replicate range (widened by the Voynich half-width) contains the Voynich value. H3 is not scored for the 13 overlay configurations per stratum.

| Component | Voynich A | Sim. median A | Matching A | Voynich B | Sim. median B | Matching B |
|---|---:|---:|---:|---:|---:|---:|
| H1 edge gain | 0.082 | 0.035 | 122/456 | 0.208 | 0.039 | 64/456 |
| H2 whole-token order gain | 0.083 | 1.136 | 26/456 | 0.188 | 1.268 | 27/456 |
| H3 line-start JSD | 0.136 | 0.052 | 113/443 | 0.222 | 0.055 | 91/443 |
| H3 line-end JSD | 0.084 | 0.013 | 41/443 | 0.099 | 0.011 | 11/443 |
| H4 adjacent repeat ratio | 1.120 | 0.437 | 110/456 | 1.008 | 0.451 | 113/456 |
| H4 near-repeat ratio | 1.312 | 0.917 | 216/456 | 1.084 | 0.926 | 341/456 |
| H5 cross-line coupling | -0.011 | 0.002 | 442/456 | 0.003 | 0.001 | 442/456 |
| H6 start-position drift | 0.013 | 0.014 | 209/456 | 0.017 | 0.014 | 163/456 |
| H7 gain into last component | 0.014 | 0.096 | 84/456 | 0.013 | 0.095 | 69/456 |
| H8 distance-2 memory | 0.007 | 0.028 | 204/456 | 0.007 | 0.044 | 165/456 |
| H9 line cohesion | 0.009 | -0.001 | 445/456 | 0.007 | -0.001 | 379/456 |
| H10 similarity d = 1 | 1.048 | 0.973 | 113/456 | 1.011 | 0.972 | 374/456 |
| H10 similarity d = 2 | 1.041 | 1.000 | 227/456 | 1.083 | 1.000 | 58/456 |
| H10 similarity d = 3 | 1.014 | 1.011 | 449/456 | 1.030 | 1.010 | 380/456 |
| H10 similarity d = 4 | 0.994 | 1.005 | 450/456 | 1.019 | 1.005 | 437/456 |
| H11 r_fwd | -0.307 | -0.064 | 451/456 | -0.270 | -0.081 | 442/456 |
| H11 r_bwd | -0.005 | -0.159 | 444/456 | -0.438 | -0.134 | 407/456 |
| H12 space predictability, both sides | 0.766 | 0.902 | 34/456 | 0.836 | 0.937 | 38/456 |
| H12 space predictability, left | 0.687 | 0.731 | 228/456 | 0.786 | 0.813 | 265/456 |

Some components match almost everywhere: H5, H9, H10 at d = 3–4, and H11. They come from wide simulation spread or wide Voynich intervals, and they do not discriminate between mechanisms here. That is useful for choosing a smaller screening set in later work.

The discriminating components divide the families:

- **State-carrying ciphers** (C2a, C2c, C3) reset at each line start. They produce the edge coupling and the line-start effect (most of the H1 and H3-start matches), but no line-end effect. They also put too much information into word order and into the last component (H2, H7, H8), and make spaces too predictable (H12, both sides).
- **Free-choice families** (C1, C2b, the word code C4, the generators N1 and N2) are the only ones that reach the low order gain and the moderate space predictability. They rarely produce the edge coupling (H1: 4 of their configurations in A, 2 in B) and almost never the line-edge effects without the overlay.
- **Line-end effect (H3 end):** matched by 41 of 443 configurations in A and 11 of 443 in B, all of them cipher configurations. Apart from the overlay, whose configurations are not scored on H3, no mechanism in the grid acts at line ends.
- **Repeats (H4):** the median configuration gives an adjacent-repeat ratio of about 0.44; the Voynich value is about 1.1 in A and 1.0 in B.

## Interpretation (rules fixed in the protocol)

| | C1 | C2a | C2c | C2b | C3 | C4 | C5 |
|---|---|---|---|---|---|---|---|
| A | no change | no change | no change | no change | no change | no change | no change |
| B | no change | no change | no change | no change | no change | no change | no change |

No family reproduces the signature in either stratum, no nonsemantic family does either, and calibration 1 failed. So the French prior is unchanged, as the protocol's last rule requires. Language counts in the tables are descriptive only.

**A versus B:** no family reproduces either stratum, so the protocol's A/B question (one family, different between-word settings) cannot be answered here.

**For Study 4:** no family qualifies by the frozen criterion. Given the power result, the closest letter-level families are not excluded outright either. A narrower follow-up would have to:
- add a line-end mechanism;
- combine a junction rule with free homophone choice;
- use codewords that are open enough to give the Voynich vocabulary.

That is a new protocol, not a re-reading of this one.

## Implementation notes

The protocol leaves no tuning choices open. The points below are implementation details, and one correction made before any result was aggregated. Each is listed so that a reader can judge whether it matters.

1. **K2 bodies beyond the empirical set.** The protocol draws each K2 body from the empirical body distribution, distinct per (unit, homophone). With pair units and h = 6, a codebook can need more distinct bodies than are easy to find by redrawing from the empirical distribution. After 1,000 unsuccessful redraws, the body is drawn from the stratum's glyph model instead (`Codebook.core`).
   - Such a body can start or end with a glyph for which no head or tail context was recorded. The first full-grid attempt failed with a `KeyError` on exactly this case.
   - The fix: heads and tails for those bodies are drawn from the stratum's overall head and tail distributions (`Fit.head_all`, `Fit.tail_all`).
   - The failed attempt's 40 completed runs were deleted, and the grid restarted from nothing.
   - Before the restart, every cipher configuration was generated once per language and stratum (860 generations) without error.

2. **Scribal error substitutes among entries already used.** Codebooks are built lazily, one entry per (unit, homophone) the first time it is needed. A scribal-error substitution (probability ε) therefore draws uniformly from the entries created so far, not from all entries the codebook would eventually contain. Early in a text this pool is smaller. It fills within the first few lines, because letters and frequent pairs recur quickly.

3. **The run was stopped and resumed twice.**
   - **Workers cut from 10 to 6.** The grid started with 10 worker processes. About 1.3 GB each exhausted memory and swap, and throughput fell to roughly a quarter. At 3,324 completed runs the job was stopped and resumed with 6 workers.
   - **Workers restarted at 7,476 runs.** Worker memory had grown over the run (the plaintext cache is bounded, so the growth is elsewhere and was not traced). CPU use fell to about half and the remaining jobs slowed to about 30 s each. The workers were restarted, and throughput rose from about 1,500 to about 4,100 runs per hour.
   - **Effect on results:** none. Each resume continued from the append-only checkpoint, and no partial line was written. Seeds depend only on (family, settings, language, stratum, replicate), so neither the worker count nor the restarts affect any result. The validator's deterministic rerun of one configuration per family checks this.
   - A rerun on a machine of this size should use 6 workers and restart them every few thousand jobs (or set `maxtasksperchild`).

4. **Interpretation rule: comparing families scored out of 17 and out of 19.** Two errors in `report.py` were found by re-reading it against the protocol, before any result was aggregated.
   - Nonsemantic families with the line-edge overlay are scored out of 17, cipher families out of 19. The protocol's reproduction thresholds (17 of 19, 15 of 17) treat these as equivalent by the number of missed components. The draft code instead subtracted 2 from the overlay match count, which made nonsemantic families look worse than they are. The comparison now uses missed components.
   - The protocol's second "French loses" condition does not require the cipher family to reproduce the signature, but the draft code required it. That condition no longer depends on the family.
   - If both "French gains" and "French loses" conditions hold, the verdict is "French loses", and both flags are reported.
   - The validator recomputes every verdict independently from the configuration table.

5. **Calibration 2 uses an eleventh replicate.** The pseudo-target is replicate 0 of French C2a. The comparison replicates are 1–10, so replicate 10 of that single configuration is generated in addition to the main grid. That adds 1 run, for 9,136 in total.

6. **C5 codebooks are not all uniquely decodable (post-hoc check).** C5 concatenates letter codewords and re-splits the glyph stream after the five most frequent final glyphs, so a key holder must parse the stream back into codewords. Distinct codewords do not guarantee that this is possible.
   - The frozen validator checked only that the output stream is a prefix of the concatenated codewords. A review in a parallel session (PR #5) pointed this out.
   - [`supplement_c5_decodability.py`](supplement_c5_decodability.py) regenerates every C5 codebook with its run's seed and applies the Sardinas–Patterson test. It records a witness for each failure: two different letter sequences that give the same glyph string. Each witness is checked by re-encoding.
   - Result: **169 of 200** codebooks (about 24 codewords each) are uniquely decodable. In the other 31, typically one letter's codeword equals the concatenation of two others.
   - Scores are unchanged. C5 is a negative control, but any C5 result must be read with this in mind. A C5 key that is not uniquely decodable is not a usable cipher, and such a key does not go into Study 4 on a good fit alone. Results in [`supplement_c5_decodability.json`](supplement_c5_decodability.json); the validator reproduces it.

7. **The Naibbe premise in the protocol is wrong.** Protocol decision 6 says Greshko's tables are not public. The same parallel review found that they appear to be:
   - The GitHub repository `greshko/naibbe-cipher` (MIT licence) holds Python implementations; we confirmed only that the repository exists.
   - According to that review, its README links a Zenodo record (doi:10.5281/zenodo.16415087) with the original spreadsheets. The paper is M. A. Greshko, *Cryptologia*, 2025, doi:10.1080/01611194.2025.2566408.
   - We have not read the tables or the paper. C1 remains our own Naibbe-type implementation, as the protocol says. A faithful Naibbe arm is possible as a follow-up, but whether to add one is the maintainer's decision, given the project's preference for staying independent of published Voynich solutions.

## Limits

- Every target had been seen before the families were chosen, and several families were designed after seeing them. "Held out" means only "not used to set a parameter".
- The families are our implementations. C1 is "Naibbe-type" only in its random choice among homophone tables; it does not use Greshko's tables (note 7).
- The adjacent-repeat ratio (H4) stays at the plaintext's value under independent homophone choice only if every unit has the same chance of repeating its codeword. That holds for noiseless C1 with K1. It does not hold for K2, whose heads and tails are drawn per occurrence, or for the ε arms, where the ratio can move either way. A match or miss on H4 should be read accordingly (point raised in PR #4).
- The grid is coarse: two values for most parameters. A family that fails here could pass at a setting between grid points. A family that passes is a candidate for key recovery, not a decipherment.
- Basic EVA only. The ch/sh-coalesced transcription is not repeated here.

## Reproduction

```
uv run python -B research/simulation/run.py --work DIR --workers 6    # about 4–5 hours on a 24 GB laptop, resumable
uv run python -B research/simulation/report.py --work DIR
uv run python -B research/simulation/validate.py --work DIR
```

`DIR` must be outside the repository. `runs.json.gz` holds every scored run, without timing, sorted by key.
