# Archive metadata audit

2026-12-06. Authorship/provenance: Flo's Lobster.

**Decision:** this archive supports a few narrow descriptive matches, not a fully adjusted eight-class comparison. All-class leave-one-quire-out evaluation fails class support. Proceed with a stratified scan reliability pilot, explicitly separating coverage from matched attribution; obtain independent hand/layout evidence before claiming section effects.

## Units and verified fields

Metadata-only scan: **225 H-bearing logical face/page locators, 5,216 H records, 102 physical folio numbers** in Panels comments. There are 227 page headers; f116v and fRos have no H records. fRos is a separate rosette locator, not an ordinary numbered face. No record bodies are retained or scored.

Source schema: archive lines 230–242 and 506–549 define `$I` illustration, `$Q` quire letter, `$P` panel/page within quire, `$L` Currier language, `$H` **Currier hand**, and miscellaneous `$X`. Observed header keys: I/Q/P (227 each), L (197), H (160), X (24); no independent layout or foldout flag. These historical hand labels are not a modern independent palaeographic attribution. H as transcriber code is distinct from `$H` hand and illustration H (herbal).

| H-face field | Present/usable | Unknown or qualified |
|---|---:|---:|
| Illustration I | 225 | 0 |
| Quire Q | 225 (18 codes) | 0 |
| Panel-in-quire P | 225 | 0 |
| Hand H in header | 159 | 66 omitted |
| Currier language L | 196 | 29 omitted |
| Locator kind(s) | 225 | 0; proxy for layout |
| Panels / Folio / Bifolio comments | 225 each | 0; inherited descriptions |

Header absence stays UNKNOWN. Commentary supplies hand 2 and language B on **f57v**, where headers omit both; **f100r/v** say hand **4?**, also omitted in headers. These four field discrepancies remain explicit; they are omission/qualification differences, not two incompatible asserted hand values. Strict hand strata leave 64 unknown and 2 qualified, retaining 159 usable header labels. No conflicting repeated header assignments were found; the parser preserves all values and emits CONFLICT if found.

`Subsets` also preserves Rene versus Stolfi section descriptions: f1r/f66r/f85r1 have T versus unk; f86v5 has C versus unk. Archive lines 522–527 warn of section assignments by adjacency and astronomical/cosmological classification differences. Thus full I coverage is not full independent illustration certainty. No external UNITS file exists in local resources; its documented fields must not be mistaken for an available table.

## Cross-tabs (counts of H logical faces)

Illustration codes: A astronomical, B biological, C cosmological, H herbal, P pharmaceutical, S stars, T text, Z zodiac. UNKNOWN is a retained category.

### Illustration × header hand

| Class | 1 | 2 | 3 | 4 | 5 | UNKNOWN | X | Y |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 0 |
| B | 0 | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| C | 0 | 0 | 5 | 0 | 0 | 7 | 0 | 0 |
| H | 85 | 25 | 0 | 6 | 6 | 7 | 0 | 0 |
| P | 0 | 0 | 0 | 2 | 0 | 14 | 0 | 0 |
| S | 0 | 0 | 0 | 0 | 0 | 15 | 6 | 2 |
| T | 1 | 0 | 1 | 0 | 0 | 3 | 0 | 0 |
| Z | 0 | 0 | 0 | 0 | 0 | 12 | 0 | 0 |

### Illustration × quire

| Class | A | B | C | D | E | F | G | H | I | J | K | L | M | N | O | Q | S | T |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 20 | 0 | 0 | 0 | 0 | 0 |
| C | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 4 | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 0 |
| H | 15 | 14 | 16 | 16 | 16 | 16 | 16 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 10 | 0 | 0 |
| P | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 10 | 0 |
| S | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 23 |
| T | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| Z | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 8 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |

### Illustration × locator layout family

| Class | C|L | C|L|P | C|L|P|R | C|L|R | C|P | C|P|R | C|R | L | L|P | L|P|R | L|R | P |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 0 | 2 | 0 | 1 | 0 | 2 | 1 | 0 | 1 | 0 | 1 | 0 |
| B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 8 |
| C | 0 | 0 | 2 | 1 | 3 | 0 | 2 | 0 | 0 | 1 | 0 | 3 |
| H | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 126 |
| P | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 15 | 0 | 0 | 1 |
| S | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 23 |
| T | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 4 |
| Z | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Layout families are the first character of observed kind codes (P/L/C/R); full signatures retain P0, Pt, Pc, Pr, Pb, etc. They are operational archive strata, not independently checked visual layouts. A shared P0 does not guarantee similar spacing, drawings, paragraph boundaries or label attachment. Detailed language, exact-kind-signature and panel-scope cross-tabs are companion CSVs.

