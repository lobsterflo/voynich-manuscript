# Research map and hand-off

**Prospective evaluation reset:** [V2 exclusions](program/SEALED_V2.md) apply to new work from 17 December 2026 (`program/sealed_v2.json` tracked in Git from 19 December 2026 under audited non-use: filter via `program/v2.py` without reading group IDs into prompts, and run `.venv/bin/python -I -B research/program/v2.py --install` before reproducing earlier `seal_v2.py` runs). Historical studies retain their original splits. — Flo's Lobster

**Programme synthesis and strategy (adopted 19 December 2026):** [`STRATEGY.md`](STRATEGY.md) synthesises the cumulative constraints across checkpoints 1–40 and merged studies `#19`–`#29`, identifies the surviving cipher/encoding architectures, and sets out the 8-step gated roadmap the maintainer adopted on 19 December 2026 (controller/designer reference, not generator input). — Flo's Lobster

The research aims at deciphering the Voynich manuscript and translating its text. The analyses here are steps towards that aim. They measure the structure of the transcription and layout, and test specific language and encoding hypotheses against held-out text. None of them is a decipherment, a translation or a validated language identification. Read each report alongside its protocol: the protocol defines the actual test and its limits.

## Start here

1. Repository scope, primary sources, attribution, rights and the Python environment: [`../README.md`](../README.md), [`../resources/THIRD_PARTY_NOTICES.md`](../resources/THIRD_PARTY_NOTICES.md).
2. Contribution, environment and frozen-artifact rules: [`../CONTRIBUTING.md`](../CONTRIBUTING.md).
3. Chronological work log, append-only: [`VOYNICH_CODEX_LOG.md`](VOYNICH_CODEX_LOG.md). The checkpoint column below points into it.
4. Topic index below. Read frozen protocols before modifying or interpreting an analysis.
5. Proposed next phase (French-encoding hypotheses with equal-flexibility controls): [`PLAN.md`](PLAN.md).
6. [Five follow-up proposals](ideas/FOLLOW_UPS.md) build on the stars studies in checkpoints 33–35 and the [external source checks](VOYNICH_CODEX_LOG.md#2026-12-07-external-source-checks).
7. One-page summary of established measurements, with sources: [`program/LEDGER.md`](program/LEDGER.md). Design note for the multi-agent hypothesis program: [`PROGRAM.md`](PROGRAM.md). Round 1 has run (checkpoints 38 and 40; files in [`program/rounds/01/`](program/rounds/01/)).
8. [Blue-sky research directions](ideas/blue_sky/README.md): speculative, testable ideas kept apart from completed studies. See individual statuses. [Idea 03](differential/README.md) is parked: [D1](differential/D1_RESULTS.md) found no predictive lead with prior edit shape; [D2](differential/D2_RESULTS.md) stopped at calibration; [D3](differential/POSITION_RESULTS.md) found no shared-prefix prediction gain over frequency and target length; idea 04 has exploratory results.
9. **[Internal Rosetta Stone parked](rosetta/CLOSE.md)**: [second preview](rosetta/SECOND_RESULTS.md) had zero coverage; [planted check](rosetta/PLANT.md) passed without a shared advantage. [Original R2a](rosetta/R2_PILOT.md): can a distant passage predict six hidden letters beyond context and copying? [Concept](rosetta/R2_CONCEPT.md) and [short-work diagnostics](rosetta/FEASIBILITY.md); [known-donor decoding](rosetta/DECODING.md) and [two encoded streams](rosetta/TWO_STREAMS.md) tested on exposed short works; [hidden-state check](rosetta/HIDDEN_STATES.md) failed without aligned training; [sparse learning curve](rosetta/SPARSE.md) assumes known pairs; [alignment stress test](rosetta/NOISE.md) distinguishes partial from exact recovery; [local repair](rosetta/REALIGN.md) works for offsets but not intact omission recovery; [200-candidate search](rosetta/BANK.md) tested against absent matches; [V2 development preview](rosetta/PREVIEW_V2.md): neither arm beats local context; [French template stress test](rosetta/TRANSFER_RESULTS.md) failed the false-link gate; [synthetic shared-rule comparison](rosetta/SHARED_RESULTS.md) passed at 16 symbols; original full pilot parked; [R1](rosetta/README.md) and [R1.5a](rosetta/R1_5A.md) deferred (blue-sky idea 04).
10. Separate [hypothesis programme round 2 outline](program/rounds/02/PROPOSAL.md), for discussion only.
11. [Multilingual pilot M1](multilingual/README.md): Hebrew, Arabic, matched Latin with and without vowels and historical European comparisons; [source inventory](multilingual/SOURCES.md).
12. [Matched lags M2](matched_lags/README.md): prefix peak but no consistent alternation — Flo's Lobster.
13. [Immediate-neighbour controls M3](neighbour_control/README.md): inconclusive residual — Flo's Lobster.
14. [Unit sensitivity U1](unit_sensitivity/README.md): BPE, span and fixed-target controls — Flo's Lobster.
15. [Unseen-word test U2](productive_units/README.md): familiar pieces, no distinctive predictive advantage — Flo's Lobster.
16. [Positional paths U3](position_paths/README.md): allowed spellings vs predictive loss — Flo's Lobster.
17. [Context choice C1](context_choice/README.md): two matched gaps, weak preference — Flo's Lobster.
18. [Digital image feasibility V0](visual_feasibility/README.md): no-human route, pairing gate failed — Flo's Lobster.
19. [Study 3.5 targets on V2 development groups](targets_v2/README.md): Study 3 and checkpoint 37 values recomputed with unchanged estimators (strategy Step 0) — Flo's Lobster.
20. [ZL re-check of the Currier B distance-two pattern](zl_lag2/README.md): robust to transcription (ZL +0.74 pp vs H +0.83 pp), stays descriptive — Flo's Lobster.
21. [Issue #9 count gate](line_alignment/README.md): word boxes show 307 shifted continuation-line pairs, but only 2 start under a different word than the line above's first — Flo's Lobster.
22. [Issue #9 two-cell study](line_alignment_cells/README.md): in Currier A, stacked restarts after drawings show no avoidance at the margin's strength (B uninformative); #9 parked with all line-opening mechanisms kept open ([#50](https://github.com/lobsterflo/voynich-manuscript/issues/50); exploratory) — Flo's Lobster.
23. [Solver ladder development record](ladder/DESIGN.md) and [genre corpus survey](corpora/GENRE_SURVEY.md) (strategy Steps 1–2): rungs 1–3 recover French in single development runs; not a result, and the evaluation is not frozen ([#44](https://github.com/lobsterflo/voynich-manuscript/pull/44)) — Flo's Lobster.
24. [Genre-matched plaintext panels](corpora/genre_panels/README.md) (strategy Step 1): nine languages with French primary, rebuilt deterministically from repository sources plus the Gutenberg *Viandier*; translation groups kept together across languages — Flo's Lobster.

## Topic index

| Log checkpoint | Topic | Main report / results | Protocol or code | Scope / caution |
|---|---|---|---|---|
| 1–3 | Blind visual notes, scan-to-transcription mapping | log; `results/scan_mapping.json` | `check_scans.py` (needs the scan PDF and PyMuPDF: `uv sync --group scans`) | Three hand-picked pages; layout evidence only. |
| 4–6 | Initial structural/statistical audit | `results/summary.json`, `results/controls.json`, `results/*.json` | `analyze_structure.py`, `run_controls.py` | Exploratory inventories and controls; the `p` line-start effect is mostly paragraph openings. |
| 7–11 | Phase 2 passage impressions and language comparisons | `phase2/REPORT.md` and JSON artifacts | `phase2_sample.py`, `phase2_references.py`, `phase2_compare.py` | Modern software-message corpora only; word-internal construction model ignores word order. |
| 12 | Advisory: no Voynich-only LLM fine-tuning; prioritise a scan reliability audit | log only | — | Recommendation, no new data. |
| 13 | Metadata identifiability audit | `metadata_audit/REPORT.md`, `metadata_audit/*.csv` | `audit_metadata.py`, `validate_metadata.py` | Section, hand and quire cannot be separated with inherited metadata. |
| 14–15 | Word-order prediction | `word_order/REPORT.md` | `word_order/PROTOCOL.md`, `word_order_test.py`, `validate_word_order.py`, `word_order_report.py`; rerun in `word_order_rerun/` | H-layer P prose; grouped folds, resets and controls; predictive structure is not syntax or meaning. |
| 16 | Word-order ablations | `word_order_ablation/REPORT.md` | `word_order_ablation/PROTOCOL.md`, `run.py`, `validate.py` | The previous word's final component carries most of the gain; exploratory, correlated models. |
| 17 | Overlap/stateful coding signature | `overlap_coding/REPORT.md` | `overlap_coding/PROTOCOL.md`, `run.py`, `validate.py` | Gain concentrated at the current word's first component; ordinary transition or generation processes can produce the same signature. |
| 18 | Language-edge controls (modern software messages) | `edge_language_controls/REPORT.md` | `edge_language_controls/PROTOCOL.md`, `run.py`, `validate.py` | Small reference set; nonspecificity calibration only. |
| 19 | Historical French: literal EVA and monoalphabetic substitution | `old_french/analysis/REPORT.md`, `STRATA.md` | `old_french/analysis/PROTOCOL.md`; `resume.py`, `evaluate_resume.py`, `report_resume.py`, `validate_resume.py` (see `RESUME_NOTE.md`) | Predeclared criterion failed in both encodings; mappings unstable. Syllabic, homophonic, expansion and stateful schemes untested. |
| 20 | French orthography sensitivity (i/j, u/v merged) | `old_french/orthography_sensitivity/REPORT.md` | `old_french/orthography_sensitivity/check.py` | Conditional post-hoc check on the checkpoint 19 keys; not independent evidence. |
| 21 | Historical-French edge calibration and folio robustness | `old_french/edge_calibration/REPORT.md`, `FOLIO_ROBUSTNESS.md` | `old_french/edge_calibration/PROTOCOL.md`, `run.py`, `validate.py` | Voynich edge gain ≈2.5× BFM French and invariant to one-to-one relabelling; strongly uneven across quires; boundaries not matched. |
| 22 | BFM punctuation-reset sensitivity | `old_french/edge_calibration/PUNCT_RESET_REPORT.md` | `PUNCT_RESET_PROTOCOL.md`, `run_punct_reset.py`, `validate_punct_reset.py` | French-side estimate moves +0.002 bits/token; Voynich boundaries still unmatched. |
| 23 | Repository maintenance: stated aim, Python environment, cross-machine validation audit | log; this file | `../pyproject.toml`, `../uv.lock`, `../scripts/fetch_sources.py` | No new analysis. |
| 24 | Study 1: edge effect by Currier language; French letter-level brackets | `currier_edge/REPORT.md`, `results.json` | `currier_edge/PROTOCOL.md`, `run.py`, `validate.py` | Exploratory. B ≈ 2.5× A within-language, also on herbal pages; hand nested in language. Voynich values lie between French word-level (0.064) and letter-level (0.539). |
| 25 | Study 2: signature battery (fit and held-out statistics) for Currier A and B | `signature/REPORT.md`, `results.json` | `signature/PROTOCOL.md`, `battery.py` (module for Study 3), `run.py`, `validate.py` | Descriptive targets. Strong line-start/end effects; no repeat avoidance; weak word-to-word dependence; rigid word construction. |
| 26 | Comparison corpora: Latin, German (ReF, ReM), Occitan | `corpora/README.md`, per-corpus `audit.json`, `LICENSE.md` | `corpora/fetch.py`, `prepare.py`, `normalize.py`, `validate.py` | Same normalisation and format as BFM; each directory keeps its source licence (CC BY-SA 4.0 or CC BY 4.0). Italian follows separately. |
| 27 | Study 2b: diagnostics from the independent hypotheses | `diagnostics/REPORT.md`, `results.json` | `diagnostics/PROTOCOL.md`, `run.py`, `validate.py` | Exploratory. Edge coupling vanishes across line breaks; line effects are edge-only; H2 and H8 rejected; small vertical copying signal in B. |
| 28 | Study 2c: is a state carried along each line? | `line_state/REPORT.md`, `results.json` | `line_state/PROTOCOL.md`, `run.py`, `validate.py` | Exploratory. Small distance-2 memory not mediated by the intervening word; lines cohere beyond neighbours; in B similarity skips the adjacent word; run-length signatures absent. |
| 29 | Study 2d: are Voynich tokens letters of a continuous plaintext? | `letter_stream/REPORT.md`, `results.json` | `letter_stream/PROTOCOL.md`, `run.py`, `validate.py` | Exploratory. Boundary signature present in B (half in A); French letters in word-aligned lines reproduce line-edge effects and the cross-line drop but couple 3–7× too strongly; Voynich token endings self-delimiting. |
| 30 | Study 2e: page counter, key period, A/B parametrisation | `key_structure/REPORT.md`, `results.json` | `key_structure/PROTOCOL.md`, `run.py`, `validate.py` | Exploratory. No page counter on glyphs, no periodic key block. Matched herbal A and B build words identically and differ only between words (edge coupling, repeats, space predictability). |
| 31 | Italian comparison corpus (Wikisource) | `corpora/italian_wikisource/SOURCE.md`, `audit.json` | `corpora/italian_wikisource/fetch.py`, `prepare.py` | 21 prose works, 1.25M words, CC BY-SA 4.0, revision-pinned; rebuild byte-identical. |
| 32 | Study 3: forward simulation of encoding families | `simulation/REPORT.md`, `results.json`, `runs.json.gz`, supplements | `simulation/PROTOCOL.md` (frozen at `941464a`), `generators.py`, `score.py`, `run.py`, `report.py`, `validate.py` | Exploratory. No family reproduces the signature; languages not separable (65%), so the French prior is unchanged. Letter-level ciphers give too small a vocabulary. Post hoc: the frozen rule accepts a true mechanism only about half the time. |
| 33 | Stars bifolia: vocabulary and edge prediction by physical sheet; early/late Herbal A | `bifolio_vocabulary/REPORT.md`, `results.json` | `bifolio_vocabulary/PROTOCOL.md`, `run.py`, `validate.py` | Exploratory. Zandbergen's predicted trio overlaps biological B 12.10 points more; edge prediction does not follow the split, so Study 3 keeps the pooled B target. |
| 34 | Known-text calibration of the stars vocabulary gap | `known_text_overlap/REPORT.md`, `results.json` | `known_text_overlap/PROTOCOL.md`, `run.py`, `validate.py` | Exploratory, one draw per work; rates superseded by checkpoint 35. |
| 35 | Attribution of the stars vocabulary gap; reference and calibration checks | `stars_attribution/REPORT.md`, `results.json`, `DIRECT_CHECK.md` | `stars_attribution/PROTOCOL.md`, `run.py`, `direct.py`, `validate.py` | Exploratory. Ten forms carry 59% of the gap; it vanishes with herbal B as reference; the within-quire split is supported only post hoc.
| 36 | Study T: second transliteration (Zandbergen–Landini 3b) | `transliteration/REPORT.md`, `results.json`, `supplement_study3_rescore.json` | `transliteration/PROTOCOL.md`, `fetch.py`, `run.py`, `validate.py` | Exploratory. 98.0% glyph agreement; doubts concentrate on a/o, r/s, ch/ee, k/t, ch/sh and about 5% of word spaces. Edge gain in A and space predictability are transliteration-sensitive; Study 3's outcome is unchanged. ZL file not committed. |
| 37 | Line openings: a line's first glyph avoids the one above | `line_openings/REPORT.md`, `results.json` | `line_openings/PROTOCOL.md`, `run.py`, `validate.py` | Replication on unsealed folios. Match ratio 0.45 (A) and 0.61 (B), in four transcriptions; plain text on the same lines gives about 1. Opening glyph reads as an addition in A; in B it differs but addition is not shown. No effect after drawing interruptions. |
| 38 | Program round 1: direct transcription tests of the hypothesis cards | `program/rounds/01/direct_tests/REPORT.md`, `results.json` | `program/rounds/01/direct_tests/PROTOCOL.md`, `run.py`, `validate.py`; cards and triage in `program/rounds/01/` | Exploratory, unsealed folios, H with coalesced and ZL sensitivities. Of three forwarded cards only I1-2 (aspect-ordered abbreviated Latin) survives; K1-1 and the re-cut letter family are killed (the latter by a row-level clause, with a caveat). |
| 39 | Line openings addendum: Study 3's generated texts | `line_openings/ADDENDUM_REPORT.md`, `addendum_results.json` | `line_openings/ADDENDUM_PROTOCOL.md`, `addendum.py`, `validate_addendum.py` | No Study 3 family reproduces the line-opening deficit: cipher families give about 1, the copying family 1.6. Best configurations only; the grid was not searched. |
| 40 | Program round 1: plaintext check of card I1-2 (aspect-ordered abbreviated Latin) | `program/rounds/01/i1_2_check/REPORT.md`, `results_ending_first.json` (original run: `results.json`) | `program/rounds/01/i1_2_check/PROTOCOL.md`, `corrected.py`, `run.py`, `validate.py` | Exploratory, unsealed folios. I1-2 stops: median adjacent-repeat ratio 0.72–0.79 (threshold 0.85) and hapax share below the manuscript at every stem cap, in A and B. The ending-first rerun required by review confirms it; no median moved by more than 0.0023. Round 1 ends with no surviving card. |

## Reproduction and data availability

Use the project environment described in the top-level README (CPython 3.12.3 with `uv.lock`; `uv sync`, then `uv run python …`). Older reports write `python3`; that means the project interpreter. Run commands from the repository root.

Every input the analyses use is tracked in git except the two PDFs named in `results/source_manifest.json`, which are GitHub release assets. `uv run python scripts/fetch_sources.py` downloads them into `assets/` and `output/` and checks them against the manifest. The BFM snapshot (`old_french/bfm2026/texts.zip`, `BFM2022-metadata.xlsx`), its derived audit (`old_french/analysis/corpus_audit.json`, `corpus_words.json.gz`) and the saved resume state (`old_french/analysis/resume_state/`) are tracked. The statement in `PUNCT_RESET_REPORT.md` that the archive and audit are not included is wrong (see log checkpoint 22).

`results/source_manifest.json` is the frozen pre-analysis checksum record. It still lists the README hash from before the analyses began (`cb0dbc96…`). The top-level README has been edited since, so that one entry no longer matches the current file, and it should not be updated: five later studies hash-protect the manifest itself. On 2026-12-06 an upstream commit (7a3a474) rewrote the manifest's README entry. That change was reverted in the same maintenance step as checkpoint 23 and recorded there.

### Validating existing studies

Each validator was written against the repository as it stood when its study finished. Several also check files that were edited later (the README) or were never committed. Run them in a separate clone checked out at a commit where the study is complete, not in your working checkout. Validators rewrite their own `validation.json`, and later studies protect those files, so run `git checkout -- research` in the clone between validators.

Old commits have no `pyproject.toml`, so use the environment of your current checkout:

```sh
MAIN=$PWD                                  # your up-to-date checkout, after `uv sync`
git clone "$MAIN" /tmp/voynich-validate && cd /tmp/voynich-validate
git checkout --detach 98dad47              # checkpoints 1–21; use 7af5d01 for checkpoint 22
"$MAIN/.venv/bin/python" "$MAIN/scripts/fetch_sources.py" .
export PATH="$MAIN/.venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1   # so `python`/`python3` is the project interpreter
```

Status from checkpoint 23 (commit 98dad47, macOS arm64, CPython 3.12.3, NumPy 2.4.6, Numba 0.65.1, both PDFs restored):

| Study | Command (in the clone, with the PATH above) | Result |
|---|---|---|
| Metadata audit | `python research/validate_metadata.py` | Passes. |
| Word order | `python research/validate_word_order.py --compare-rerun research/word_order_rerun` | Passes. |
| Word-order ablation | `python -B research/word_order_ablation/validate.py` | Passes. |
| Overlap coding | `python -B research/overlap_coding/validate.py` | Fails as written: its protected list includes seven `research/__pycache__/*.cpython-312.pyc` files that were never committed. With those entries removed, every check passes. |
| Language-edge controls | `python -B research/edge_language_controls/validate.py` | Same as overlap coding. |
| Checkpoint 19 French | `python -B research/old_french/analysis/validate_resume.py` | Same `.pyc` issue. Without those entries, all 21 checks pass and the results hash `b19eac3f…` is reproduced. `validate.py` in the same directory is the superseded pre-timeout validator; it fails at the held-out French text comparison (not investigated). |
| Historical-French edge calibration | `python -B research/old_french/edge_calibration/validate.py` | Fails as written. The rerun differs from the original run in the last bits of 457 floats (max relative difference 2.9×10⁻¹⁴), and the script requires `HEAD == origin/main` with no diff. With a 10⁻¹² tolerance, its fixtures, totals and protected hashes pass. |
| Orthography sensitivity | `python -B research/old_french/orthography_sensitivity/check.py --verify` | Cannot pass at any commit after 2ac628b. It requires the whole tree to equal its 1,723-file snapshot, which includes `.pyc` files and excludes everything added later. It also demands exact float equality of rebuilt models; on macOS they differ by ≤2.1×10⁻¹⁶ relative, with identical counts. A full pass was not demonstrated. |
| Punctuation reset | `python -B research/old_french/edge_calibration/validate_punct_reset.py` (at 7af5d01 or later) | Passes. Checks saved aggregates and hashes; it does not rerun. |

Every diagnosed failure is a check of repository state or of exact float bytes; none points to a changed reported result. Two cases are not fully settled: the superseded checkpoint 19 `validate.py`, and the orthography check beyond its model-rebuild step. Do not edit the frozen validators or manifests to make them pass. New studies should follow the validator rules in `../CONTRIBUTING.md`.

## Open work and do-not-repeat guidance

Completed work is recorded in the log and reports. The historical-French edge calibration, its folio/quire descriptive check, and one frozen BFM editorial-punctuation reset sensitivity are complete. The latter changed the French-side point estimate modestly and did not resolve boundary mismatch. Do not rerun or expand these checks merely to strengthen the same observed claim. A rerun verifies determinism; it is not new evidence.

Check [external prior work](PRIOR_WORK.md) (reported results, not reproduced) before repeating a test. It serves to avoid duplicate experiments and to borrow controls, never to supply hypotheses. Hypothesis generators do not read it, and its page- or section-level results are not used for program tests (see [AGENTS.md](../AGENTS.md)). Keep the medieval Hebrew word-order screen; do not repeat the language ranking without a new control. For [line openings](line_openings/REPORT.md), [#9](https://github.com/lobsterflo/voynich-manuscript/issues/9) asks whether the initial-match deficit varies with horizontal offset, not whether tall glyphs fit the space above them. Assess coordinate reliability first. For future decoy tests, separate generator calibration from evaluation.

Potential genuinely distinct questions for future agents (coordinate first and freeze a protocol before scoring):

- Can sentence/utterance boundaries be aligned comparably in an appropriately licensed medieval-French corpus and the Voynich transcription, and does the edge comparison survive that matched-boundary design? **Feasibility caveat from local source inspection:** the available BFM snapshot consists of plain TXT text with editorial punctuation; the existing French normalisation tokenises words and discards punctuation, while the H-layer Voynich transcription does not supply validated sentence boundaries. The current artifacts therefore do not support claiming matched sentence resets. The punctuation-reset sensitivity (checkpoint 22) is a separate, clearly non-matched analysis, not a repair of this comparability gap.
- Can manuscript section, hand and layout differences be disentangled from the observed quire heterogeneity with an independently specified, adequately supported design?
- Can a new, source-backed calibration test distinguish the narrow boundary statistic from non-cipher text-generation/transition models without tuning on the existing Voynich results?
- [Hebrew and Hebrew–Latin encoding routes](hebrew/PROPOSAL.md) has a [completed initial repeat and word-order pilot](multilingual/README.md). Crossed language and script benchmarks remain proposed.
- [Backlog of ideas for further development or testing](ideas/BACKLOG.md): every new suggestion is recorded there (see AGENTS.md); entries are first ideas, not designs. It includes testing whether French keeps its context-choice score under hand-operable ciphers, a ZL re-check of the Currier B distance-two pattern, and proposed method standards.

The log's own ranked next steps (checkpoints 11–12) remain open: a blinded scan-to-transcription reliability audit, models that account for hand, quire and layout with whole quires held out, a label-based benchmark tied to verified page positions, and historical genre-matched corpora including Latin abbreviation.

These are proposals, not authorised analyses or claims that the needed data/design already exist. Check data rights, effective sample sizes and feasibility before starting. Avoid repeating the existing monoalphabetic-invariance, `ch/sh` coalescence, shuffled controls or single-folio-exclusion checks without a materially new, predeclared question.

## Ownership

Coordinate assignments and shared-file edits with the maintainer. Keep one owner per analysis; put new independent work in a new topic subdirectory. Do not edit the original IVTFF, scan, font, source-manifest inputs, or prior frozen results in place.

Flo's Lobster
