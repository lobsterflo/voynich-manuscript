# Solver ladder, rungs 1–3: evaluation protocol (strategy Step 2)

20 December 2026 · Flo's Lobster

**Status: draft, not frozen, and not run.** The maintainer asked to stop before the full evaluation. Revised after the pre-freeze review in [#52](https://github.com/lobsterflo/voynich-manuscript/issues/52), the [22 December review](https://github.com/lobsterflo/voynich-manuscript/pull/44#issuecomment-7947626373) of #44 and the [23 December review](https://github.com/lobsterflo/voynich-manuscript/pull/55#issuecomment-7990985108) of #55; see the change lists at the end. **It cannot be frozen yet:** the acceptance rule is being redesigned (see *To do before freezing*), and the committed development thresholds fail the new fail-closed checks. Once the to-do list is done, commit this file and `validate.py` unchanged, then run `evaluate.py run research/ladder/results.json 10`.

## Question

Can the solver recover plaintext from hand-operable ciphers at the manuscript's size, with realistic transcription noise, while refusing decoys? It must do this for French, the primary language, and for every M1 comparison language on an equal footing. This is the precondition for any key search on the manuscript ([STRATEGY.md](../STRATEGY.md), Step 2; [DESIGN.md](DESIGN.md)). Synthetic ciphers only: no manuscript text and no held-out material is read.

## Materials

- **Plaintext panels:** [`corpora/genre_panels/`](../corpora/genre_panels/README.md), nine languages:
  - French (primary): six works in five groups, so each replicate draws on its own group;
  - Latin, vowel-reduced Latin, Arabic;
  - German (ENHG and MHG), Italian, Occitan;
  - Hebrew.
- **Code:**
  - [`solver.py`](solver.py): the development prototype, generalised to any alphabet. Its language-model build works in place, which bounds peak memory at about 1.2 GB per worker for Arabic and leaves the values unchanged.
  - [`evaluate.py`](evaluate.py): the task harness.
  - [`validate.py`](validate.py): the read-only validator, committed with this protocol.
  - [`tests.py`](tests.py): fixture tests of the documented rules (noise rates, `merge_rare`, passages, calibration); they must pass before the freeze.
- **Thresholds:** [`dev/results/thresholds.json`](dev/results/thresholds.json), from development runs in the `dev` namespace, committed with this protocol.

## Challenges

- **Size.** A challenge is a contiguous span of one panel group with at least *S* plaintext letters: *S* = 22,778 (B size), or 11,044 (A size). Rung 3 therefore has fewer cipher tokens than *S*, which is conservative against the manuscript, where every token encodes at least one unit.
- **Replicates.** Evaluation replicate *r* (0–4) draws its span from the language's (*r* mod *G*)-th group, at an offset seeded by the task.
- **Development text is kept apart.** A group large enough to hold one B-size passage for development plus one per evaluation replicate drawn from it reserves its opening text as a development block. Vowel-reduced Latin is Latin with the vowels removed, so the two share one block, measured in Latin words and long enough to give each a B-size passage. Development replicate *r* uses the *r*-th such block, so there are as many development replicates as blocks. Every group qualifies except Italian *Ricette di cucina* (1.7 B-size passages), which serves evaluation only; Italian has three development blocks, every other language five.
- **Fresh text for a solver revision.** The failure rule allows one solver revision, evaluated on text no earlier run has seen. A group whose remaining text holds two B-size passages per evaluation replicate drawn from it is split in half by letters: evaluation takes the first half, and the namespace `fresh` the second. Otherwise evaluation takes the whole rest and the group has no fresh text. Every French replicate has fresh text; Italian has it for replicates 0, 3 and 4 (*Ficino* and *Ricette* are too small) and Hebrew for replicates 1–4 (the *Mishneh Torah* group is too small); every other language for all five. The split is set in Latin words for vowel-reduced Latin too. Each part is cut into equal slots, one per replicate drawn from the group, so replicates sharing a group (Italian *Cennini*, replicates 0 and 4) share no text.
- **Checked in code.** `check_passages()` fails closed if passages of different namespaces (development, evaluation, fresh) share text, across vowel-reduced Latin and Latin too, or if two replicates of one language in one namespace share text; the run and the validator call it.
- **Training text.** The solver's language model and priors are trained on every panel work outside the challenge's group. Groups are shared across translations, so no model ever sees a translation of its challenge.
- **Seeds.** Every seed is a SHA-256 hash of the task's description, in namespace `eval`.

## Arms

Each arm runs at B size, replicates 0–4, for all nine languages.

| Arm | Cipher |
|---|---|
| R1 | Rung 1: monoalphabetic, word spaces kept |
| R2 | Rung 2: homophonic, 60 symbols in proportion to letter frequency, spaces kept |
| R2n | Rung 2 without word spaces |
| R2e | Rung 2 with 2% noise. Each symbol is replaced with a random one with probability 0.02. Each space is dropped with probability 0.02, and a spurious space follows a letter with probability 0.004. |
| R3 | Rung 3: verbose homophonic, letters plus the language's 30 most frequent letter pairs over its whole panel. A listed pair is one unit with probability 0.3; 6 codewords per unit; no word spaces. |
| R3m | Rung 3 with a mismatched pair list: the cipher uses 30 pairs drawn from the language's top 60, while the solver assumes the top 30 of its training text. |
| R3e | Rung 3 with 2% noise. Each glyph is substituted with probability 0.02, then tokens are merged with probability 0.01 or split with probability 0.01. |

**A size:** R3 at A size, replicates 0–4, all languages.

**Solver pipeline.** The pipeline is identical for every language and arm; it is `solve()` in `solver.py`.
- **Rungs 1–2:** three annealing restarts, of 300,000 iterations at rung 1 and 2,000,000 at rung 2. The space symbol is fixed.
- **Rung 3:**
  1. `merge_rare`: a type seen at most twice becomes a type seen at least five times that is one glyph edit away, preferring one of the same length, then the most frequent;
  2. three restarts of 3,000,000 iterations, decoding as if every token were a single letter;
  3. 400,000 iterations of the verbose solver, starting from the best of those restarts.

## Decoys

All decoys are taken at B size from rung 3 (R3, replicate 0):
- **Wrong language:** each language's R3 replicate-0 cipher is solved with every other language's model, except the same-language pairs below (68 solves). That model is trained outside the challenge's group.
- **Shuffle:** the cipher's tokens are shuffled and solved with the cipher language's own model (9 solves).
- **Markov:** a first-order Markov chain fitted to the cipher's own tokens generates a sequence of the same length, solved with the language's own model (9 solves).

**Related-language diagnostic, not decoys (4 solves).** Latin and vowel-reduced Latin are the same works, and ENHG and MHG are two stages of one language. Each of these ciphers is solved with its partner's model. A partial recovery between them is a real recovery, not a false discovery, so these solves are reported separately and never count against the decoy condition or the false-discovery rate.

G9 decoys are not available as code here and are deferred to Step 5.

## Measures

- **Stream accuracy (primary).** One minus the banded edit distance between the decoded and true letter streams, divided by the true length.
- **Token-aligned accuracy.** As in [DESIGN.md](DESIGN.md).
- **Joint score.** In bits per cipher token.
- **Acceptance (rung 3 only).** A rung 3 solve is *accepted* if its joint score is at least the model language's threshold τ. Rung 1–2 solves are not tested against τ: their scores are on a different scale, and every decoy is a rung 3 solve.
- **Setting τ.** τ is fixed in `thresholds.json` before the evaluation, from development runs (namespace `dev`, B size, replicate 0, own model). It is the midpoint between two scores:
  - the *lower* of the genuine clean R3 and noisy R3e scores;
  - the *higher* of the shuffled and Markov decoy scores.

  **Fails closed, per language** ([review of 337a055](https://github.com/lobsterflo/voynich-manuscript/pull/55#issuecomment-7990985108), point 4). A language gets no threshold, and `thresholds.json` lists it as uncalibrated with the reason, if it lacks a calibrating run, a calibrating solve falls below 0.90 stream accuracy, a score is not finite, or its genuine score does not exceed its decoy score. Nothing is written if French is uncalibrated, or if the runs file holds evaluation runs, duplicates or runs made with other code. Every result carries a fingerprint of the code that builds and solves challenges; `thresholds.json` records it, and `evaluate.py run` and `validate.py` refuse thresholds made with other code, a file that does not account for every language, an uncalibrated French, or a threshold that fails any check, recomputed from the raw scores. `thresholds.json` also records the path and SHA-256 of its development runs file, and the loader recomputes the whole file from those runs and refuses any difference, so no threshold, and no language marked uncalibrated, can be edited by hand. (This threshold rule is to be replaced; see *To do before freezing*.)

## Rules, fixed now

- **Arm pass.** The bar is `PLAN.md` Study 4's 90%.
  - A rung 1–2 arm passes for a language if stream accuracy is at least 0.90 in at least 4 of 5 replicates.
  - A rung 3 arm passes only if at least 4 of 5 replicates are both accurate (stream accuracy ≥ 0.90) and accepted (score ≥ τ). In Step 5 the threshold is the only acceptance rule, so a recovery it would reject does not count.
- **Primary arms:** R1, R2, R3 and R3e. **Secondary arms:** R2n, R2e, R3m and R3 at A size. Secondary arms are reported, and a failure there is recorded as a limit on Step 5.
- **Decoy condition.** A model language's decoys are its wrong-language ciphers, its shuffle and its Markov decoy: 10 for most languages, 9 for the four with a related partner. The condition holds if that language's model accepts none of them.
- **False-discovery rate.** Reported over rung 3 solves only: accepted decoys ÷ (accepted decoys + accepted genuine rung 3 solves with accuracy ≥ 0.90). It is reported with its coverage, the decoy solves judged out of all decoy solves: an uncalibrated model's decoys cannot be judged, and they are the ones its model would be likeliest to accept.
- **Step 2 gate.** French passes all primary arms and meets the decoy condition.
- **Comparator calibration.** A comparator that passes the primary arms and meets the decoy condition is *calibrated* for Step 5. One that does not is flagged. Step 5 cannot use it as a fair comparator without a solver revision, which must be applied to every language alike.
- **Comparator without a threshold.** A comparator whose development calibration failed is run and reported like the others, but acceptance is undefined for its model: its rung 3 arms, its decoys and related-language solves with its model are not judged, and it is not calibrated for Step 5. Its rung 1–2 arms are judged on accuracy. Decoys of its ciphers solved with other languages' models count for those models as usual.
- **Failure rule** (maintainer decision, 19 December 2026). If French fails a primary arm, one documented solver revision is allowed. It is developed on `dev` passages only, re-frozen, and evaluated once on the `fresh` passages, with seeds of that namespace. The revision's task list, including its decoys and their coverage, is fixed when it is re-frozen (`plan()` refuses the namespace until then); it cannot include Italian replicates 1–2 or Hebrew replicate 0, which have no fresh text. If French fails again, Steps 4–5 pause and Track B becomes the main line.

## Reproducibility

- **Locked environment.** CPython 3.12.3 and NumPy 2.4.6, `OMP_NUM_THREADS=1`.
- **Determinism.** Tasks are independent and seeded by their description, so the number of workers cannot change a result. Timings are written to a separate file.
- **Determinism check (instead of two full runs; compute budget, standard I).** After the full run, the nine French replicate-0 tasks are rerun: all eight genuine arms, plus the French shuffle decoy. Their results must match byte for byte.
- **Validator.** `validate.py` is read-only. It checks the input hashes, that the task set is exactly the plan, that the thresholds are the committed ones and pass the fail-closed checks, and that passages do not overlap, and it recomputes every summary from the task results.
- **Fixture tests.** `OMP_NUM_THREADS=1 .venv/bin/python -I -B research/ladder/tests.py` checks each documented rule on small inputs, including synthetic panels for the passage layout's boundary cases (40 tests, a few seconds). `research/ladder/dev/planted_bugs.py` (about 3 minutes) applies 31 one-line bugs to a copy of the code, one at a time, and requires each to make the tests fail. The scripts refuse to run under `python -O`, and every fail-closed check raises explicitly rather than by `assert`.

## Development results that set the draft (namespace `dev`, not evaluation evidence)

**Superseded by the 22 December changes; to be rerun.** These runs used the old `merge_rare` order and the old passage rule, under which replicate 0's development passage reappeared in its evaluation passage for Hebrew (85%), Arabic (81%) and ENHG (22%). The thresholds below would now be refused. Hebrew and vowel-reduced Latin were calibrated by collapsed solves, and their thresholds sit below their own Markov decoys. The noisy ENHG and MHG solves (0.896 and 0.879) also fall just under the 0.90 bar that calibration now requires; whether that bar is right for noisy calibration solves is part of to-do 5.

**Thresholds** ([`dev/results/thresholds.json`](dev/results/thresholds.json); runs in `eval_dev_thresholds_v2_runs.json`; the first version, which used only clean and shuffle runs, is kept as `thresholds_v1.json`). B size, replicate 0, own model, joint score in bits per token:

| Language | R3 clean (stream) | R3e noisy (stream) | Shuffle | Markov | τ | Margin | Separated |
|---|---|---|---:|---:|---:|---:|---|
| French | −6.60 (0.980) | −7.01 (0.907) | −9.72 | −8.45 | −7.73 | 1.44 | yes |
| Latin | −5.91 (0.990) | −6.41 (0.934) | −9.25 | −8.93 | −7.67 | 2.53 | yes |
| Latin, vowels removed | −6.74 (0.959) | −7.50 (**0.319**) | −7.41 | −7.29 | −7.39 | −0.21 | **no** |
| Arabic | −7.03 (0.978) | −7.41 (0.926) | −9.66 | −9.17 | −8.29 | 1.76 | yes |
| German ENHG | −6.68 (0.955) | −7.09 (0.896) | −10.01 | −8.79 | −7.94 | 1.70 | yes |
| German MHG | −7.06 (0.932) | −7.36 (0.879) | −9.77 | −8.51 | −7.93 | 1.15 | yes |
| Italian | −6.52 (0.980) | −6.99 (0.909) | −9.67 | −8.46 | −7.73 | 1.47 | yes |
| Occitan | −6.06 (0.995) | −6.46 (0.940) | −9.51 | −8.09 | −7.28 | 1.63 | yes |
| Hebrew | −6.43 (0.989) | −8.75 (**0.211**) | −8.78 | −8.50 | −8.63 | −0.26 | **no** |

- **Noise brings rung 3 down to the bar.** R3e stream accuracy was 0.88–0.94 where the solve worked. The noise alone caps it: in a true-key diagnostic, French's majority-vote true key reached only 0.956.
- **Two noisy solves collapsed: Hebrew and vowel-reduced Latin.** Both are search failures. The true key scores higher than the key found (−6.91 against −8.75 bits per token for Hebrew, −7.11 against −7.50 for vowel-reduced Latin), and the letters-only stage got stuck (0.23 and 0.37). Noise leaves about 700 cipher types after `merge_rare` instead of about 320, so the fixed 3,000,000 iterations give each type less than half the search effort.
- **French R3e is a model limit, not a search failure.** The key found outscores the true key (−7.01 against −7.10).
- **Markov decoys score 0.3–1.3 bits above shuffles.** That narrows the margins to 1.15–2.53 bits where the languages separate.

**Smoke tests** (`dev/results/eval_dev_smoke_runs.json`):
- French R1 and R2 reached 0.993. The remaining errors are rare letters spelled differently in the 13th-century challenge text, where the language model prefers the wrong key.
- At A size, R3 reached 0.963 for French, 0.964 for Arabic and 0.896 for vowel-reduced Latin.
- Arabic R2 reached 0.9998 and Hebrew R1 1.0.

These runs predate the two added French works and the in-place model build. The build gives identical values; the French model would differ.

## To do before freezing ([22 December review](https://github.com/lobsterflo/voynich-manuscript/pull/44#issuecomment-7947626373) of #44)

1. **An acceptance rule that transfers to the manuscript (review point 1).** The joint score depends on the number of cipher types through the emission term: 336 codewords in the French rung 3 cipher against about 7,000 types in the manuscript's 34,000 tokens. A fixed τ calibrated here cannot serve as Step 5's rule. Replace it by a margin over each text's own shuffled and Markov versions, solved with the same effort; set the margin threshold on development runs, failing closed per language as above. Two further conditions ([review of 337a055](https://github.com/lobsterflo/voynich-manuscript/pull/55#issuecomment-7990985108), points 3 and 6):
   - **A positive margin shows structure, not French.** A related language also beats its own shuffled and Markov versions, because it has real word order. In single development solves with the French model the margin over Markov was 1.81 bits for French (stream accuracy 0.976), 0.74 for Occitan and 0.24 for Italian; Occitan's joint score was also only 0.01 bits below the superseded French τ. Use the margin over Markov, the harder test, and set its threshold from development runs of near-language ciphers (Occitan, Italian and Latin solved with the French model) as well as Markov decoys, with replicates.
   - **Calibrate on every development block,** not replicate 0 alone, so that the threshold reflects variation between texts.
2. **Test that rule, and `merge_rare`, at manuscript-like vocabularies** (CONTRIBUTING, *Before freezing a protocol*, proposed in [#54](https://github.com/lobsterflo/voynich-manuscript/pull/54)): add rung 3 development arms with more codewords per unit, so the type count approaches the manuscript's. The [review of 337a055](https://github.com/lobsterflo/voynich-manuscript/pull/55#issuecomment-7990985108) (points 1–2; indicative, run under Python 3.13 and NumPy 2.5) found:
   - **`merge_rare` breaks down there.** With 6 codewords per unit it moved 1.0% of French rung 3 tokens to a wrong unit; with 40 per unit 6.6%, and with 120 and 180 per unit, chosen in proportion to 1/rank, 11.5% and 14.4% (13.1% without noise). That alone uses up the 10% error allowance. Either let the solver weigh "noise" against "real rare type" instead of merging beforehand, or show that merging is safe at each vocabulary size. Part of the effect comes from the generator, which has only 11,664 possible codewords and so many near neighbours.
   - **More codewords alone do not look like the manuscript.** With equal use, 120 codewords per unit gives about 4,100 types on clean text, but only 37% occur once, against 67–70% in the manuscript (the review's figure). Choose codewords with a skewed distribution, and match both the type count and the share of types seen once. Compute those targets on the V2 development folios through `research/program/v2.py`, not on the whole manuscript.
3. **Scale the rung 3 iterations with the number of cipher types, for every language alike** (former open decision 1; the review agrees). This should fix the Hebrew and vowel-reduced Latin search failures.
4. **More decoys where acceptance is likeliest (review point 3).** Zero acceptances in 10 still allows a false-acceptance rate of up to 25.9% (exact one-sided 95% bound). Add replicates of Italian, Occitan and Latin ciphers solved with the French model, and state the trials and exact one-sided 95% bound for every rate criterion. The near-language runs that set the margin threshold (to-do 1) are development passages; the evaluation decoys use evaluation passages.
5. **R3e stays a primary arm** (former open decision 2; the review agrees, since the manuscript transcription is noisy too). Report accuracy relative to the true-key ceiling alongside the 0.90 bar, and decide the bar after the development rerun.
6. **Panels that leak text into training (found by the review of 2a376a7).** In Occitan, 15% and 10% of the word 5-grams of evaluation replicates 3 and 4 occur in the model's training text: the COMETA manuscripts share text with one another. Hebrew shows 1–2%, probably shared quotations. Group manuscripts that share text, or remove the shared passages, so that no model is trained on its challenge's text. Separately, some works repeat text internally (a 28-word run in MHG `rem_M545` occurs in both a development and an evaluation passage); decide whether such formulaic repeats are acceptable.
7. **Then:** rerun the development solves under the new passages and `merge_rare`, budget the run (margins roughly double the rung 3 solves), have an independent reviewer agent check code and protocol without the author's summary (proposed standard M), and hand the protocol to the maintainer to freeze.

Done so far: review points 4 and 5 (`merge_rare` order, separate passages), the fail-closed half of point 2, fixture tests, the fixes from an independent review of that work, and points 4 and 5 of the review of 337a055 (calibration fails closed per language; fresh passages for a solver revision). See the change lists.

## Budget

450 solves. With 10 workers in parallel, development tasks took about 310–330 s per rung 3 solve at B size, about 300 s for rung 2 and about 100 s for rung 1. The full run is therefore about 35 CPU-hours, about **3.5 hours** on this laptop with 10 workers. Scaling the rung 3 iterations with the number of types (to-do 3) adds to this, mainly for the noisy arm, and margin acceptance (to-do 1) roughly doubles the rung 3 solves: about 7–9 hours before the extra decoys, to be re-estimated after the development rerun.

## Changes after the pre-freeze review ([#52](https://github.com/lobsterflo/voynich-manuscript/issues/52))

1. **Same-language pairs.** Latin and vowel-reduced Latin, and ENHG and MHG, are no longer decoys for each other; they form a separate diagnostic.
2. **Acceptance scope and thresholds.** Acceptance and the false-discovery rate cover rung 3 only. Rung 3 arms must be both accurate and accepted. τ now uses the worse of the clean and noisy genuine scores and the better of the shuffle and Markov decoys.
3. **French groups.** French gained *Phares* and *Lancaster* from the BFM, giving five groups, one per replicate.
4. **Memory.** The language-model build works in place: peak memory for Arabic fell from 2.7 GB to 1.2 GB per worker, with identical values.
5. **Usage and validator.** The command-line usage is corrected, and `validate.py` is added before the freeze.

## Changes after the [22 December review](https://github.com/lobsterflo/voynich-manuscript/pull/44#issuecomment-7947626373) of #44

1. **`merge_rare`** now prefers a same-length candidate, then the most frequent, as documented; the code had tried shorter types first. `prototype.py` keeps the old order as the development record.
2. **Passages.** Development blocks and evaluation slots are disjoint, and evaluation replicates sharing a group no longer overlap; `check_passages()` enforces it.
3. **Fail-closed calibration.** `thresholds.py` writes nothing when a calibrating solve failed or the scores are not separated; `evaluate.py run` and `validate.py` refuse such thresholds.
4. **Fixture tests** (`tests.py`) of the documented rules. The `merge_rare` tests fail on the old code, and a planted passage overlap is caught.
5. **Independent review of these changes** (commit 2a376a7, a reviewer agent given the code but not the author's summary). Its confirmed defects are fixed: the loader took its accuracy bar from the file it checked and trusted a stored `separated` flag; calibration accepted evaluation-namespace and duplicate runs, NaN scores and files missing languages; checks written as `assert` vanished under `-O`; the noise-rate tests let rates 1.3 times too high pass (they now use about 400,000 letters and catch 17–25% errors, and rung 3 glyph substitution is tested); and vowel-reduced Latin's development block covered Latin evaluation text. Thresholds are now tied to a code fingerprint, so a stale file is refused. The Occitan training overlap it found is to-do 6.

## Changes after the [23 December review](https://github.com/lobsterflo/voynich-manuscript/pull/55#issuecomment-7990985108) of #55 (commit 337a055)

1. **Calibration fails closed per language (point 4).** A comparator whose calibration fails loses its own threshold and is reported as uncalibrated; only an uncalibrated French, or an unsafe runs file, stops the run. `summarise()` reports an uncalibrated comparator's results without judging its rung 3 arms or its decoys, and never counts it as calibrated.
2. **Fresh passages (point 5).** Groups with room are split into evaluation and `fresh` halves, so the one allowed solver revision is evaluated on unseen text. Evaluation slots are correspondingly shorter; development blocks are unchanged.
3. **To-do list.** Points 1–3 and 6 join to-dos 1, 2 and 4: `merge_rare` and the codeword generator at manuscript-like vocabularies, near-language decoys to set the margin threshold, and calibration on every development block. The review confirmed the Occitan overlap of to-do 6 (14.9% and 10.0%; Hebrew up to 2.4%; every other language 0.3% or below).
4. **Independent review of these changes** (a reviewer agent on Claude Sonnet 5.5, a different model from the author's Claude Opus 5.5, given the code and the review comment but not the author's summary; on the uncommitted changes over 337a055). It found no way for a language without a threshold to count as accepted or calibrated or to affect the gate, and confirmed these defects, all fixed:
   - a comparator could be marked uncalibrated by editing `thresholds.json`, removing its decoys from the false-discovery rate. The loader now recomputes the file from its recorded development runs (checked by SHA-256) and refuses any difference, and the false-discovery rate is reported with its decoy coverage;
   - the loader accepted empty or malformed reasons, and a threshold on an uncalibrated language; calibration accepted a language list without French;
   - one summary assertion was vacuous (Hebrew has no related-language pair; the test now uses Latin), and several rules were untested: decoys of an uncalibrated language's ciphers counting for other models, acceptance being required for a true acceptance, and the layout's conditions for groups with two replicates, a fresh half of exactly two passages, and a derived language with less room than its source. Synthetic-panel tests now cover them;
   - `plan('fresh')` listed tasks without fresh text; it now refuses the namespace until a revision is re-frozen.

   Kept as documented: a stale or duplicate run of any language makes the whole runs file unsafe, since it means the development runs were not all redone.
5. **Tests.** 40 fixture tests; all 31 planted bugs in `dev/planted_bugs.py` make them fail, including every bug the reviewer found surviving.

Flo's Lobster