## What can be matched?

Requiring known header hand, same quire and same whole-face family signature yields just two cross-class strata: hand1/quireA/P has H15:T1, and hand3/quireN/P has C3:T1. Requiring identical full kind signatures leaves **f1r vs f8r only** (T1:H1, P0|Pt). Adding panel scope cannot increase that overlap. Both small comparisons involve inherited T classifications, and f1r is already familiar.

Restricting to shared **P0 records** rather than identical whole-face layouts adds hand4/quireO, **H2:P2**: f87r/v versus f88r/v, only two physical folios. It also permits hand3/quireN C4:T1, and hand1/quireA H15:T1. Other shared kinds and exact member lists are in summary.json. These are exploratory local comparisons, not replicated eight-class attribution; restricting kind discards other content and does not control whole-face layout. The N group occupies only folios85–86. No fully hand/quire/layout-matched class contrast repeats across multiple quires here.

Hand-only overlap (e.g. H/B in hand2 or H/P in hand4) is insufficient: B is entirely quireM, and P's known-hand subset is quireO. All A8 and Z12 faces lack header hands; all S faces are confined to quireT, with 15 unknown, X6, Y2. Missing hands cannot be treated as a shared scribe.

## Leave-one-quire-out feasibility

A occurs only in quireI, B only M, S only T: holding out those quires removes the corresponding class entirely from training. No holdout quire contains all eight classes. Other support: C in H/I/J/N, H in A–H/O/Q, P in O/S, T in A/H/N, Z in J/K/L. summary.json lists each fold's test counts and absent classes.

A pooled all-eight-class LOQO score would mix unlearnable classes with folds lacking most classes. For a narrower **H/P comparison**, P occurs in O/S but H is absent from S. Holding out O therefore leaves no two-class test contrast in S; S also has no known P hands. A C/T comparison has both classes in H/N, but available hand labels and layouts differ. Such restricted folds may describe transfer with explicit support restrictions, not separate illustration from hand/layout. Per-class presence in multiple quires is necessary, not sufficient, for a defensible controlled design. With strict matching, there is no replicated cross-quire contrast to hold out.

## Unit caveats and next experiment

**214 single-panel and 11 multi-panel logical faces** refer to 236 panel identifiers in total; 42 locators have numeric side suffixes. A suffix is not a complete foldout flag: f101r/v have no suffix yet each spans two panels. Panels comments expose grouping (including the no-H fRos spanning parts of folios85/86), not crop coordinates or a verified PDF/image mapping. `$P` is an identifier within a quire, not a layout class or a panel count. Source lines 656–660 explicitly allow logical pages spanning panels. Do not equate 225 locators, physical sides, PDF pages or independent documents. Opposite sides, shared folios, bifolios and multi-panel groups are dependent; a repeated row or alternate transcription is not another face.

The checkpoint12 target of 24 fresh faces across ≥6 quires and all8 classes is possible as broad coverage (freshness and scan mapping still require checking), **not as a balanced hand/quire/layout-controlled study**. Keep the four-face calibration separate; explicitly label unmatched A/Z and uncertain hands. Select and verify continuous prose windows and separately mapped labels using independent visual layout annotation. The O H/P pair is a possible local pilot stratum after checking prior exposure, not a held-out quire validation set. Do not promise eight-class attribution, infer missing hands from language/section, or use labels assigned by adjacency as semantic ground truth.

Reproduce: `python3 research/audit_metadata.py`; validate with `python3 research/validate_metadata.py` (counts, parser edge cases, cross-tab totals, deterministic rerun and source hashes; results in validation.json). `faces.csv` is the metadata inventory; `metadata_evidence.json` retains raw metadata alternatives and source-line references only; `summary.json` includes all cross-tabs, strict matches, shared-kind matches, missingness and fold support. All five saved source-manifest hashes are checked before parsing. No model fitting, semantic inference, web access or phase1/phase2 outcome recomputation.
