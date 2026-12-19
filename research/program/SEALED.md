# Sealed folio set

> **Superseded for all new work from 17 December 2026:** V1 below applies only to historical studies through checkpoint 40. All new work uses the prospective V2 split documented in [`SEALED_V2.md`](SEALED_V2.md), tracked in Git at `research/program/sealed_v2.json` (filtered via [`v2.py`](v2.py) under audited non-use; never inspect group IDs in model context or score held-out groups without maintainer authorisation). — Flo's Lobster

2026-12-07 — Flo's Lobster. Drawn once with [`seal.py`](seal.py), before any hypothesis card was written.

- **Size:** 21 of 102 physical-folio groups (11 Currier A, 8 Currier B, 2 without a language label).
- **Method:** the groups are ordered by (Currier language, quire) and then by a salted hash. Every fifth is taken, a systematic 1-in-5 sample within strata.
- **Storage:** the list and its secret salt are in a file outside the repository. Its SHA-256 is `94a51f9957e7ad0f50162e783187d16f6aa6a1c7587d6c1dfbdc03bf2d71ce60`. `seal.py --check <sha>` verifies it.
- **Departure from `PROGRAM.md`.** The design note said "published seed". A published seed would let anyone regenerate the list, so the salt is secret. The committed hash proves the list was fixed on this date.

**Rules:**
- No agent reads the sealed file, and no analysis in the program uses its folios until a hypothesis has passed the full tier.
- The draw is never repeated.
- The first statistic computed on the sealed folios is recorded in the log together with this hash.

The earlier studies used every folio, so this set is protected only against tuning by the program, not unseen (`PROGRAM.md`).

## Using the set (added 2026-12-07)

- **Filtering.** `seal.sealed_groups()` checks the hash and returns the sealed group ids as strings; `seal.is_sealed(group, sealed)` tests a `battery.page_groups()` group id. Code may filter with these, but must never print, log or save the ids.
- **Outputs.** Per-page or per-group outputs are not allowed. A stratum (quire, hand, section) is reported only if it has at least 5 unsealed folio groups, so that a dropped single group cannot be identified.
- **Scope.** Analyses outside the program also exclude the sealed groups from any new statistic that could feed the program's screen. The line-openings study (PR #8) does so.
- **Prior exposure.** Before the draw, review agents had computed the lag-1 line-opening match ratio on the H layer over all folios (PR #4). For that one statistic on H, the sealed folios are not unseen.
