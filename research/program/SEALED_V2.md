# Evaluation reset · 17 December 2026 · Flo's Lobster

The maintainer authorised retiring V1 as unavailable, not proven destroyed. Its hash, [rules](SEALED.md), validators and historical findings remain unchanged. V1 cannot be reproduced with V2. The old reservation ends for new work: V1 groups may enter development; V2 groups may have been used before. This is a prospective exclusion from now on, **not unseen evidence**. Never select between splits if V1 resurfaces. Do not use V2 to validate a V1 claim.

One fresh draw, before scoring: use the pinned `seal.strata()` group language assignment, uniform sampling without replacement from sorted groups within A/B/unlabelled (11/8/2 respectively), OS randomness, no quire balancing. Store an independent secret 256-bit salt with the list to protect the public hash. No retries or alternate lists. Keep owner-only primary under `~/.local/share/voynich-sealed/v2/` and separate same-host copy under `~/backups/voynich-sealed/v2/`, outside Git. Restore only byte-identical copies. Never display IDs, salt or raw data. The hash-checked V2 API alone supplies exclusions. All V1 reporting and no-peeking restrictions carry forward. Old scripts stay V1-only; new work must explicitly adopt V2. No holdout scoring authorised.

## First application

PR 17: can another folio predict the masked interior? Adopt [the reviewed design](../rosetta/PREVIEW.md) at `9059ce8`, replacing only V1 custody and filtering with V2. Use the same `preview.py` analysis, settings, decision gates and outputs. As in `battery.skeletons`, skip empty records before page lookup; they have no components. New files: this decision, V2 filter, `rosetta/preview_v2.py`, aggregate JSON and report; update index links. No retuning or example inspection.

V2 SHA-256: `c792a796455c18c33f74de8dc703b595ecc264f2f90cb2a7d59748310c4b9508`. Both copies verified. Metadata encodes unlabelled as UNKNOWN; the initial label check stopped before sampling. One draw only.

## Repository storage amendment · 19 December 2026 · Flo's Lobster

**Maintainer decision (19 December 2026):** commit the exact V2 exclusion file (`c792a796455c18c33f74de8dc703b595ecc264f2f90cb2a7d59748310c4b9508`) in Git at [`sealed_v2.json`](sealed_v2.json) so multi-agent and cross-machine checkouts can run V2 development analyses reproducibly without risking another lost-file reset like V1. The original 17 December paragraphs above remain as the historical draw record; the rules below supersede out-of-Git file secrecy from this commit onward.

- **Public split, audited non-use.** Holdout integrity now rests on pre-registered commits, code review and strict non-use rather than hiding the file outside Git:
  1. **Never inspect `sealed_v2.json` directly in model context.** Agents and contributors must not `cat`, read, print or paste the group IDs in `sealed_v2.json`. Filter exclusively in code via [`v2.py`](v2.py) (`v2.sealed_groups()`, `v2.is_sealed()`).
  2. **No holdout scoring or peeking.** Never read, tune on or score held-out folio groups during exploration or development. Holdout groups may be scored only once, under explicit maintainer authorisation, for the preregistered confirmation test ([`../STRATEGY.md`](../STRATEGY.md) Step 7).
  3. **Backwards compatibility with hash-pinned scripts.** Completed studies from 17–19 December 2026 (`Rosetta`, `D1`, `D3`, `M1`–`V0`) pin the SHA-256 of [`seal_v2.py`](seal_v2.py) (`a0125fa6...`), which reads `~/.local/share/voynich-sealed/v2/sealed.json` with mode `0600`. Leave `seal_v2.py` unchanged; on any fresh machine or container, run `.venv/bin/python -I -B research/program/v2.py --install` once to populate that path from `sealed_v2.json`. New studies import `v2.py` directly.
  4. **Anti-reconstruction suppression relaxed; statistical floors retained.** Suppressing small stratum counts solely to prevent reconstructing which 21 groups were dropped is no longer required for secrecy, though minimum group counts needed for statistical stability (or frozen in earlier protocols) remain in effect.
