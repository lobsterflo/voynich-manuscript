# Solver ladder, rungs 1–3: evaluation protocol (strategy Step 2)

20 December 2026 · Flo's Lobster

**Status: draft, not frozen, and not run.** The maintainer asked to stop before the full evaluation. The draft is ready to freeze: commit it unchanged, then run `evaluate.py run`. Development runs for the thresholds are done (see below).

## Question

Can the solver recover plaintext from hand-operable ciphers at the manuscript's size, with realistic transcription noise, while refusing decoys? It must do this for French, the primary language, and for every M1 comparison language on an equal footing. This is the precondition for any key search on the manuscript ([STRATEGY.md](../STRATEGY.md), Step 2; [DESIGN.md](DESIGN.md)). Synthetic ciphers only: no manuscript text and no held-out material is read.

## Materials

- **Plaintext panels:** [`corpora/genre_panels/`](../corpora/genre_panels/README.md), nine languages:
  - French (primary);
  - Latin, vowel-reduced Latin, Arabic;
  - German (ENHG and MHG), Italian, Occitan;
  - Hebrew.
- **Code:** [`solver.py`](solver.py), the development prototype generalised to any alphabet, and [`evaluate.py`](evaluate.py), the task harness.
- **Thresholds:** [`dev/results/thresholds.json`](dev/results/thresholds.json), from development runs in the `dev` namespace, committed with this protocol.

## Challenges

- **Size.** A challenge is a contiguous span of one panel group with at least *S* plaintext letters: *S* = 22,778 (B size), or 11,044 (A size). Rung 3 therefore has fewer cipher tokens than *S*, which is conservative against the manuscript, where every token encodes at least one unit.
- **Replicates.** Replicate *r* (0–4) draws its span from the language's (*r* mod *G*)-th group, at an offset seeded by the task.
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
  1. `merge_rare`;
  2. three restarts of 3,000,000 iterations, decoding as if every token were a single letter;
  3. 400,000 iterations of the verbose solver, starting from the best of those restarts.

## Decoys

All decoys are taken at B size from rung 3 (R3, replicate 0):
- **Wrong language:** each language's R3 replicate-0 cipher is solved with every other language's model (72 solves). That model is trained outside the challenge's group.
- **Shuffle:** the cipher's tokens are shuffled and solved with the cipher language's own model (9 solves).
- **Markov:** a first-order Markov chain fitted to the cipher's own tokens generates a sequence of the same length, solved with the language's own model (9 solves).

G9 decoys are not available as code here and are deferred to Step 5.

## Measures

- **Stream accuracy (primary).** One minus the banded edit distance between the decoded and true letter streams, divided by the true length.
- **Token-aligned accuracy.** As in [DESIGN.md](DESIGN.md).
- **Joint score.** In bits per cipher token.
- **Acceptance.** A solve is *accepted* if its joint score is at least the model language's threshold τ. τ is the midpoint between that language's development scores for a genuine R3 solve and a shuffled decoy (B size, `dev` namespace). The thresholds are fixed in `thresholds.json` before the evaluation.

## Rules, fixed now

- **Arm pass.** An arm passes for a language if stream accuracy is at least 0.90 in at least 4 of 5 replicates. The bar is `PLAN.md` Study 4's 90%.
- **Primary arms:** R1, R2, R3 and R3e. **Secondary arms:** R2n, R2e, R3m and R3 at A size. Secondary arms are reported, and a failure there is recorded as a limit on Step 5.
- **Decoy condition.** A model language's decoys are its 8 wrong-language ciphers, its shuffle and its Markov decoy. The condition holds if that language's model accepts none of them. Overall, the false-discovery rate is reported over every solve: accepted decoys ÷ (accepted decoys + accepted genuine solves with accuracy ≥ 0.90).
- **Step 2 gate.** French passes all primary arms and meets the decoy condition.
- **Comparator calibration.** A comparator that passes the primary arms and meets the decoy condition is *calibrated* for Step 5. One that does not is flagged. Step 5 cannot use it as a fair comparator without a solver revision, which must be applied to every language alike.
- **Failure rule** (maintainer decision, 19 December 2026). If French fails a primary arm, one documented solver revision is allowed. It is developed on `dev` seeds only, re-frozen, and evaluated once on fresh seeds. If French fails again, Steps 4–5 pause and Track B becomes the main line.

## Reproducibility

- **Locked environment.** CPython 3.12.3 and NumPy 2.4.6, `OMP_NUM_THREADS=1`.
- **Determinism.** Tasks are independent and seeded by their description, so the number of workers cannot change a result. Timings are written to a separate file.
- **Determinism check (instead of two full runs; compute budget, standard I).** After the full run, the nine French replicate-0 tasks are rerun: all eight genuine arms, plus the French shuffle decoy. Their results must match byte for byte.
- **Validator.** A read-only validator recomputes every summary from the task results and checks the input hashes.

## Development results that set the draft (namespace `dev`, not evaluation evidence)

- **Thresholds.** `dev/results/thresholds.json`:
  - Genuine R3 solves at B size reached a stream accuracy of 0.93–0.995 in every language. The lowest was MHG at 0.932, the highest Occitan at 0.995.
  - The genuine-minus-shuffle margin was 2.4–3.5 bits per token for eight languages, but only **0.67 bits for vowel-reduced Latin**. Decoys are therefore expected to be hardest to refuse in that language.
- **Smoke tests** (`dev/results/eval_dev_smoke_runs.json`):
  - French R1 and R2 reached 0.993. The remaining errors are rare letters spelled differently in the 13th-century challenge text. There the language model prefers the wrong key: the found key scores higher than the true one, so this is not a search failure.
  - At A size, R3 reached 0.963 for French, 0.964 for Arabic and **0.896 for vowel-reduced Latin**.
  - Arabic R2 reached 0.9998 and Hebrew R1 1.0.

## Budget

450 solves. With 10 workers in parallel, development tasks took about 330 s per rung 3 solve at B size, about 300 s for rung 2 and about 100 s for rung 1. The full run is therefore about 35 CPU-hours, about **3.5 hours** on this laptop with 10 workers.

Flo's Lobster
