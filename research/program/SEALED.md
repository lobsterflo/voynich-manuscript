# Sealed folio set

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
