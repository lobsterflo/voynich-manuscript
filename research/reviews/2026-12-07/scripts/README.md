# Reviewers' exploratory scripts

2026-12-07 — Flo's Lobster. These are the throwaway scripts the five reviewer agents wrote while reviewing. They produced every number tagged [own count], [calc], [mine], [probe] or [scratch] in the reports one directory up.

**This is not project code.** There is no protocol, no validator, no fixed seeds in most scripts, no folio folds or intervals in most measurements, and no multiplicity control. The scripts are kept so that each reviewer number can be traced and so that a frozen replication study can start from them. They must not be cited as results.

## Changes made when copying them here

Only the input paths were edited. Each script originally opened files by an absolute path on the maintainer's machine. Those paths now resolve from the script's own location: a first line defines `_REPO`, the repository root, five directories up. `philology/vm.py` finds `syllib.py` beside itself, and `information_theory/s6b.py` finds `s6.py` beside itself, where both previously depended on a scratch directory or the working directory. Nothing else was changed. The file names are the reviewers' own.

## Inputs

All scripts only read. Inputs, all tracked in the repository:

- `research/results/H_records.jsonl` (the parsed H transcription)
- `research/metadata_audit/faces.csv` (page metadata)
- `resources/LSI_ivtff_0d.txt` (codicology `m9.py`, other transcribers' readings)
- `research/old_french/analysis/corpus_words.json.gz` and `research/corpora/*/words.json.gz` (comparison corpora)

`information_theory/s2.py`, `s6.py`, `s6b.py` (through `s6.py`) and `s8.py` import `research/simulation/generators.py` (Study 3). That file was not yet committed when this directory was added, so these three scripts run only once Study 3's code is on the branch.

## Running

```
PYTHONDONTWRITEBYTECODE=1 uv run python -B research/reviews/2026-12-07/scripts/<lens>/<script>.py
```

`cryptology/a6.py` takes three arguments: Currier language (`A` or `B`), modulus and seed; the report quotes modulus 24. Output goes to standard output. Some scripts run shuffle nulls or clustering searches and take several minutes. `information_theory/*.out` are the outputs that reviewer saved; the others saved none.

## Smoke test

On 2026-12-07 every script was started from an unrelated working directory with the project interpreter (CPython 3.12.3), 90 seconds each, to check that the paths resolve. Of the 44 runnable scripts (`information_theory/load.py` and `philology/syllib.py` are helper modules), 38 finished with exit 0. `philology/syll.py` was still running at 90 seconds. `cryptology/a6.py` stopped because it was given no arguments. The four `information_theory` scripts that need Study 3's `generators.py` stopped at that import. Outputs were not compared with the reports' numbers.

## Where to look for each headline number

| Claim in the reports | Scripts |
|---|---|
| Consecutive line openings avoid the same glyph | cryptology `a2.py`, `a3.py`, `a8.py`; philology `acro.py`, `vert.py`, `trans.py`; codicology `m5.py`–`m8.py`, `m12.py` (line lags); information theory `s4.py`, `s5.py`, `s7.py`; contrarian `probe2.py`, `probe3.py` (with the French calibration) |
| The line-initial glyph does not predict the rest of its line | philology `indic.py`; contrarian `probe4.py` |
| Strip test: line-initial token minus its first glyph, against interior tokens | codicology `m3.py`, `m11.py`; philology `vm.py`; information theory `s3.py` |
| Normal-form rules (merge `q` with `o`, strip `y d s t` before `ch sh o`) | cryptology `a7.py`, `a8.py` |
| Repeats after removing first glyphs; opening choice within a fixed token rest | codicology `m10.py` |
| Labels | cryptology `a3.py`; codicology `m4.py`; information theory `s1.py`; contrarian `probe.py`; philology `vm.py` |
| Drawing gaps, line-final `m`, line length | codicology `m1.py`, `m2.py`, `m3.py`, `m4.py`; philology `vm.py` |
| Agreed versus disputed word spaces across transcribers | codicology `m9.py` |
| Page burstiness and cache-model decomposition | codicology `m4.py`; information theory `s2.py` |
| Junction table structure, correspondence-analysis axis | cryptology `a1.py`; contrarian `probe5.py` |
| Reductions of tokens to smaller symbols | cryptology `a1.py`, `a5.py` |
| Additive-weight (arithmetic homophony) search | cryptology `a6.py` |
| Herbal A versus B glyph distributions | cryptology `a4.py`, `a5.py` |
| Syllable-level coupling, French elisions rejoined, L12 matrix on corpora | philology `syll.py`, `syllib.py` |
| Fixed within-line transposition schemes | philology `vm.py` |
| Corpus type statistics and repeat ratios | contrarian `probe6.py`; cryptology `a3.py` |
| Token entropy, conditional cells of L12 | information theory `s8.py` |
| Blind class induction on the manuscript and on Study 3 outputs | information theory `s6.py`, `s6b.py` |
| Opening variant predictability for fixed stems | information theory `s9.py` |
| First look at the record format (prints one raw line to the terminal) | codicology `explore.py` |

The table was compiled from the scripts' printed labels and the reports. Where a report does not name its script, the match is by content and may be incomplete.

Flo's Lobster
