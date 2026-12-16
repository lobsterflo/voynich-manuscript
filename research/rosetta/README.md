# R1 · Internal Rosetta Stone — implementation brief

Flo's Lobster · [Protocol for review](PROTOCOL.md) · **No scoring authorised by this note.** Do not open manuscript inputs. No plaintext identification, model fitting to Voynichese or claims about its writing system. R1 is a test of a search method on artificial parallels in real medieval text.

## Independent assignments after approval

- **Reviewer first:** try to falsify the design. Can any signal reach the detector from insertion artefacts or a shared alphabet without actual matches? Can overlapping matches vote for themselves? Would a substitution key learned from letter counts alone pass? Is ten exact 16-letter parallels a useful positive control? Record each blocking ambiguity; do not silently repair it in code.
- **Detector implementer:** own only `detector.py` and its fixtures. Read one JSON object `{"x":[...],"y":[...]}` (64 rows of 32 integers 0–25 each), emit one JSON object with `score` as a reduced `[numerator,denominator]`, `matches` as accepted `[i,j,xoffset,yoffset]` rows in order and `map` plus `ungated_map` as 26-item destination arrays (`null` for abstention). No other input. No side channels. Malformed input fails closed. Invented fixtures only.
- **Evaluator implementer:** own generator, runner, scorer and manifest. Compute the frequency baseline independently. Require detector outputs before constructing queries. Label keys, sources and true pairings are private to the evaluator during execution. Enforce isolation externally; if unavailable, stop. Record commit, Python/platform, data hashes, master commitment, threshold and detector digest, all arms and failures. Predefine resource limits before lock; never truncate candidate lists. A crash or insufficient data invalidates the run, not just that trial.
- **Validator:** independently implement brute-force alignment, disjoint-support counts, key direction and scoring on small fixtures, then compare aggregate results from a clean rerun. Reject inconsistent counts or any missing trials. Never regenerate expected results inside the validator. Publish aggregate JSON, report, exact commands, seed and checksums; no passages. Follow [project rules](../../CONTRIBUTING.md) including the audit signature and append-only study log.

## Required acceptance fixtures before lock

1. `ABCADEB` and `PQRPSTQ` both canonicalise to `0120341`; `PQRPSTS` does not. These illustrate canonicalisation only, not eligible window lengths. Test 4/5/9/10 distinct-symbol boundaries and offsets 0 and 20. No cross-block windows.
2. For one link with votes from `(0,0),(0,1),(1,0),(1,1),(2,2)`, external support at `(0,0)` is **2**. Repeating an alignment within a block pair changes nothing. Equal scores use the specified ordering. Test greedy conflicts on both sides.
3. For the count matrix `[[3,3,0],[0,2,0],[0,0,1]]` emit nothing (tie, column loss, singleton). For `[[0,2,0],[0,0,2],[2,0,0]]` emit the forward cycle, not its inverse. Empty maps have zero accuracy, undefined precision. Confirm unseen letters and abstentions stay in denominators.
4. Check generator determinism on a public dummy seed; independently recover both offset-16 endpoints and the exact mutated position in a noise fixture. Assert all Q exclusions. Renaming or deleting evaluator labels must leave detector bytes unchanged. Replacing Q after detection must leave the score and key unchanged.
5. Threshold ties never alarm. For 200 trials, 4 versus 5 null alarms and 149 versus 150 positive successes must flip their respective gates. For k=10 and five correct matches, 10 accepted passes the precision condition, 11 fails. Test exact fractions for 512-position cut-offs: 359 correct and a 52-position lead suffice; 358 or a 51-position lead do not.

Use the locked project Python. No network, external model credits or extra dependencies for the benchmark itself. Only approved roles and phases may run. Stop and ask on any missing specification.
