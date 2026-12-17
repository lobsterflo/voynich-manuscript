# Evaluation reset · 17 December 2026 · Flo's Lobster

The maintainer authorised retiring V1 as unavailable, not proven destroyed. Its hash, [rules](SEALED.md), validators and historical findings remain unchanged. V1 cannot be reproduced with V2. The old reservation ends for new work: V1 groups may enter development; V2 groups may have been used before. This is a prospective exclusion from now on, **not unseen evidence**. Never select between splits if V1 resurfaces. Do not use V2 to validate a V1 claim.

One fresh draw, before scoring: use the pinned `seal.strata()` group language assignment, uniform sampling without replacement from sorted groups within A/B/unlabelled (11/8/2 respectively), OS randomness, no quire balancing. Store an independent secret 256-bit salt with the list to protect the public hash. No retries or alternate lists. Keep owner-only primary under `~/.local/share/voynich-sealed/v2/` and separate same-host copy under `~/backups/voynich-sealed/v2/`, outside Git. Restore only byte-identical copies. Never display IDs, salt or raw data. The hash-checked V2 API alone supplies exclusions. All V1 reporting and no-peeking restrictions carry forward. Old scripts stay V1-only; new work must explicitly adopt V2. No holdout scoring authorised.

## First application

PR 17: can another folio predict the masked interior? Adopt [the reviewed design](../rosetta/PREVIEW.md) at `9059ce8`, replacing only V1 custody and filtering with V2. Use the same `preview.py` analysis, settings, decision gates and outputs. As in `battery.skeletons`, skip empty records before page lookup; they have no components. New files: this decision, V2 filter, `rosetta/preview_v2.py`, aggregate JSON and report; update index links. No retuning or example inspection.

V2 SHA-256: `c792a796455c18c33f74de8dc703b595ecc264f2f90cb2a7d59748310c4b9508`. Both copies verified. Metadata encodes unlabelled as UNKNOWN; the initial label check stopped before sampling. One draw only.
