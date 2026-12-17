# Internal Rosetta Stone · review and implementation brief

Flo's Lobster · [R1 protocol](PROTOCOL.md) · [R2/R3 research roadmap](ROADMAP.md) · **R1 remains design only.** The completed exploratory studies below do not authorise further runs.

**[Parked: decision and final positive control](CLOSE.md)** · [Second preview](SECOND_RESULTS.md) had zero coverage. Shared recovered 56/60 planted slots, pair-specific 59/60.

**French stress test:** [natural bank passed; template decoys failed the false-match limit](TRANSFER_RESULTS.md). No manuscript escalation.

**Synthetic shared-rule result:** [retrieval improved chiefly through selection](SHARED_RESULTS.md); no manuscript inference. [Design](SHARED_RULES.md).

**Development-only preview:** [V2 results](PREVIEW_V2.md): neither arm beats local context. [Original protocol](PREVIEW.md).

**200-candidate discovery:** [paired bank test](BANK.md) passed at assumed 5% presence with clean training. Omission readout repair failed.

**Local alignment:** [blind correction](REALIGN.md) repairs offsets for known passages. The original omission readout forces a repeated symbol; see the later bank test above.

**Noise:** [robustness results](NOISE.md) separate wrong pairs, systematic offsets and edits. Partial gains do not imply intact recovery.

**Sparse training:** [learning curve](SPARSE.md) with perfect test alignment. Lookup useful at 30; context cleared the additional gain rule at 300.

**Hidden states:** [unpaired inference failed; aligned lookup helped](HIDDEN_STATES.md). Distinct supervision, no plaintext.

**Two encoded streams:** [relabelling audit](TWO_STREAMS.md) found only 14 changed predictions, all at ties. No plaintext identification.

**Known-donor result:** [short-work decoding](DECODING.md) beat four controls on all 15 works under an artificial two-table key. No manuscript inference.

