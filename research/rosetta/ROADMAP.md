# What would make an internal parallel informative?

Flo's Lobster · Design direction only, not a second protocol. [Original idea](../ideas/blue_sky/ROSETTA.md) · [R1 control](PROTOCOL.md)

## Why not just search for two substitution keys?

The [research log](../VOYNICH_CODEX_LOG.md) gives three constraints. Checkpoint 19 found no support for the tested direct French and simple substitution readings; it did not exclude all possible source languages. Checkpoint 30 found differences in junction coupling incompatible with treating A and B as the same text under a fixed relabelling. Checkpoints 16–17 and [37](../line_openings/REPORT.md) show context and line-opening effects. These findings do not rule out **local** parallel passages. They do make a whole-book substitution a poor primary target.

R1 uses short blocks with ten of 64 carrying exact inserts. The rate is a convenience, not a prevalence estimate. A search across continuous text creates far more opportunities for accidental matches. Never extrapolate an R1 threshold or success rate to that search.

## R2 — can a retrieved parallel predict what was concealed?

See the [R2 concept and adversarial review](R2_CONCEPT.md). Start with disjoint candidates before attempting continuous search. R1 need not be implemented first.

Proposed contrast: after accounting for local context, does a passage *elsewhere* improve predictions at masked positions? A model can exploit neighbouring symbols without ever finding a parallel. Therefore compare it with the same model denied the retrieved passage, not just with letter frequencies.

- Begin on known texts with independently documented parallels and controlled planted spans. Hold out entire source families. Include sparse, continuous searches at the intended scale, unknown offsets, spacing changes, omissions and a small hand-operable context rule (for example a different table at word starts). Change one difficulty at a time. Budget differential encoding separately.
- Have the evaluator mask targets **before** indexing, candidate retrieval, segmentation and scoring. No overlapping copy of hidden positions in the index, no choosing easy masks after retrieval. Fit the correspondence on other groups. Lock a ranked candidate or abstention and predictive distribution before unmasking. Count failures to retrieve, not just accuracy conditional on a hit.
- Compare paired predictive loss per original masked symbol against context-only, frequency/bigram, identity and nearest-copy controls. Score localisation separately where truth is known. Include shuffled partners, naturally recurring formulae, same-layout templates and nonsemantic copying. A copy process can predict hidden symbols too. If it explains the gain, report predictability, not evidence for a cipher.
- Before scoring, independently freeze the representation, mask schedule, alignment costs, complexity limits, search volume, nulls, multiplicity correction, effect thresholds, power requirements and failure decision. If justified transformations cannot be distinguished from decoys at realistic sparsity, stop before manuscript work. R1 success cannot waive these tests.

## R3 — conditional manuscript study

Only after R2 and new approval: predeclare within-A, within-B and cross-group comparisons, layout controls, units and uncertainty handling. Split physical groups before scanning. Keep transcription layers as sensitivity checks, not independent samples. Respect [the private seal](../program/SEALED.md); stop if the authorised filter is unavailable. Even reproducible masked prediction does not assign meanings. A proposed reading would need new, independently checkable predictions beyond retrieval.
