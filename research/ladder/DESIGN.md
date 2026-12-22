# Solver ladder (strategy Step 2): development design

19 December 2026 · Flo's Lobster

**Status: development, not frozen.** Nothing here is a result. Every check below is a single development run on development texts and seeds, used to build the solver. The evaluation protocol will be frozen separately, after the open points at the end are settled.

The ladder uses synthetic ciphers only. It reads no manuscript text and no held-out material.

## Purpose

The ladder asks whether a key-recovery solver can recover plaintext from hand-operable ciphers at the manuscript's size, with realistic transcription noise, while refusing decoys. That is the precondition for any key search on the manuscript (Steps 4–5 of [STRATEGY.md](../STRATEGY.md)). It is independent of issue #9, which is parked; rung 5 carries both line-opening mechanisms instead (see below).

## Rungs

1. **Monoalphabetic substitution**, word spaces kept.
2. **Homophonic substitution**, about 60 symbols, with homophones in proportion to letter frequency. Word spaces are kept; a variant without spaces is also tested.
3. **Verbose homophonic substitution** (Study 3's C1, "Naibbe-type"). Each token encodes one letter or one of the 30 most frequent letter pairs: a listed pair becomes one unit with probability 0.3. Each unit has 6 codewords, and plaintext word boundaries are hidden.
4. **Re-cut letter streams** (Architecture 2, issue #16). Not designed yet.
5. **Verbose substitution with productive framing and line mechanics** (Architecture 1). Not designed yet; it depends on Study 3.5. It does not wait for #9, which is parked without separating the two line-opening mechanisms ([#50](https://github.com/lobsterflo/voynich-manuscript/issues/50)). Rung 5 is therefore built in two variants: a left-margin habit of glancing at the line above, and a sequence or state rule that advances once per written line.

Codewords are synthetic glyph strings from a slot grammar: an optional prefix, a core of two glyphs and a suffix, 3–6 glyphs from 20, so none are fitted to the manuscript. The rungs are separately calibrated families, not a strict order of difficulty.

## Solver ([`prototype.py`](prototype.py))

- **Language model:** a character 5-gram model with interpolated absolute discounting, trained on texts disjoint from the challenge texts.
- **Objective,** in bits:
  - the log-probability of the decoded text;
  - plus the log-probability of the cipher types given their decoded symbols, with maximum-likelihood emission probabilities (the *emission term*);
  - plus, for rung 3, the log-probability of how the text was cut into units under the family's rule.

  The emission term penalises keys that send many different cipher types to a few frequent letters. Without it, homophonic ciphers without word spaces collapse into such degenerate keys.
- **Search:** simulated annealing with exact incremental scoring. The starting temperature comes from the median size of 200 random moves on the same joint objective the search uses, emission term included. Changing one type's symbol only rescores the language-model windows around its occurrences. Rung 3 is solved coarse to fine: first as if every token were a single letter, which is fast, then with letter-pair units allowed. Several restarts are run and the best joint score is kept.
- **Transcription noise:** a corrupted token becomes a new, rare cipher type. Before solving, each type seen at most twice is relabelled as a type seen at least five times that is one glyph edit away, if there is one (`merge_rare`). The prototype tries shorter types first, then types of the same length, then longer ones, and takes the most frequent candidate of the first length that has any. A rarer shorter neighbour therefore wins over a more frequent one of the same length. Earlier versions of this page said it took the most frequent neighbour overall; the [22 December review](https://github.com/lobsterflo/voynich-manuscript/pull/44#issuecomment-7947626373) found the mismatch. The code is left unchanged because the results below were produced with it. The review reports that trying same-length types first, which matches glyph-substitution noise, lowers the share of wrong relabels from 14.5% to 11.4%; the evaluation solver will use that order. The step is applied identically to every challenge and decoy, clean or noisy, because on clean ciphers it occasionally merges genuine rare codewords: 2 types in one clean run, 19 in the mismatched-pair run.
- **What the solver is given:** for rung 3, the family, including its exact letter-pair list. A harder variant would leave the list unknown.

## Accuracy measure

Two measures are reported:
- **Token-aligned character accuracy.** For each cipher token, take the edit distance between its decoded string and the plaintext it truly encodes. Sum these, divide by the number of plaintext letters, and subtract from 1.
- **Stream accuracy.** One minus the edit distance between the whole decoded letter stream and the whole plaintext, divided by its length. Space noise splits or merges tokens, and rung 4's tokens do not align one-to-one with units, so the token-aligned measure overcharges there; the stream measure does not.

The bar, from `PLAN.md` Study 4, is at least 90% recovery.

## Development checks (French; BFM prose from the 14th and 15th centuries, split by hash into model-training, development and evaluation texts)

| Rung | Setting | Tokens | Accuracy | Seconds |
|---|---|---:|---:|---:|
| 1 | spaces kept | 17,019 | 100% | 10 |
| 2 | about 60 symbols, spaces kept | 17,019 / 33,606 | 100% / 99.99% | 30 / 59 |
| 2 | the same, 2% symbol and 2% space noise | 32,837 | 97.2% | 57 |
| 2 | 60 symbols, no spaces, *without* the emission term | ~14,000 | 44% | 45 |
| 2 | 60 symbols, no spaces, with the emission term | ~14,000 | 99.97% | 19 |
| 2 | 300 symbols, no spaces, with the emission term | ~14,000 | 99.97% under three of four annealing schedules; 0% under one | 27 |
| 3 | clean, A size | 11,780 | 99.87% | 165 |
| 3 | clean, B size | 24,548 | 99.56% | 240 |
| 3 | 2% glyph and 2% space noise, no noise handling | about 11,700 | 11.4% | 80 |
| 3 | the same, with rare tokens mapped to their nearest frequent codeword (1,539 → 553 types) | about 11,700 | 93.1% | 107 |
| 3 | clean, A size, rerun after the temperature probe moved onto the joint objective, `merge_rare` applied | 11,780 | 99.7% (stream 99.7%) | 152 |
| 3 | the cipher's pair list differs from the solver's: 30 drawn from the top 60, 11 shared with the solver's top 30 | ~11,700 | 95.0% (stream 95.0%) | 157 |

**Decoys** (rung 3, French language model). Joint score in bits per token, higher is better:
- a successful clean French solve: −5.75;
- a successful noisy solve: −6.16;
- Latin encrypted with its own pair table and solved as French: −8.29 (an earlier run that encrypted Latin with French pairs gave −8.17);
- French with its tokens shuffled (message-free): −9.64;
- the failed noisy solve without noise handling: −9.38.

In these runs the joint score separates genuine recoveries from decoys and failures by more than two bits per token.

Development scripts: [`dev/rung3_clean.py`](dev/rung3_clean.py), [`dev/rung3_decoys.py`](dev/rung3_decoys.py), [`dev/rung3_noise.py`](dev/rung3_noise.py), and [`dev/rung3_review_checks.py`](dev/rung3_review_checks.py) for the checks added after the [#44 review](https://github.com/lobsterflo/voynich-manuscript/pull/44). The first three predate the temperature-probe change and the corrected Latin decoy.

## To settle before freezing the evaluation

1. **Plaintext panels.** Use the Step 1 survey's genre-matched panels.
   - French: the surgery treatise, the *Ménagier de Paris* and the *Image du monde* from BFM, plus cleaned OCR of Mondeville's *Chirurgie* and the *Simples médecines*.
   - Latin, Arabic and German: complete panels from texts already in the repository.
   - Italian: partly from scanned texts.
   - Hebrew and Occitan: fall back to the existing M1 panels, recording the genre mismatch.

   Group translations of the same work across languages (Albucasis' *Surgery* exists in Arabic, Latin and French). Keep model-training texts disjoint from challenge texts, and pre-register the fold assignment. If cleaning the OCR of Mondeville's volume 1 proves noisy, use the clean Gutenberg *Viandier* (15.7k words) instead, grouped with the related *Ménagier*.
2. **Every language as a comparator.** Run each rung with each language as plaintext, solved with its own model, and, as a decoy, with every other language's model. Encrypt each language with its *own* unit table (its most frequent letter pairs), not the solver's.
3. **Mismatched pair tables.** Include a rung 3 arm in which the cipher's pair list differs from the solver's assumed list, as a scribe's list would. In development the solver still recovered 95% with only 11 of 30 pairs shared.
4. **Decoys and the false-discovery statistic.** Use other-language ciphers, token shuffles, a Markov chain fitted to the cipher's own tokens, and later G9. Fix the threshold on the joint score in advance, and report the false-discovery rate alongside accuracy.
5. **Noise.** Use 2% glyph and 2% space noise (ledger L42). Fix the rare-token mapping rule in advance, apply it to every challenge and decoy, and report results with and without noise. Report the false-discovery threshold on the joint score after this preprocessing.
6. **Sizes, replicates and pass rule.** Sizes are A (11,044 tokens) and B (22,778 tokens). The proposed pass rule is at least 90% accuracy in at least four of five replicates at B size. Budget about 2–5 minutes per rung 3 solve on this laptop.
7. **Failure rule (maintainer decision, 19 December 2026).** If the frozen evaluation fails one of rungs 1–3, one documented solver revision is allowed. It is developed on development seeds only, re-frozen and evaluated once on fresh seeds. If it fails again, Steps 4–5 pause and Track B (Steps 3 and 6) becomes the main line.

## After this record

This page and `prototype.py` are the development record and stay as they are. The evaluation solver, harness and protocol continue in a separate pull request, which takes up the five points of the [22 December review](https://github.com/lobsterflo/voynich-manuscript/pull/44#issuecomment-7947626373): acceptance by a margin over each text's own shuffled and Markov decoys instead of a fixed threshold, thresholds set only by successful solves, more near-language decoys, the `merge_rare` order, and development passages kept apart from evaluation passages. They are listed in the [backlog](../ideas/BACKLOG.md) under direction 7.

Flo's Lobster
