# Target values on V2 development groups · protocol

19 December 2026 · Flo's Lobster

**What this is:** strategy Step 0's to-do ([STRATEGY.md](../STRATEGY.md)). The manuscript values that Study 3.5 will target must be computed on V2 development groups only. The earlier values were computed on all folios (Study 3) or on the V1 split (checkpoint 37), and both include groups now held out under V2 ([SEALED_V2.md](../program/SEALED_V2.md)).

This is a recomputation of existing statistics with unchanged estimators, not a new test. It changes no earlier result. Frozen before computing.

## Statistics

1. **Study 3's manuscript targets** ([simulation/PROTOCOL.md](../simulation/PROTOCOL.md)), for strata A and B:
   - the 8 fit statistics, from `score.fit`;
   - the 19 held-out components, from `score.heldout` with Study 3's seed 32061408;
   - the line-length mean and standard deviation, from `score.line_lengths`.

   All three come from `research/simulation/score.py`, unchanged. The input is `battery.skeletons('eva')`, unchanged, restricted to lines whose folio group is not held out under V2.
2. **Checkpoint 37's primary line-opening statistics** ([line_openings/PROTOCOL.md](../line_openings/PROTOCOL.md)) for A and B: the lag-1 ratio R with its bootstrap interval, α, and the permutation p. They are computed by the unchanged functions `stratum_paras`, `names_of` and `core` in `research/line_openings/run.py`. The only change is the loader's page filter: a page is open if its folio group exists and is not held out under V2.
3. **C1 and U2 calibration statistics.** These were already computed on V2 development groups ([context_choice](../context_choice/README.md), [productive_units](../productive_units/README.md)), so they are cited, not recomputed.

## Rules

- The V2 filter is used only through [`program/v2.py`](../program/v2.py). The held-out group list is never printed, and no held-out folio is scored.
- Results are aggregate only: no page or group outputs. Strata must keep at least five development groups.
- Comparisons with the original values are descriptive. Nothing is tuned.
- The run uses the locked environment (CPython 3.12.3, NumPy 2.4.6) and is repeated twice for a byte-identical check. A read-only validator recomputes the output's arithmetic and hashes.

Flo's Lobster
