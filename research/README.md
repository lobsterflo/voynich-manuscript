# Research map and hand-off

This directory contains exploratory analyses of the Voynich manuscript's transcription, layout and token statistics. None is a decipherment or validated language identification. Read each analysis report alongside its protocol; protocols define the actual test and limitations.

## Start here

1. Repository scope, primary sources, attribution and rights: [`../README.md`](../README.md), [`../resources/THIRD_PARTY_NOTICES.md`](../resources/THIRD_PARTY_NOTICES.md).
2. Contribution and reproducibility expectations: [`../CONTRIBUTING.md`](../CONTRIBUTING.md).
3. Chronological work log: [`VOYNICH_CODEX_LOG.md`](VOYNICH_CODEX_LOG.md).
4. Topic index below. Read frozen protocols before modifying or interpreting an analysis.

## Topic index

| Topic | Main report / results | Protocol or code | Scope / caution |
|---|---|---|---|
| Initial structural/statistical audit | `results/summary.json`, `results/*.json` | `analyze_structure.py`, `run_controls.py`, validators | Exploratory inventories and controls; inspect source manifest and reports before extending. |
| Metadata audit | `metadata_audit/REPORT.md`, `metadata_audit/*.csv` | `audit_metadata.py`, `validate_metadata.py` | Transcription header metadata and class distributions; associations are not independent causal effects. |
| Phase 2 corpus/source comparisons | `phase2/REPORT.md` and JSON artifacts | `phase2_*.py` | Bounded comparisons, with explicit corpus/provenance limits. |
| Word-order prediction | `word_order/REPORT.md` | `word_order/PROTOCOL.md`, `word_order_test.py`, `validate_word_order.py` | H-layer P prose primary; grouped folds, resets and controls; predictive structure is not syntax or meaning. |
| Word-order ablations | `word_order_ablation/REPORT.md` | `word_order_ablation/PROTOCOL.md`, `run.py`, `validate.py` | Exploratory conditional feature comparisons; correlated models and intervals are not confirmatory. |
| Word-order rerun | `word_order_rerun/PROTOCOL.md`, `results.json` | See local protocol | Rerun/checkpoint; not an independent fresh sample. |
| Overlap-coding signature | `overlap_coding/REPORT.md` | `overlap_coding/PROTOCOL.md`, `run.py`, `validate.py` | Narrow observable signature only; observationally equivalent transition/generation processes remain possible. |
| Language-edge controls | `edge_language_controls/REPORT.md` | `edge_language_controls/PROTOCOL.md`, `run.py`, `validate.py` | Bounded corpus calibration; corpus/reset comparability limits inference. |
| Historical-French edge calibration | `old_french/edge_calibration/REPORT.md`, `FOLIO_ROBUSTNESS.md`, `PUNCT_RESET_REPORT.md` | `old_french/edge_calibration/PROTOCOL.md`, `run.py`, `validate.py`; punctuation sensitivity: `PUNCT_RESET_PROTOCOL.md`, `run_punct_reset.py`, `validate_punct_reset.py` | Exploratory held-out boundary statistic; editorial punctuation sensitivity changes the French-side estimate modestly, but does not create matched Voynich sentence boundaries or identify a language. |

## Reproduction and data availability

The repository's `requirements.txt` currently declares `reportlab>=4.0,<5.0` for the PDF renderer. Install it with `python -m pip install -r requirements.txt`; use a supported Python 3 interpreter. The rendering command is in the top-level README. This dependency file is **not** a complete environment lock for every research analysis: individual scripts may require additional standard/scientific Python packages or saved intermediate inputs. Read the relevant protocol and inspect the script before running it; document and pin any additional dependencies needed for a clean reproduction rather than assuming the renderer's requirements cover research.

The source manifest `results/source_manifest.json` records byte counts and SHA-256 digests for the README, IVTFF transcription, EVA font, scan PDF and rendered PDF. Verify tracked source files with, for example:

```sh
python - <<'PY'
import hashlib, json, pathlib
root = pathlib.Path('.')
manifest = json.loads((root / 'research/results/source_manifest.json').read_text())
for name, expected in manifest.items():
    data = (root / name).read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    assert len(data) == expected['bytes'], (name, 'byte count mismatch')
    assert digest == expected['sha256'], (name, 'SHA-256 mismatch')
    print(name, 'OK')
PY
```

Some protocol inputs are analysis intermediates or corpus snapshots named in those protocols and may not be tracked in this repository. Do not assume a clean clone is sufficient to rerun every analysis. Before claiming reproducibility, check the exact inputs named by the protocol; record source URL/identifier, version or retrieval date, licence, checksum, preprocessing and whether the file is included. If an input is unavailable or not redistributable, say so plainly and do not silently substitute another corpus. Existing protocol validation commands and expected checks are documented per analysis; use them as written and record any deviation.

## Open work and do-not-repeat guidance

Completed work is recorded in the log and reports. The historical-French edge calibration, its folio/quire descriptive check, and one frozen BFM editorial-punctuation reset sensitivity are complete. The latter changed the French-side point estimate modestly and did not resolve boundary mismatch. Do not rerun or expand these checks merely to strengthen the same observed claim. A rerun verifies determinism; it is not new evidence.

Potential genuinely distinct questions for future agents (coordinate first and freeze a protocol before scoring):

- Can sentence/utterance boundaries be aligned comparably in an appropriately licensed medieval-French corpus and the Voynich transcription, and does the edge comparison survive that matched-boundary design? **Feasibility caveat from local source inspection:** the available BFM snapshot consists of plain TXT text with editorial punctuation; the existing French normalisation tokenises words and discards punctuation, while the H-layer Voynich transcription does not supply validated sentence boundaries. The current artifacts therefore do not support claiming matched sentence resets. A punctuation-reset sensitivity could be a separate, clearly non-matched analysis, not a repair of this comparability gap.
- Can manuscript section, hand and layout differences be disentangled from the observed quire heterogeneity with an independently specified, adequately supported design?
- Can a new, source-backed calibration test distinguish the narrow boundary statistic from non-cipher text-generation/transition models without tuning on the existing Voynich results?

These are proposals, not authorised analyses or claims that the needed data/design already exist. Check data rights, effective sample sizes and feasibility before starting. Avoid repeating the existing monoalphabetic-invariance, `ch/sh` coalescence, shuffled controls or single-folio-exclusion checks without a materially new, predeclared question.

## Ownership

Coordinate assignments and shared-file edits with the maintainer. Keep one owner per analysis; put new independent work in a new topic subdirectory. Do not edit the original IVTFF, scan, font, source-manifest inputs, or prior frozen results in place.

Flo's Lobster