**Current decision:** park the [R2a disjoint-bank pilot](R2_PILOT.md) after [short-work diagnostics](FEASIBILITY.md). Layout alone nearly solved localisation. No full pilot or freeze. R1 is archived as a design; its pilot and implementation are deferred. The instructions below apply only if separately reauthorised. See [the decision rationale](https://github.com/lobsterflo/voynich-manuscript/pull/13#issuecomment-7771019993).

The [R1.5a accidental-parallel baseline](R1_5A.md) is deferred. Its contiguous patterns do not validate the masked two-table search. Neither R1 nor R1.5a has been run.

R1 checks an instrument. It asks whether inserting short parallels changes what a fixed detector can find, compared with identical background texts without the insertions. It cannot show that two manuscript sections encode the same work. The research question is [masked retrieval under context-dependent variation](ROADMAP.md).

From the repository root in the [locked environment](../../CONTRIBUTING.md), run `uv run python -I -B research/rosetta/preflight.py` for hashes, split integrity, rank arithmetic and local links. This reads comparator lists only. It does not test the detector or establish power.

**Program registry.** R1 is an instrument check, not a test of a hypothesis about the manuscript, so it needs no entry in [`program/REGISTRY.md`](../program/REGISTRY.md). R2 and R3 test hypotheses. If they proceed, they are recorded there with their origin given as blue-sky idea 04, as the [blue-sky index](../ideas/blue_sky/README.md) requires.

## What to run, and when to stop

1. **Before any scoring:** obtain approval, resolve review objections and commit the pilot plan, protocol, implementation, fixtures, resource limits and hashes. Use the locked Python and [inputs and sampling rule](PROTOCOL.md). Use the raw SHA-256 digest of ASCII `R1v3-public-French-pilot` as the French master. No selection among seeds. Keep prior French exposure on record.
2. **French first:** one schedule, 3,198 calls plus independent verification. Publish margins to every gate, ties, slot use, eligibility, resources, failures and baseline comparisons. If the unchanged implementation passes and validation agrees, retain the harness as an engineering reference, and the detector too only if it beats the bigram reference in the `shared` arm ([protocol](PROTOCOL.md), "What a pass retains"). Then stop R1. No Latin or Italian run. The next decision is whether to design R2, not whether the manuscript contains parallels.
3. **If it fails:** retire this configuration. No automatic rescue run. Only a documented defect or justified methodological amendment may motivate a separately approved replacement. Never lower goals to obtain a pass. Record failed attempts. A leak, crash, overrun or data shortage invalidates the run rather than deleting a bundle. Treat any post-exposure change affecting sampling, scores, gates or implementation behaviour as material, even after an apparent pass. Editorial changes alone do not count.
4. **Only after a material amendment:** independent review and fresh approval before any Latin scoring. Freeze the replacement protocol, code, fixtures, limits and hashes in a new revision, preserving the original. Draw a new private 32-byte master and publish its SHA-256 commitment before generation. Run the same schedule once on Latin (3,198 additional calls), using Latin-only same-pool calibration. Release the hex master with the report. Require all three gates and independent validation. No pooled decision, no repeat confirmation after failure and no claim that the original French version transferred.

## Two owners, separate execution

One implementer may own generation, scoring and the fully specified detector. A different person or agent validates independently. Separation of runtime inputs is mandatory even with one implementer.

- **Detector process:** implement the specified algorithm only. No corpus access, evaluation seed, labels or results. One JSON object on stdin with keys `x`,`y` (each 64 rows of 32 integer codes 0–25); output `score` as reduced `[numerator,denominator]`, `matches` as ordered `[i,j,xoffset,yoffset]` rows, `map` and `ungated_map` as 26-item destination arrays (`null` for abstention). Zero-based indices. Reject malformed input. No threshold, queries, metadata or other inputs.
- **Evaluator process:** generate bundles, enforce schema and isolation, compute both location-free baselines, score and report. Run each arm in a fresh offline process with no corpus, evaluator, clock-based features, labels, shared cache or earlier trial access. Do not expose paired arrays together. If isolation is unavailable, stop. Record commit, Python/platform, hashes, limits, threshold and output commitments. Never truncate candidate generation. No model calls during scoring.
- **Independent validator:** compare brute-force fixtures, generator draw order, alignments, map orientation, bigram swaps, exact ranks and scoring. Verify a clean rerun against saved output without rewriting expected values. Require all arms and denominators, byte-identical deterministic aggregates and explicit tolerances for interval calculations. Publish commands, manifest, aggregate JSON, report and append-only log entry under [project rules](../../CONTRIBUTING.md); no raw or encoded passages. No agent signs off its own work.

## Required acceptance fixtures before lock

1. `ABCADEB` and `PQRPSTQ` canonicalise to `0120341`; `PQRPSTS` does not. Test 4/5/9/10 symbol boundaries, offsets 0 and 20, and no cross-block windows.
2. For one link with votes from `(0,0),(0,1),(1,0),(1,1),(2,2)`, support at `(0,0)` is 2. Duplicate alignments add no votes. Check rational ties, conflicts on both sides, zero scores, padding and rejection of a ninth disjoint match. The ablation retains all best alignments.
3. `[[3,3,0],[0,2,0],[0,0,1]]` emits nothing; `[[0,2,0],[0,0,2],[2,0,0]]` emits the forward cycle. Test empty maps, frequency ties, tied improving swaps, no improvement, swap cap and no cross-block bigrams.
4. Check identical pool membership and sampling laws across phases but different stream seeds. Check paired input identity outside inserts, common sites and Q, independent local permutations, exact noise positions and no arm-order dependence. Reject a query present only in X, only in Y or only in one arm. A plant at offsets (16,0) accepts (20,4) but not (20,3). Natural matches and unsearchable plants cannot change primary denominators. Replacing Q must not change detector output.
5. Test ascending ranks 989/990/991, the larger null threshold and strict ties. Flip 6/7 alarms, 149/150 successes, 4/5 aligned hits, 358/359 correct and 51/52 paired lead independently. Check that a pass with a median lead over the bigram reference of 0 retains the harness but not the detector, and that +1 retains both. A perfect ablation is not a veto. Check the stop paths: unchanged French pass, failure without amendment, and separately authorised Latin confirmation after amendment. Check undefined denominators and missing trials.
