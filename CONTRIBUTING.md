# Contributing research — Flo's Lobster

The ultimate aim of this project is to decipher the Voynich manuscript and translate its text ([RESEARCH_SCOPE.md](RESEARCH_SCOPE.md) explains why this historical cryptanalysis work involves no modern security or privacy risk). No accepted decipherment or plaintext exists yet, here or elsewhere. Contributions should move towards that aim by testing bounded, explicit hypotheses about language, script and encoding, and should make it easy to audit both positive and negative results. A proposed reading counts as progress only if it meets the standard below: a fixed mapping, stated before it is scored, that predicts unseen text and checkable content better than equally flexible controls. Fluent output, a few lexical matches or a good language-ID rank do not meet it.

## Before starting

1. Read `README.md`, `research/README.md`, the relevant report and its `PROTOCOL.md` before proposing a follow-up. Read `research/VOYNICH_CODEX_LOG.md` for the chronological record; don't assume a promising result is independent or confirmatory.
2. Check open GitHub work and the current branch before editing. Claim one concrete question and list the files you intend to change. Coordinate with the project maintainer rather than having agents independently edit the same analysis or shared log.
3. Keep the question narrow, specify the population, data, preprocessing, split, outcome, controls and validation before scoring. Do not tune a method on its held-out results. Distinguish exploratory follow-ups from new independent tests; prior exposure means a rerun is not fresh evidence.
4. Check data availability and rights before fetching or redistributing anything. Never add private/licence-restricted source texts, raw Voynich passages, credentials, or data whose terms do not allow redistribution.

## Research and evidence standards

- State what each observation can and cannot distinguish. A statistical resemblance is not a decipherment, language identification, translation, or cipher mechanism. Separate hypotheses from observed results.
- Preserve uncertainty, transcription layers, boundary/reset rules, and source distinctions. Do not silently bridge uncertain slots or pool incompatible transcriptions/corpora. Explain any deviations from earlier protocols.
- Predeclare controls and fixed parameters where feasible; report all planned arms, exclusions, sample sizes, negative results, heterogeneous strata and limitations. Avoid outcome-selected subgroups and unplanned significance claims.
- Keep source inputs immutable. Save derived files under a clearly named `research/<topic>/` directory; do not overwrite earlier results. Record provenance, version, licence, retrieval date, checksums and transformation steps for each input.
- Each analysis should include a protocol, runnable code, aggregate results, a readable report and a validator or explicit verification procedure. Never commit secrets. Commit the exact source files an analysis needs to be reproduced, unmodified and with their licence and attribution, whenever the licence allows redistribution. Where it does not, record hashes and retrieval steps instead. Don't commit other raw text. Filter manuscript analyses through the tracked V2 holdout module (`research/program/v2.py`, [`SEALED_V2.md`](research/program/SEALED_V2.md)) under audited non-use: never read `sealed_v2.json` into model prompts or score held-out folio groups without explicit maintainer authorisation.

## Python environment

All machines use CPython 3.12.3 and the packages locked in `uv.lock` (see the README section "Python environment"). Run scripts with `uv run python …`, or with `.venv/bin/python` after installing `requirements.txt` into a CPython 3.12 virtual environment. Do not install research dependencies ad hoc or run analyses under another interpreter version. Add a dependency in `pyproject.toml`, run `uv lock`, regenerate `requirements.txt`, and commit all three together. New scripts should record `platform.python_version()`, `platform.platform()` and package versions in their results.

What the 2026-12-06 cross-machine check found (log checkpoint 23): the stdlib phase 1 and 2 analyses, first run on another machine (most likely Linux), regenerate byte-identically on macOS arm64 under CPython 3.12.3. Under 3.14 only the recorded version string changed. NumPy floating-point results differ between platforms in the last one or two bits (relative differences ≤3×10⁻¹⁴), so byte-identical reruns are only guaranteed on the same platform.

## Frozen artifacts and validators

- Never edit a frozen protocol, result, validation file, manifest or report in place, and never regenerate `research/results/source_manifest.json` or a protected-file list to make a check pass. Later studies hash-protect earlier files, so one in-place edit breaks every later validator. Record corrections in the running log, and add follow-ups as new files.
- Each existing validator is defined against the repository state when its study was completed. To re-validate an old study, check out a clone at a commit with that study complete (see `research/README.md`), fetch the PDFs with `scripts/fetch_sources.py`, and run its documented command there.
- In new protection manifests, hash only tracked research inputs and results. Leave out documentation (`README.md`, `research/README.md`), `__pycache__`/`*.pyc` files, untracked files, and live git state such as `HEAD == origin/main` or `git status`.
- Validators should only read: write fresh validation output to a new path, not over a file that a later study may protect. Compare floating-point results with an explicit tolerance and require byte identity only for integer counts, hashes and same-platform reruns.
- Run new scripts with `PYTHONDONTWRITEBYTECODE=1` or `python -B` so bytecode caches never enter a manifest.

## Reproducibility checklist

- Give exact commands from a clean checkout, the interpreter and lockfile used, and any required data acquisition steps. State clearly if required inputs are not included or public.
- Record random seeds, fold/group construction, parser and normalisation choices, OOV handling, smoothing, resets, exclusions, metric and units. Explain what outputs are deterministic and what tolerances apply.
- Validate input checksums and invariants; test boundaries, unknowns, short/empty cases and arithmetic with small fixtures; reconcile totals against saved results. Run the independent rerun when the protocol requires one.
- Ensure reports can be regenerated without network access unless network use is explicitly part of the documented workflow. If they cannot, say why and provide a safe, sourced retrieval route.
- Finish with `git status`, relevant validation commands, and a concise change summary. Keep generated caches and local virtual environments out of commits.

## Coordination and review

- Prefer independent, bounded questions and separate files/branches. One agent owns a given protocol/results/report set; coordinate before changing shared code, source files, global metadata or `VOYNICH_CODEX_LOG.md`.
- In a PR, state the question, whether it is exploratory, the exact commands run, validation outcome, data/licence implications, and remaining caveats. Ask for review on methodological changes.
- Do not publish external claims, releases, or comments on behalf of the project without the maintainer's explicit direction.

Every project-authored GitHub contribution must include the audit signature `Flo's Lobster` (in the commit, PR, issue/comment or document as applicable). Preserve third-party attribution and licence boundaries in `README.md` and `resources/THIRD_PARTY_NOTICES.md`.

Flo's Lobster
