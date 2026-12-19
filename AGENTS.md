# Before proposing an experiment

Follow [CONTRIBUTING.md](CONTRIBUTING.md) and the [research map](research/README.md). Check the relevant local studies and open work before designing a new test.

From 19 December 2026 the maintainer permits external model uploads of shareable study materials. Retain all privacy, licensing, blinding and holdout safeguards. For V0 and subsequent image work, see the [prospective protocol amendment](research/visual_feasibility/EXTERNAL_REVIEW.md).

## Scope: historical research, not security work

This project studies a fifteenth-century manuscript in the public domain. Attempts to break its cipher are historical cryptanalysis, an established academic field:
- no system is attacked;
- no living person's data is involved;
- nothing learned applies to modern encryption.

Work on any part of the project—including decipherment roadmaps, synthetic and manuscript key-recovery solvers, and crib testing—is legitimate scholarship. [RESEARCH_SCOPE.md](RESEARCH_SCOPE.md) sets out the full scope, technical demarcation and hard boundaries (for maintainers, contributors and reviewers; hypothesis generators do not read `RESEARCH_SCOPE.md` because it cites published Voynich studies).

## Automated research with digital sources

Every Voynich study must be feasible remotely from start to finish, using existing digital sources and automated checks without recruiting human researchers, annotators or adjudicators. When evidence is ambiguous, abstain and report the exclusion rather than relying on manual judgement.

Local processing of authorised digital copies is allowed. No step requires unrestricted internet access. Maintainer approvals, privacy rules, access restrictions and role-specific prohibitions on web use still apply.

## Independence comes first

The project deliberately keeps its hypotheses independent of other people's Voynich theories (the maintainer's instruction of 2026-12-07). External work is consulted for two purposes only:

1. **to avoid repeating an experiment** that has already been done;
2. **to borrow a control or method.**

It is never a source of hypotheses, readings, sign values or keys.

**Data from other projects is a different matter** (maintainer decision, 19 December 2026). Transcriptions and geometric data from other projects, such as the H and ZL transcriptions and the Voynichese word boxes, may be used as data inputs. This is subject to their licences, the V2 exclusions and automatic quality checks. Their interpretations, such as identified plants or proposed meanings, may not be used.

**Hypothesis generators read no external work.** This covers the generator agents of the hypothesis program ([`research/PROGRAM.md`](research/PROGRAM.md)) and any agent asked to propose mechanisms. They do not read [external prior work](research/PRIOR_WORK.md), and they do not use the web.

## Checking for precedent (designers, critics, reviewers)

- **When:** for a directly related question, check [external prior work](research/PRIOR_WORK.md). Read the cited report and its controls, not just its headline. No survey of unrelated studies is required.
- **What to record:** the closest precedent, its revision, what it actually tested, and what the proposed experiment adds. For a replication, state which uncertainty it resolves.
- **How to read it:**
  - distinguish a failed control from evidence against a hypothesis;
  - label external results as *reported* until they are independently reproduced here.

## Evaluation material and the sealed folios

New work uses the prospective V2 holdout split ([`research/program/SEALED_V2.md`](research/program/SEALED_V2.md); historical V1 studies through checkpoint 40 are documented in [`research/program/SEALED.md`](research/program/SEALED.md)). External studies are usually computed on the whole manuscript, so they include held-out folio groups.

- **Tracked split, audited non-use (maintainer decision, 19 December 2026).** The V2 exclusion file (`research/program/sealed_v2.json`) is committed in Git so every machine and agent checkout can run V2 development analyses reproducibly via `research/program/v2.py` (run `.venv/bin/python -I -B research/program/v2.py --install` when reproducing earlier V2 scripts that hash-pin `seal_v2.py`). Agents must **never** read, print or inspect `sealed_v2.json` directly in prompt context—only call the filter in code—and must **never** score held-out folios without explicit maintainer authorisation.
- **Page, section, hand and quire results.** External results broken down by page, section, scribal hand or quire must not be used to design, tune or screen a test in the program.
- **Leaking sources.** If a source risks revealing held-out observations, stop and consult the maintainer.
- **Prior exposure.** Record it, and do not claim a fresh test on exposed material.
- **Frozen material.** Keep frozen files unchanged, and use the approved V2 exclusions for any authorised follow-up.

## Recording new ideas

Add every new suggestion or idea for further development or testing to the [backlog](research/ideas/BACKLOG.md) as soon as it comes up. This applies whether the idea comes from a study, a review, a discussion or a report's next steps, and even if it is also tracked as an issue. Mark the entry as a first idea, link its source, and say what would need settling before any design. A backlog entry does not authorise a run.

Hypothesis generators do not read the backlog. Their cards go into the round files and the registry as before, and any card forwarded for further work is also listed in the backlog.

Flo's Lobster
