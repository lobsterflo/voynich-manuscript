# Voynich initial research log

Date: 2026-12-06 (Europe/Berlin).
Authorship/provenance: Flo's Lobster
Scope: first exploratory phase; discover and test structure without presuming language, cipher, artificial generation, or lack of meaning. No decipherment attempted or claimed.
Sources/layer: attached Yale scan images of 1r, 3r, 10r, independently photographed manuscript evidence; local Yale PDF to verify; local IVTFF archive, H (Takahashi) only, to be identified after visual notes. Rendered EVA font PDF is derivative evidence, not an independent witness.
Methodology: visual observations before opening transcription or theories; read README and IVTFF specification before parsing; preserve raw sources; explicit normalization and exclusions; folio-level held-out checks and within-folio controls; separate observations from interpretation. Local scripts and results will record seeds and commands. No commit/push/publication authorized.

## 2026-12-06 checkpoint 1 — blind visual observations

These notes were made from the three attached images actually visible in the conversation, before reading README, IVTFF or transcription. No glyph readings assigned. Attachments are labelled 1r (Image ID 1006076), 3r (1006080), 10r (1006094). The attachment filename numbers do not reliably give PDF page indexes; verify labels against PDF.

- **1r:** large single writing field divided by substantial vertical gaps into approximately four groups. Top group about five lines, second about three, middle about ten, bottom about seven (counts provisional due faint ink). Text mostly horizontal with irregular right edge. Red/brown enlarged marks at left of two upper/middle groups; bottom group starts with a tall, long horizontal extension. Recurrent tall paired/looped shapes occur within as well as near beginnings of lines. Lower-right short endings and uneven lengths. Extensive pale green forms overlap the field; uncertain whether reverse-side show-through, transferred pigment, or marks on this face. Dark small vertical marks at upper-right margin. Fading and discoloration obscure individual stroke boundaries; no confident character or word segmentation from this resolution.
- **3r:** right-side large plant-like illustration, curved stem to reddish branched root. Alternating red/green elongated shapes with unpainted tips; paired broad green basal shapes. Text in upper-left block (roughly ten lines), middle-left short block (roughly four), lower-left/middle blocks (roughly four lines each). Two small text clusters right of stem, at distinct heights, could be displaced prose or labels; relation must be checked, not assumed. Recurrent tall looped forms at several block beginnings and internally. Text fits available space around image; no visible ruled grid. Pale green branching shapes behind left text likely show-through, uncertain.
- **10r:** upper text block, roughly thirteen lines, with right-side text constrained by a blue flower and thin curved stem. First line begins with an unusually long thin horizontal flourish. Plant occupies most lower page: paired serrated leaves, curved upper striped leaves, lateral swollen red root-like endpoints. A few script-like marks beside the flower may continue upper block rather than identify the image. No apparent text in lower leaf/root field. Green silhouettes on left likely show-through; adjacent leaf visible at right page edge. Brown ink and extremely fine strokes make loop closure and boundaries uncertain.
- **Across images:** repeated visible tall forms, low rounded linked strokes, and small gaps; these are observations of appearance, not an alphabet assignment. Paragraph starts may have elaborated forms, but three hand-selected pages cannot establish frequency. Plant silhouettes behind text could create spurious glyphs. No reading, lexical interpretation, plant identification, or prior theory used.

Next: establish source format, actual page mapping, H coverage and transformations; then compare visible layout with locus metadata.

## 2026-12-06 checkpoint 2 — source documentation and environment

Read README and IVTFF introductory format sections (f0.A/I/J/K/M/S/U/V/Z). Initial attempt to print the complete archive exceeded output limits; subsequently read bounded introductory ranges. README contains a theory snapshot, encountered only after blind notes; no cited theory was consulted or used as an explanation. The actual archive uses `<f1r.1,@P0;H>`-style locators and `<f1r> <! $I=...>` page metadata, not just the older unit locator syntax illustrated in the introduction. Preserve actual format, not a guessed parser from examples.

Critical provenance constraints: H word spacing is expressly uncertain; a/o, r/s and g/m distinctions were difficult. Stolfi edited line/paragraph structure and alignment. Paragraph divisions were partly inferred from p/f forms, so testing p/f enrichment against those paragraph divisions would be circular. Main position tests will instead use physical line starts, and report paragraph associations only descriptively. EVA letters are encoding components, not established manuscript glyphs or phonemes (e.g. ch, sh, cth are multiletter encodings). Metadata I is illustration class, L is an inherited statistical classification, H is an inherited hand classification: none independently establishes language or semantic topic.

Image support: local `codex --version` = codex-cli 0.166.0; `codex --help` exposes `-i, --image <FILE>...`. Official documentation fetched 2026-12-06 at https://learn.chatgpt.com/docs/codex/cli (via https://developers.openai.com/codex/cli/features/) also describes `codex --image`. Attached images are actually visible in this session and view_image is available. Exact executing model identifier is not exposed by a trustworthy runtime introspection tool here; no claim to have resolved it from configuration. Python executable is `python3` (`python` absent). PyMuPDF, NumPy and Pillow available; SciPy and Poppler CLI absent. Will use PyMuPDF for local independent scan checks and Python standard library for statistics. No subagents used; retaining a single reproducible analysis suffices for this bounded phase.

Commands so far: `git status --short`, `rg --files`, `cat README.md`, bounded `sed`/`rg` on IVTFF, `codex --version`, `codex --help`, Python import availability checks. Only research/ is newly created. Raw source files remain untouched.

## 2026-12-06 checkpoint 3 — scan/transcription reconciliation, before statistics

Local PDF verified by PyMuPDF text labels and image IDs: **1r = 1-based PDF page 4; 3r = page 8; 10r = page 22**. The launch prompt mistakenly called the latter two pages 9 and 23; the attached images themselves were the intended 3r/10r pages, and folio labels/IDs govern. Initial extra crops from indexes 8/22 were discarded without interpretation; verified crops from indexes 7/21 were inspected via view_image, plus 1r/index3. Crops at 3x page-coordinate scale: 1r (125,155,490,325), 3r (120,345,475,540), 10r (130,150,470,350). These enlarge embedded scans, not new independent observations. PDF has 214 pages, each 612x792 points at inspected pages. Temporary crops /tmp/voynich-{1r,3r,10r}-verified.png.

Correspondences and discrepancies:

- **1r:** H has 28 loci: four main groups of 5,3,10,6 lines, each followed by a short right-offset line tagged Pt (6,10,21,28). Blind rough count omitted these small lines and underestimated total; this is corrected, not a transcription error established from the scan. The crop visibly shows a separated short right-side line after the first group and another after the next. Calling these 'titles' is an editorial classification, not demonstrated function. Red large initial forms correspond to uncertain H prefixes `?<!@252>` at line7 and `?<!@253>` at line11; the annotation is not an ordinary letter to count. The first top line has an enlarged initial, and internal tall forms as in blind notes. No character-by-character independent validation of H spacing or readings achieved.
- **3r:** H has 20 physical lines, grouped visually 10+4+3+3, rather than blind estimates 10+4+4+4. Right-side clusters align horizontally with H lines15/16 and18/19, separated from left continuations by `<-><!plant>`. H reads their right pieces `oporar`, `soleeg`, `otolom`, `chor.cthy`. This gives locatable candidates to recheck, not a decoded reading. The crop confirms those clusters occupy continuations of left-side rows across the stem. They cannot safely be assumed separate semantic labels. H marks all but first row +P0 despite visible block gaps, with `<$>` ending the groups; therefore locator * alone is insufficient to identify every paragraph.
- **10r:** H has 12 physical rows, first group 5 and lower group 7. Blind estimate ~13 corrected by crop; first five full rows and seven lower rows are visible. Right-of-stem small clusters belong to H lines6–11 with plant interruptions, not separate label loci. H line3 ends `...yty.dy.dy`: the crop shows two similar terminal small units; their EVA identity is transcription evidence, while their visual recurrence is independently supported. H line1 starts `pchocthy`; the large horizontal extension visible in scan is not encoded by a separate length-bearing symbol. EVA is not a facsimile.

Observation: physical line and block arrangement carries information absent from clean glyph PDF; small clusters can be prose continuations. Interpretation: layout-aware controls are necessary. Speculation about label meaning deferred.

### Frozen initial experiment choices (before computed outcomes)

Use only H, one record per locus. Physical paragraph-form rows P0 for statistical tests; Pt and labels excluded. Strict plain-EVA tokens only, retain excluded-token slots so neither line position nor adjacency shifts. Dot = definite boundary; comma split primary and joined sensitivity. Remove alignment !; treat %/unreadable/special escapes and unsupported annotations as token uncertainty, not glyphs. Plant breaks split tokens but do not by themselves establish lexical word boundaries; repeat tests will not cross them. Use SHA256(folio-number) parity to divide folios (both sides together) discovery/validation, seed 408, 199 randomizations unless noted. Three inspected folios excluded from validation; no claim that 'held out' means unknown to model pretraining or a prior researcher.

1. Encoding-component sequence dependence: within-token adjacent-pair mutual information vs independently shuffling each token's components, preserving token lengths and per-token composition; repeat with common multiletter EVA clusters coalesced. Null of exchangeable components, not a model of meaningful vs meaningless text.
2. Physical line positions: discover most enriched first component in first token vs interior tokens on discovery folios (minimum 30 discovery first tokens), freeze it, test on validation; compare final-token components and token length descriptively. Within-line permutations control line vocabulary. Repeat position test on comma-join and no-intrusion subsets. Paragraph p/f enrichment is disallowed as independent test due documented editorial circularity.
3. Repetition: adjacent identical tokens vs within-line shuffles preserving local token multiset, respecting uncertain slots and figure segment boundaries; count duplicate full clean lines >=4 tokens. No exact repetition excess would weaken a literal repeated-line/formula account, not all formulaic systems.
4. Illustration-class association: predict I metadata from token counts on discovery folios; score held-out folios with minimum class support; compare majority/balanced baseline and shuffled training labels at folio-face level. Repeat with encoding-component counts to distinguish lexical from broad orthographic association. This is section association, not proof of semantic topics; hand, quire, genre and chronology remain confounds.

## 2026-12-06 checkpoint 4 — parser audit and experiment execution

Created `research/analyze_structure.py` (standard-library Python). Command: `python3 research/analyze_structure.py`. Source SHA256: `6e24208f592fe9d8d5445fea8c628a7803eabb30864c93c1e4e842d4b5c9248c`. Initial inventory: 5,216 unique H records on 225 panel/folio-side identifiers; 3,885 P0 records on 203 page identifiers; 33,456 P0 token slots, 33,329 strict tokens, 127 uncertain slots. Other paragraph-related layout kinds P1/Pb/Pc/Pr are intentionally outside the main P0-only sample, not labels automatically assumed absent. This limits generalization. H has **zero comma-containing P0 records**: comma-join sensitivity is expected to be identical and cannot validate uncertain H spacing. Alignment ! is not counted. Special escape slots are excluded, not decomposed into digits/letters. No alternate transcriber rows pooled. Parsed H records with raw body/locator/source-line metadata saved as derived JSONL for audit.

Spot parser audit: special `<!@q">`, `<!@I">` excluded at token level; `<!\>` and `<!||>` are editorial tags, not continuation text; embedded `<-><!plant>` creates separate segments. Diagram tags do not enter component counts. Percent runs indicate missing stretches; excluded as uncertain slots, with the additional caveat that their unknown length cannot be represented by one lexical unit. Sparse missing runs do not establish original line length. Two small assertions check special markers and missing slots. Full raw files and rendered output hash manifest saved under research/results/source_manifest.json; final integrity check will compare it.

## 2026-12-06 checkpoint 5 — first results and competing explanations

First batch outcomes (`results/{transitions,position,repetition,section_prediction}.json`):

- **Sequence order:** validation within-token adjacent-pair mutual information 1.655 bits vs per-token component-shuffle null mean 0.298 (49 permutations, all lower; Monte Carlo upper-tail p=0.02, its resolution floor). Coalescing ch/sh/ckh/cth/cph/cfh leaves 1.488 vs 0.324. Discovery 1.670 vs0.290; coalesced 1.509 vs0.314. Thus order is constrained beyond token composition and these obvious multicomponent conventions. This is not a measurement of semantic information or a language likelihood; repeated word types and remaining encoding conventions contribute.
- **Physical line position:** discovery selection from >=30-count initial components picked p (17.2x enrichment first vs interior). Validation: 195/2023 first tokens (9.64%) vs64/12580 interior (0.51%); difference9.13 percentage points, 199 within-line shuffles p=0.005 (resolution floor). Discovery181/1807 vs75/12890. Mean component lengths first/interior: validation5.464/5.045, descriptive only. This could be paragraph ornamentation because many physical line starts are also paragraph starts; not yet evidence for a rule affecting all continuation lines. A new exploratory continuation-only check is needed before interpreting the effect.
- **Negative repetition results:** 276 adjacent identical-token pairs /28610 eligible pairs (0.965%); null mean263.08, central95% simulation range236–289, p=0.22. Interior-only243 vs null256.20, p=0.815. Zero duplicated complete clean P0 rows >=4 tokens among3634 eligible rows. Repetition exists (e.g. scanned10r line3 terminal dy.dy) but this test finds no overall excess beyond each line's token multiset. Does not exclude near-repeat generation, nonlocal templates, or formulae with substitutions; those were not tested.
- **Section association:** eligible classes B/H/P/S (minimum5 discovery and5 validation page identifiers per class), 81 training and106 validation pages. Token-count naive Bayes held-out balanced accuracy72.43% vs25% equal-class baseline, shuffle mean25.09%, p=0.005. Component-count model83.18%, shuffle mean22.08%, p=0.005. Component model being stronger is a warning against treating this as semantic topic discovery. P token recall only3/8, versus component7/8; B recall10/10 for both. Metadata section classes are historical descriptive labels, not independently discovered semantic classes. Initial shuffled-label null treated each page face independently; replace/augment with folio-group label shuffles because opposite faces are related. Accuracy itself is unaffected by this correction.

Interpretation: structure is clearly measurable in this encoding; none of these results determines whether it carries recoverable meaning. No translation or linguistic identity follows.

### Hypothesis ledger (initial; all remain candidate families)

| ID | Observation | Candidate explanation | Alternatives | Prediction / falsifier | Result so far | Confidence | Next discriminating test |
|---|---|---|---|---|---|---|---|
| L | Restricted component order; stable token recurrence | Ordinary language under an orthography | Cipher, shorthand, artificial grammar | A fixed mapping should predict unseen lexical/grammatical constraints, not just distributions; failure across held-out sections weakens a specific mapping | Necessary structure present, no mapping tested | Low for language identity; high for order constraint | Compare matched known-language samples under several predeclared encodings and line constraints |
| C | Order and class-dependent inventory | Cipher transforms meaningful text | Language directly written, procedural generation | A specified reversible cipher/key must predict unseen signs/strings and independent content; arbitrary fitted substitutions fail this standard | No cipher instantiated or tested | Undetermined | Freeze one explicit mechanism and score unseen passages without retuning |
| S | Short units, positional variation | Abbreviation/shorthand, units represent variable amounts | Ordinary words, null/filler signs, constructed code | Repeated expansions should give consistent values across contexts and measured sign variants | No expansion evidence | Undetermined | Blind glyph inventory and abbreviation-marker audit before proposed expansions |
| A | Strong local order; component classes predict sections | Constructed/artificial structured system | Natural orthography, cipher, mixed genres | A simple fixed generator should predict held-out transitions, lengths and longer dependencies jointly; fail if it fits one only | Exchangeable-component null fails; no generator comparison | Open | Fit minimal finite-state/Markov baselines on discovery, evaluate validation likelihood and residuals |
| F | Some within-row repeated units | Formulaic writing or constrained production | Local common-word sampling, meaningful formulae | Excess exact/near templates after position/local vocabulary control; literal repeated-line version weakened by absent duplication | No excess adjacent exact repetition; no duplicate >=4-token rows | Low for literal repetitive-template version; others open | Near-repeat test matched on length, position and folio vocabulary; preregister distance metric |
| N | Visually writing-like organized marks | Nonlinguistic or partly meaningful production | All above | Explicit independent random/token sampling is challenged by stable order/position; a constrained nonsemantic generator can still survive | Unconstrained nulls fail; meaning remains untested | Open; cannot infer nonsense | Compare explicit constrained generators with language/cipher models on untouched targets |
| M | Section classification; layout continuations across drawings | Mixed systems/genres/hands with differing rules | One system, changing subject, transcription conventions | A single shared model should show localized residual failures; mixtures should improve held-out prediction beyond complexity cost | Section association confirmed, confounded with hand/quire/layout | Moderate for heterogeneity, low for different codes | Within-hand and within-quire tests plus leave-one-quire-out where class overlap permits |
| O | p enriched at physical starts | Decorative/allographic opening variants | Linguistic boundary marker, generation reset, editorial segmentation | Enrichment may shrink on independently determined continuation rows; stable continuation effect would challenge pure paragraph ornament account | Continuation test pending | Moderate for positional phenomenon; mechanism open | Exclude archive-indicated paragraph openings and later annotate starts independently from scans |

## 2026-12-06 checkpoint 6 — discriminating controls, interpretation revised

Commands: `python3 research/run_controls.py`, then `python3 -m py_compile research/analyze_structure.py research/run_controls.py`. Controls are exploratory follow-ups informed by first-batch results, not preregistered discoveries. `results/controls.json` saves full outcomes. Added optional `grouped_null` argument to the classifier; default reproduces first-batch results unchanged.

1. **Opening-vs-continuation control materially reduces the position effect.** Continuation subset requires current marker +, previous P0 record on same face, and no `<$>` ending the previous record; it excludes known paragraph/page starts using archive conventions. Held-out eligible lines1629: p-initial first tokens18/1629=1.105%, interior17/9823=0.173%; difference0.932 percentage points, vs9.130 in all eligible rows. Effect shrinks about90%, though remaining effect exceeds within-row shuffle reference (p=0.005; null central95% difference−0.254 to+0.308 percentage points). The substantial attenuation supports a paragraph-opening/ornamental contribution. Because paragraph boundaries themselves were partly assigned using p/f, this is a diagnostic restriction, **not an independent validation of a paragraph mechanism**. Some unmarked openings may remain. Hypothesis O updated: strong opening association, weaker residual physical-line association, no established linguistic rule. Next test remains independent scan annotation of openings without consulting glyph identity or H paragraph tags.
2. **No figure-intrusion rows:** held-out p-first144/1237=11.64% vs49/8578=0.571% interior, p=0.005. Figure interruptions alone do not account for the overall position association; paragraph position remains confounded.
3. **Comma join:** identical outcomes, as predicted, because H P0 has no commas. This is a pipeline consistency check only, not a robustness demonstration for H word segmentation.
4. **Folio-group section null:** shuffle complete training label vectors among folios having equal numbers of eligible panels, retaining face coupling. Token accuracy remains72.43%; null mean25.99%, central95%24.33–37.50%, p=0.005. Component accuracy83.18%; null mean23.89%, central95%3.33–52.27%, p=0.005. Wider null shows why face grouping matters. Still no quire/hand control: section association survives this null but not yet those alternative explanations.
5. **Descriptive line-ending observation, not an additional confirmed test:** validation last tokens end in EVA m297/2020=14.70%, versus115/12580=0.914% interior. Similar direction in discovery335/1799 vs134/12890. These are encoding components and possibly positional allographs; no phonetic/syntactic role inferred. This feature was noticed after inspecting results, so a fresh sample and independently checked m/g forms would be needed for confirmatory testing.

Source hash checks passed for README, raw IVTFF, font, Yale PDF and rendered PDF (`results/integrity_check.json`). `git status --short` shows only untracked research/. No commits, pushes, publications, or raw-source edits. Temporary Python bytecode is generated under research/ only.

### Statistical and inference limits

- Permutation p values are finite Monte Carlo ranks: minimum0.02 for49 permutations and0.005 for199. Simulation quantiles are null-reference ranges, not confidence intervals for manuscript-population effects. Small p does not select a semantic explanation. No claim of comprehensive multiplicity correction; post-batch findings explicitly exploratory.
- Folio splitting prevents opposite sides leaking between training/validation, but not neighboring folios, shared hands, quires, repeated units, historical transcription decisions or model pretraining. Quire-level independence is not established.
- Repeated instances of a token contribute repeatedly to transition statistics. The experiment rejects exchangeable component order, not a trained finite-state generator, ordinary language, cipher, or meaningless constrained production. EVA choice and unresolved glyph decomposition partly cause apparent regularity; coalescence is only one sensitivity convention.
- Physical lines wrap around drawings; H segment markers are editor interpretations. Token gaps are not proven word boundaries, missing stretches have unknown size, and different transcriber rows are correlated alternative readings. Strict exclusions preferentially remove difficult/rare signs. Main P0 restriction leaves other layout kinds unanalysed.
- The 225 archive face/panel identifiers exceed214 PDF pages because foldout panels and archive units do not map one-to-one to PDF leaves. This is not225 independent documents.
- Visual checks are three deliberately selected early pages, not a random visual audit. No full independent transcription performed. Pale pigment origin, exact ornamental glyph identity, label semantics, and scribal chronology unresolved. PDF raster enlargement adds no original resolution.
- Neither known-language controls nor explicit cipher/generator competitors were fit. The classifier predicts inherited illustration labels; stronger component than token classification is compatible with orthography/hand/genre differences. No proposed translation exists to test.

### Ranked next tests and resume instructions

1. **Independent visual boundary/glyph audit.** Select fresh held-out folios stratified by illustration class and inherited hand; annotate physical lines, block starts and uncertain word gaps without H paragraph markers or favored glyphs. Recheck p/t/f openings and m/g endings against scans. Compare an alternate transcription only at identical loci, as paired disagreement, never extra samples. Falsifier for a general line rule: effects vanish after independently annotated block and hand controls.
2. **Joint predictive model comparison.** Freeze basic/coalesced encoding options. Fit unigram, component Markov, word-like-unit Markov, and small finite-state/constrained-generation baselines on discovery only; use quire holdout where coverage allows. Score log loss, length distributions, positional effects and longer repeats jointly. Include matched ordinary-language/cipher/shorthand samples when available; reject models that explain only handpicked statistics. No mechanism earns the name decipherment from low-order resemblance.
3. **Separate section from hand/quire/layout.** Tabulate class overlap within hand/L/quire before any classifier claim; use only strata with actual overlap, and leave one quire out. Report identifiability failure if classes never overlap. Test whether lexical effects improve over component/position features on matched material.
4. **Near-template test.** Preregister component-level edit metric, frequency thresholds, and within-folio length/position-matched nonadjacent pairs before examining nearest neighbors. Compare against a model preserving token frequencies and first/last positions. Exact-repeat negative result does not predict this outcome.
5. **Only then attempt semantic anchors.** Choose genuinely attached labels or externally checkable diagram relations after visual verification; freeze any mapping and predict unseen labels or content. Attractive readings without independent prediction count as speculation.

Reproduce initial batch from repository root with `python3 research/analyze_structure.py`; reproduce follow-up controls with `python3 research/run_controls.py`. `source_manifest.json` is the recorded pre-analysis checksum reference, not something to regenerate to make integrity checks pass. `python3 research/check_scans.py` regenerates verified temporary crops and `results/scan_mapping.json`; crops were actually inspected through view_image in this session. Python3.12.3 used; main analyses require only standard library, scan checker requires existing PyMuPDF. All datasets, sample membership, source-line numbers, test parameters, confusion matrices, and randomization summaries are saved in research/results/. Primary main-batch readable aggregate is results/summary.json; follow-up controls are separate in controls.json. No next-stage test above has been run yet.

Phase assessment: substantive first evidence for constrained order, position dependence and section-associated variation; negative evidence for simple exact repeated-line production and no detected adjacent-identical excess under local controls. Multiple semantic and nonsemantic mechanisms remain viable. This phase establishes constraints and improves source alignment; it does not establish a decipherment or absence of meaning.

## 2026-12-06 checkpoint 7 — phase 2: broad passage impressions and language candidates

Authorship/provenance: Flo's Lobster.
Question: Across widely separated passages, do associations suggest an identifiable language or language-like system that can yield a stable mapping and independently predictive interpretation? Preserve distinctions: (a) resemblance of EVA spellings; (b) statistical resemblance; (c) consistent sign/token/morpheme mapping; (d) coherent passage interpretation with unused predictions. EVA is not assumed phonetic.

Plan frozen before selecting/displaying passages: deterministic SHA256-ranked sampling seed `flo-phase2-408`; target18 short passages, approximately5–8 physical records each where available, spanning all archive illustration classes with H text. Twelve impression/discovery passages and six withheld passages; labels/non-prose separate from paragraph-form material. Prefer distinct folios and cover early/middle/late folio bands; record any unavailable stratum rather than fabricate it. Keep raw locators and uncertainty flags. Existing phase1 split is not reused as a claim of fresh data: this is new human/model exposure control, not independence from earlier aggregate analysis. Passage content should be printed only once for impressions; never dump archive/large JSONL. Report actual line/token/component counts and text character budget as approximate prompt footprint.

Before references or prior decipherment claims: record an impression for each discovery passage, candidate association or none, prompting features and low/medium confidence. Candidate labels refer to associations, not identifications. Freeze specific mechanisms only if an association supplies one; no candidate-specific bespoke translations or expansions. Reserve validation passages until after impressions and any mechanism specification. Compare fixed identity/reversal/null transforms only when explicitly justified and predeclared. A direct phonetic reading is a deliberately testable hypothesis, not a default.

Planned falsifiers: a direct reading must cover continuous passages consistently, including common short units, not cherry-picked lookalikes; a substitution/null/abbreviation proposal must state its fixed rules and generalise to withheld loci without retuning. Reject *specific* rules when contradicted; do not generalise failure to every language/cipher. Low-order statistical similarity alone cannot pass c/d. If no stable mapping emerges, do not manufacture one; test limited structural alternatives and report that level honestly. Try equal-length multilingual reference samples and frequency/character-shuffled controls if real documented corpora are available. Hold corpus genre/encoding/word boundaries in view, and report unavailable tools/data explicitly. No prior decipherment theories will be searched. Only research files may change; no commit/push/publication.

## 2026-12-06 checkpoint 8 — deterministic sample and pre-reference impressions saved

Script `research/phase2_sample.py`, seed `flo-phase2-408`. Initial A/prose stratum had no six-record same-page P0 window; explicitly changed A to labels before any passage display. Final18 passages =108 H records,615 strict usable tokens,5817 locator+raw-body characters,18 distinct folio numbers, numeric range1–112. All eight archive illustration classes: H4,T1,C1,A2,Z2,B3,P3,S2;12 prose and6 label passages. Twelve discovery excerpts displayed once (~1200 tool-output tokens including metadata); six validation excerpts not yet displayed. Full source read only by code, never printed. tiktoken installed but its encoding-cache network fetch failed (ConnectionError), so exact model token counts unavailable; report actual text size and conservative estimate instead.

Coverage is stratified, not population proportional. Herbal pages sampled in numeric thirds, including later f87r. Labels are six archive records of a shared kind, **not necessarily adjacent physical lines or labels in spatial order** (e.g. f68r1 locator order21,31,13,10,9,22). D04 selects P0 rows5,7,8,9,11,12, skipping Pt6/10; the span is eight physical rows, not continuous six-line prose. Preserve this discontinuity rather than silently splice a sentence. Its familiar f1r exposure is marked. All exact locators/source-line numbers in phase2/sample.json. Other prose windows use consecutive numeric physical rows.

Twelve passage-level impressions, brief exact excerpts, features and confidence saved in `phase2/discovery_impressions.md` **before external language references or validation text**. A=weak Semitic-looking EVA fragments (Hebrew/Aramaic/Arabic associations); B=generic agglutinating/slot-system impression (Turkic/Finnic analogy without lexical matches); C=scattered Latin/Romance short strings; D=name/code/abbreviation-like label organisation. All named-language confidence very low. A and C provide superficial associations only; B and D are language-like structures compatible with nonsemantic systems. No stable sign-to-linguistic mapping or continuous reading emerged. No translation will be manufactured. Falsification/comparison rules for next batch will be frozen before held-out exposure.

## 2026-12-06 checkpoint 9 — corpus access blocker, local alternative, frozen comparisons

External reference attempts: local Python download of public NLTK UDHR archive failed with DNS `Temporary failure in name resolution`; Firecrawl CLI scrape of NLTK data provenance failed `EAI_AGAIN api.firecrawl.dev`; web open of NLTK data page unavailable. GitHub read connector returned redirect for the relocated Unicode UDHR repository and no usable text file. No corpus was downloaded and no prior theory searched. Stop pursuing this route rather than spend repeated network/context budget.

Useful local alternative found: installed GNU .mo translation catalogues in /usr/share/locale, including `fwupd`, `debconf`, `update-notifier` in German, Finnish, Turkish, Hebrew, Arabic, Spanish, Russian and Chinese. English source messages supply a ninth language. These are **genuine local translated text**, not model-generated comparison prose, but modern software UI, often short fragments; unsuitable as a historical/genre-matched language-identification standard. Latin and Aramaic unavailable; Spanish is a Romance comparison, not a surrogate proof about Latin. Chinese whitespace does not provide comparable word segmentation. Python GNUTranslations fails on a malformed Hebrew catalogue plural header, so read the standard MO length/offset tables directly without evaluating headers; record encoding and file hashes.

Frozen batch before corpus scores or validation excerpts:

1. Select deterministic SHA-ranked parallel source-message keys present in all eight translated catalogues, remove printf/markup syntax, discard untranslated identical-to-English messages, and document actual supported size. Train/test split by message key. Cap native-script word-like units equally per language. Use structural summaries with equal token-count blocks; Chinese character-only statistics (exclude whitespace-word comparison). No invented Latin/Aramaic text.
2. For **identity reading only**, train the same smoothed token-boundary character-trigram model for eight languages on equally sized genuine reference samples, evaluate reference self-test and Voynich passage scores, compare with per-token character shuffles and shuffled token order. Latin-script diacritics stripped; Hebrew/Arabic/Russian use a fully stated mechanical graphic romanisation (not claimed manuscript sign mapping or faithful pronunciation). Report native-script structural summaries separately. Different romanisations can change language-ID scores, so any ranking is level(a/b), not c/d.
3. Exactly one specific exploratory null mechanism suggested by discovery `qok...` vs `ok...`: delete one token-initial EVA q, leaving all other signs and token boundaries unchanged. Test identity-score change and held-out lexical-twin prediction; no other deletions/expansions/substitutions will be searched. A q-prefix deletion alone fails as a decipherment if no continuous reading or stable lexical mapping results. Frozen before validation exposure.
4. Test language-like construction without naming a language: same token-boundary trigram trained on discovery EVA, compare withheld score with independent within-token shuffles, and with shuffling interiors while preserving token endpoints. Word-order shuffles must leave this tokenwise score unchanged: explicit negative control showing it does not measure syntax or coherence. Include per-passage scores, not just pooled successes; labels remain separate.
5. At selected loci, compare H to one maximally covering alternate transcriber per passage (prefer C,F,V,U on ties). Report exact-token/first-token disagreement as correlated uncertainty checks; no added sample count.

Impressions are already frozen in discovery_impressions.md. Reference retrieval will not change candidate labels, sample selection or thresholds. If local reference size is too small for a planned comparison, report the limitation rather than pad by repetition.

## 2026-12-06 checkpoint 10 — real comparisons and withheld prediction completed

Local extraction succeeded: `python3 research/phase2_references.py` produced219 genuine parallel source messages,174 training and45 test, from common translated keys in fwupd/debconf/update-notifier. Eight translations + English source =nine languages/scripts represented. Minimum non-Chinese training1073 tokens (Finnish), minimum test240. Comparisons use exactly1000 training and200 test word-like units for each of English/German/Finnish/Turkish/Hebrew/Arabic/Spanish/Russian; Chinese only character availability statistics, no comparable word-based classifier. Extraction uses actual MO tables, records charset/file hash, and saves genuine reference text locally. No texts invented or padded. Graphic romanisation dictionaries saved in the script and corpus JSON; they are mechanical many-to-one choices, not phonetic readings of manuscript signs.

Command `python3 research/phase2_compare.py`; seed2408,99 shuffles (minimum p=.01), trigram additive alpha=.1, token-start/end markers, shared ASCII alphabet for identity tests. Native structural summaries use100-token blocks (12 per language,5 complete Voynich prose blocks), reporting ranges rather than declaring a nearest language. Results in phase2/comparisons.json.

- **Toy identity spelling test:** all8 reference self-tests choose their own language on unused reference messages; self losses2.46–2.91 bits per symbol including token-end. Voynich held-out best pooled score5.322; character-shuffle best-score mean5.495, endpoint-preserving mean5.421. Real EVA has some cross-linguistic-compatible ordering but is far from these identity reference distributions. Per-passage winners switch among English, Hebrew, Turkish and Russian; no stable candidate. Held-out lexical coverage0–1.40% in fixed1000-token training vocabularies, versus own-language reference57–78%. These are tiny modern software vocabularies: low coverage is not a universal dictionary rejection, much less evidence against encrypted or abbreviated versions of any language. The test only challenges the narrowly specified identity spelling assumptions.
- **Simple structural comparisons give conflicting associations.** Mean coalesced length4.480 resembles native Hebrew4.483 and Arabic4.408, while adjacent repeated components (.077) resemble Finnish(.088) more than Hebrew(.019) or Turkish(.010). Mean conditional entropy of adjacent components is1.823 bits in EVA,1.869 coalesced; reference means2.530–2.927. All5 Voynich100-token block entropies below every reference block in this small corpus, even coalesced (max2.011 vs reference min2.378). This is encoding/domain-sensitive; not a language discriminator. It demonstrates why choosing one appealing matching feature misleads.
- **Held-out construction prediction:** a tokenwise trigram trained only on401 discovery tokens gives losses1.90–2.69 across all6 withheld passages, vs full-shuffle means5.02–5.19; retaining endpoints still yields means3.68–4.32. Every passage beats99 shuffles under basic and coalesced encoding (p=.01 floor). Both labels and prose share predictable internal construction. Important negative control: rearranging all words leaves score exactly unchanged to numerical precision. This is a fixed word-internal construction model, not syntax, semantics or a coherent-translation test. A nonsemantic generator can have the same property.
- **Frozen initial-q deletion:** no increase in exact reference lexical coverage for any language; language-ID winners change rather than converging. Held-out27 q-initial tokens (25 types), only7 have q-deleted bases in the discovery vocabulary. Examples supported qokain→okain, qol→ol;20 others not predicted, including qotcheea, qofcheol, qokedydy, qotocthey, qkory, qokeshdy. Absence from401 discovery tokens is weak evidence, not proof that q cannot be a prefix. It supplies neither consistent linguistic forms nor a coherent reading; q could be a real affix/sign rather than null. Do not equate 'not predicted' with an empirical contradiction of every prefix hypothesis.
- **Correlated alternate readings:** all108 selected H loci matched by one coverage-maximising alternate per passage (C/F/V/U priority on ties);57 have identical cleaned token sequences,86 the same certain initial token. No extra sample counts. Specific association-sensitive negative example: H f99r.31 has sheol, F has cheol; H f70v2.23 otaral, C otalal. Alternate disagreements are not independent votes and do not show which reading is right.

After frozen scoring, displayed six validation excerpts once and recorded their first textual impressions in phase2/validation_impressions.md. They evoke the same weak A/B/C/D associations but supply no continuous named-language reading. Those impressions are post-score informed, not an independent blinded analyst. Passage selection audit on exposure identified **V03 as a discontiguous composite**: f99r P0 lines30,31 then41–44 skip intervening other-kind records; D04 already marked as skipping Pt rows. Correction to checkpoint8 sentence 'other prose windows use consecutive numeric physical rows': V03 does not. Do not silently resample after seeing results. Keep original deterministic selection and report both composites; add a sensitivity summary excluding them. Labels too can be archive-order rather than spatial-order windows. The sample is108 selected records, not108 consecutive lines of prose.

## 2026-12-06 checkpoint 11 — audit, independent visual check, phase conclusion

Supplementary independent scan inspection actually performed with PyMuPDF and view_image: local PDF page131 labelled `71v and 72r`, Image ID1006203, and page176 labelled `99r`, Image ID1006246. Both rendered at1.3x to /tmp/voynich-phase2-{label}.png. On the first, four adjacent diagram panels contain rings, small figures and peripheral writing; labels are arranged around diagrams, not consecutive prose. At this overview resolution no exact f72r1 label/glyph identification was possible, and panel-to-locus mapping remains unresolved. On99r, several bands of writing alternate with rows of drawn plant parts and large vessel-like forms; short isolated text occurs near objects. This corroborates the need to preserve label/prose and block distinctions. **Neither image was read as Hebrew, Latin, or any other language.** These visual checks do not resolve H sheol versus F cheol. Images add independent layout evidence, not independent endorsement of EVA spellings.

Final script audit: added automatic sample-span flags without changing the selected loci. Discontinuous prose D04 and V03 remain disclosed, not resampled; excluding them retains every remaining held-out construction result (five withheld passages: V01,V02,V04,V05,V06, three prose and two labels). Labels are exempt from prose-contiguity assumptions; V05 archive records are themselves nonconsecutive. Fixed redundant scratch null computations to use a shared shuffle across candidate models. Final identity endpoint-null mean5.42249 replaces preliminary5.42127; all conclusions unchanged. Final rerun justified by this code audit and sensitivity addition. Removed misleading result key 'contradicted' in q-base coverage, using 'not_predicted': vocabulary absence is not a demonstrated false mapping. Counts independently verified:401 discovery tokens,214 validation,615 total (not402 discovery).

Exploratory **prefix-deletion control**, added after first outcomes (not an extra language search): q7/27 bases seen in discovery, y1/6, o4/56, d15/20, s3/22, p1/3. These are unmatched descriptive controls, not a significance test. High d-deletion coverage (largely familiar aiin-type bases) shows that finding lexical twins cannot by itself justify calling a sign null or identifying an affix. No new deletion rule promoted from this result. q-only deletion remains the sole transformed identity-reading hypothesis tested.

### Updated hypothesis ledger for phase 2

| ID | Observation | Candidate explanation | Alternatives | Frozen test / falsifier | Result | Confidence | Next discriminating test |
|---|---|---|---|---|---|---|---|
| A2 | shol/sheol/shor/al/alf-like EVA strings recur | Semitic-looking direct spelling (Hebrew/Aramaic/Arabic association) | Chance fragments, EVA convention, cipher, another language | Same fixed direct reading should cover continuous unused units and give stable linguistic correspondences | No continuous reading or mapping; low toy-reference lexical coverage; language rankings unstable; H/F sheol/cheol disagreement | Very low identification; association real as appearance only | Independently establish glyph readings, then freeze an actual sign/morpheme mapping with held-out tests; modern corpus test does not reject Semitic ciphertext/shorthand |
| C2 | sol/dar/or-like short forms in separated passages | Latin/Romance direct spelling association | Chance short strings, Semitic associations with same letters, code | One language/mapping must explain surrounding units, not change languages token by token | No stable reading; Spanish comparison weak; no Latin corpus available, so Latin not statistically tested | Very low | Real historical Latin/Romance prose and abbreviation corpora; explicit expansion rules before unseen passages |
| B2 | Related token frames across distant prose and labels | Agglutinating morphology or slot grammar | Cipher, abbreviation, artificial/nonsemantic construction | Discovery-trained fixed construction model should outperform endpoint-preserving shuffles on unseen passages; named morphology would need consistent meanings | Structural prediction succeeds in all6 withheld passages, both encodings; no linguistic morpheme values or language identity supplied | High for shared construction; low for linguistic interpretation | Compare explicit morphological and finite-state competitors with complexity penalties and scan-validated segmentation |
| Q2 | qok/ok and qot/ot-like pairs | Initial q is a removable null | Real affix, phonetic sign, conditional allograph, arbitrary family resemblance | Delete initial q only; expect repeated linguistic forms/lexical coverage gain on unseen passages if sufficient for direct reading | No lexical coverage gain;7/27 held-out bases in thin discovery vocabulary; alternative prefix deletion often yields twins too | Low for null hypothesis; open for other q roles | Position/frequency/length-matched prefix controls plus actual sign reading and reversible mapping |
| D2 | Short labels share prose stock and related stems | Names, abbreviations or categorical notation | Full words, inflected language, generated labels, mixed systems | Shared construction should predict labels; semantic candidate must also predict independent label relations | Construction generalises to labels; diagram relations verified only at layout level, no meaning supplied | Moderate formal link; no semantic identification | Blind spatial label inventory and independent relational predictions |

### What this phase establishes, and what would change it

(a) Several visual associations can be stated, but they conflict and depend on EVA conventions. (b) Limited native-script statistics show partial similarities to different languages, while tokenwise spelling models place the material outside the tiny reference distributions and choose inconsistent winners. (c) No stable manuscript-sign/token to linguistic-form mapping has been proposed successfully. (d) No coherent passage interpretation or independently predicted meaning has been achieved. Absence of c/d is the actual identification outcome; it is **not** evidence that c/d is impossible.

The strongest positive result is a fixed, transferable internal construction pattern shared across widely separated sample strata, including labels. The word-order-invariance negative control sharply limits that result: these experiments would score an arbitrary permutation of a passage equally well. A constrained artificial system, language through a systematic encoding, abbreviations, and mixtures all remain viable. More fluent model-generated translations would add no evidence.

Evidence that would change the identification assessment: a small explicitly stated mapping or expansion system that predicts uninspected signs/forms/relations across distant passages, resolves common units consistently (including negative cases and transcription alternatives), and supplies grammar/content constraints which outperform equally flexible language and nonsemantic controls without retuning. A few lexical matches or a high language-ID rank would not change it.

Ranked next steps:
1. Resolve sampled ambiguous glyphs and boundaries against high-resolution Yale images using a blind annotator, especially association-bearing sheol/cheol and label stems; keep diagrams' spatial order. Without a reliable sign inventory, candidate phonetic readings are poorly specified.
2. Obtain public, genuinely historical and genre-matched corpora, including Latin abbreviation examples and consonantal/abbreviated Semitic texts as well as unrelated controls. The local software corpus is an honest calibration/failure demonstration, not a historical identification benchmark.
3. Freeze and compare explicit stem/affix, finite-state and shorthand models on new entire folios/quires, controlling line position and segmentation. Require gains on longer-order structure; the current model cannot inspect syntax.
4. If a candidate mapping emerges, lock it before exposing further passages and require independent label/diagram or grammatical predictions, counting failures as well as hits. Do not rank languages by a handpicked feature or propose a translation merely to fill the gap.

Reproduce: `python3 research/phase2_sample.py` (metadata only; --show discovery/validation intentionally exposes excerpts), `python3 research/phase2_references.py` (local installed MO files only), `python3 research/phase2_compare.py`. References include exact local file SHA256s; generated equal_samples.json allows auditing the token-limited samples. Corpus/profile results and per-passage positive/negative outcomes in phase2/comparisons.json. Discovery and held-out impressions are distinct Markdown artifacts. Approximate selected-excerpt prompt footprint~2000 tokens (5817 characters/3; not an actual runtime count), plus bounded notes/results; no archive or1.7MB JSONL dump and no subagent context duplication. Actual sample615 word-like tokens is a different measurement from model input tokens.

Final phase2 verification (2026-12-06): Python AST syntax checks passed for all three new scripts; every phase2 JSON parsed; sample totals and withheld exclusions verified programmatically. All five phase1 source-manifest hashes still match. phase2/audit.json records source-integrity checks and artifact hashes; generated phase2 artifacts total approximately574KB before the audit file. No commits/pushes/publication. `git status --short` still reports only research/ as untracked. No attempt to claim an executing model's total input-token usage: unavailable here. Durable continuation point is checkpoint11 ranked tests, with the key conclusion that no linguistic mapping or coherent repeatable reading has emerged, while transferable word-internal construction has been positively predicted.

## 2026-12-06 checkpoint 12 — advisory recommendation after phases 1–2

Authorship/provenance: Flo's Lobster.
Scope: reviewed saved phase1 findings, checkpoints7–11, phase2/REPORT.md and the small inventory summary. No transcription reprocessing, theory search, new experiment or training. Only this checkpoint appended.

**Recommendation:** defer Voynich-only open-weight LLM fine-tuning; prioritise an independent, blinded glyph/boundary reliability audit. The current P0 sample has33,329 usable units, not33,329 paired plaintext examples; alternative transcriptions and extra epochs do not add independent evidence. A language-model objective rewards imitation of its input, including editorial segmentation, hand/layout conventions and possible artificial generation. Lower loss, convincing completions, embeddings or fluent proposed translations do not identify plaintext. Open weights improve inspectability, not semantic grounding. A later small model may be useful for calibrated missing-sign prediction or uncertainty modelling; require a fixed evaluation task, simple baselines, grouped holdouts and known-ground-truth recovery controls first. Do not generate translation pseudo-labels to train and then validate against them.

**Current warrant:** reproducible word-internal ordering across distant prose/labels; position and inherited section associations. No identified language, sign-to-linguistic mapping or meaning-bearing prediction. Construction scores ignore word order; shuffle rejection does not distinguish language from a finite-state generator. Section effects remain confounded; paragraph p/f analyses partly circular. Local modern technical comparisons cannot reject historical/cipher/shorthand versions of languages.57/108 whole-line alternate agreements are not a glyph-error rate;127 explicitly uncertain P0 slots are not a measured total uncertainty rate.

**Single best next experiment:** preregister a scan-to-transcription reliability study, with a4-face calibration pilot and a target24 fresh faces from distinct folios spanning >=6 quires and all8 illustration classes where feasible. Inspect metadata overlap before selection: match hand/quire/layout where overlap exists, report non-identifiability where it does not. Select continuous coordinate-mapped prose windows and separately mapped labels, approximately10–12 rows per face (~240–288 rows, a few thousand units; not a powered test of rare signs). Keep all calibration/discovery material outside the final held-out quire groups. Prerequisites: native-resolution independent Yale images with verified locus mapping, written annotation scheme, two independent readings with at least one suitably trained human, and an adjudicator. If unavailable, call it a pilot, not independent validation.

Separate tasks: layout/block boundaries from glyph-blurred row/spacing views without H markers; glyph shapes/gaps from randomised crops without H/EVA guesses, language candidates or position-effect expectations. Freeze shape-to-EVA correspondence on calibration material; retain ambiguous shape/split/merge alternatives and continuous gap measurements instead of forcing consensus. Preserve the existing H file. Controls: same-locus alternate readings as paired evidence; no alternative-row pooling; basic/coalesced/independently annotated representations; endpoint-preserving shuffles; first/middle/last positions; matched hand/layout strata; quire-group resampling. For each frozen encoding, evaluate whether the existing construction-score advantage survives on the independently read held-out material. Choose practical effect margins and necessary sample size from the pilot before unsealing the main test.

Falsifiable outcomes: reproducible shape/gap distinctions and a positive held-out score advantage across admissible readings support a robust structural phenomenon, not meaning. An advantage that disappears/reverses under equally defensible readings or within comparable strata invalidates that claimed invariance and directs effort to transcription/layout effects. Large disagreement or wide grouped intervals is inconclusive, not absence of structure. With~250 audited rows, a residual p-initial continuation event near1% would yield only a few events; do not claim to resolve that rare-effect question without a larger, power-justified sample. Planning estimate: pilot1–2 person-days; complete audit roughly1–3 person-weeks, dominated by independent annotation/adjudication and image quality, with no GPU requirement. These are estimates, not measured commitments.

**Ranked subsequent work:** (2) map confound overlap and compare position/hand/layout-aware unigram, Markov and explicit finite-state/morphological models with whole-quire holdouts; test additional word-order prediction against within-stratum shuffles, not only word-internal imitation. Budget~2–5 analyst-days after usable annotations; if section and hand/quire never overlap, section-versus-hand attribution is unidentifiable, regardless of classifier accuracy. (3) Build a small meaning-bearing benchmark from spatially verified labels and independently defensible external anchors, if any exist; freeze mappings before inspecting targets and use matched decoys/frequency/layout baselines. Label–picture association alone establishes at most reference, not a translation; if anchors are insecure, do not manufacture semantic ground truth. (4) Acquire historical/genre-matched language and abbreviation corpora and test specified transformations against unrelated and synthetic controls with matched model freedom; then consider a small open-weight experiment only if it answers an evaluation question simpler models leave open. Corpus curation/semantic expertise, not training throughput, is the likely bottleneck. A proposed decipherment must predict unused linguistic forms and independently checkable relations/content consistently, including failures, rather than merely improve perplexity.

## 2026-12-06 checkpoint 13 — bounded metadata identifiability audit

Starting point: phase2/REPORT.md and checkpoint12; inspected local README and archive schema only as needed. New metadata-only scripts: `research/audit_metadata.py` and `research/validate_metadata.py`. Deliverables: `research/metadata_audit/REPORT.md`, faces.csv, seven class cross-tabs, summary.json, metadata_evidence.json and validation.json. No prior outcome analyses rerun, models trained, semantic hypotheses inferred, web data fetched or sources/PDFs modified.

**Decision:** inherited metadata cannot support a fully hand/quire/layout-adjusted eight-class comparison or an all-class leave-one-quire-out evaluation. All 225 H logical faces (5,216 records) have I/Q/P, but only159 have header hands and196 Currier language. A8/Z12 have no header hands; B20 occurs only in quireM and S23 only in T; A8 only in I. These folds remove a class entirely from training. Unknown hands are not one matched scribe; Currier hand and language are distinct historical attributes, not independent modern annotations.

Retained discrepancies: f57v header omits hand/language while commentary says2/B; f100r/v omit hand while commentary says4?. No incompatible repeated header values found; all alternatives and provenance preserved, parser conflict behavior validated. Strict hand status:159 usable,64 unknown,2 qualified. Section commentary also differs: f1r/f66r/f85r1 have T versus Stolfi unk; f86v5 C versus unk. Source warns of I-by-adjacency; full coverage is not independent certainty.

Known hand + same quire + whole-face family signatures leave H15:T1 in A/hand1 and C3:T1 in N/hand3. Full kind signatures leave only f1r/f8r, one face per class. Shared P0 permits H2:P2 in O/hand4 (f87r/v, f88r/v), only two folios; N C4:T1 still occupies only folios85–86. No controlled class contrast replicates across quires. These are local pilot possibilities after prior-exposure checks, not a basis for a global section attribution.

Units:225 logical locators reference102 physical folio numbers and236 panel identifiers;214 single-panel and11 multi-panel groups. Numeric side suffixes occur on42 locators but are not complete foldout flags. f101r/v each span two panels despite no suffix; no-H fRos spans portions of85/86. Panels/Folio/Bifolio comments exist but supply no scan coordinates. H-record kinds are layout proxies, not independent image annotations. The archive's documented external UNITS table is not present locally.

Practical implication: checkpoint12's24-face/≥6-quire/all8-class reliability target can provide broad coverage, not full matching. Preserve the4-face calibration separation, mark unmatched/unknown strata, verify scan/label coordinates, and obtain independent hand/layout evidence before interpreting class effects. Do not select or declare fresh held-out faces from this audit alone.

Validation passed: syntax, independent locator counts, missing/conflicting parser fixtures, metadata-only evidence keys, cross-tab totals and deterministic rerun. All five original source-manifest SHA256/byte counts match; artifact/script hashes recorded in validation.json. Git status remains only `?? research/`; no tracked changes, commit or push. One early schema-search command inadvertently displayed several record bodies; this breached the requested output restriction, was acknowledged, and subsequent inspection and all artifacts were metadata-only. No full archive dump occurred.

Flo's Lobster

## 2026-12-06 checkpoint 14 — frozen bounded word-order protocol (before outcomes)

Flo provisionally authorises public H as the best available manuscript representation; this is not proof of perfect accuracy. Independent scan alignment is not a prerequisite for this test. No web, source edits, semantic inference or LLM training. Read compact phase2 and metadata reports/checkpoints; do not print transcription bodies.

**Frozen split and scope.** Five cross-validation folds: SHA256 of numeric physical folio identifier modulo 5. All sides/subpanels of a folio remain together; verify Panels physical-folio metadata, union any overlapping folios before hashing. No random line split, hyperparameter selection, or independent freshness claim (earlier analyses have seen material). Primary population: H records with P-prefixed kinds; L-prefixed labels are assessed separately and descriptively, never pooled with prose. C/R records excluded: archive order is not verified spatial order. Local parser `clean(body,'split')` supplies certain lowercase tokens and None uncertain slots; None resets preceding-word context, segment/record boundaries reset it too. Existing parser removes comments/editorial !, respects interruptions and excludes unknown punctuation; retain slots and count them. No bridging uncertainty or records. No minimum word frequency or length exclusion, no rare-word identity vocabulary. Use all eligible certain tokens including endpoints; separately report movable slots. Markers and exact kind condition positional models. Empty segments contribute no predictions.

**Representations, models, metric.** EVA components primary; fixed common coalescence ckh/cth/cph/cfh/ch/sh sensitivity. Both have training-only symbol vocabulary, one explicit OOV symbol, and word END. Metric: total held-out negative log2 probability divided by certain tokens (bits/token, including END); also bits/predicted symbol. Positive gain = baseline loss minus context loss. Prior-matching negative control: token-reset character trigram with additive .1 smoothing and two START symbols, as phase2 (explicit OOV mapping now makes distribution proper). Simpler baseline: additive-.1 component unigram. Position model: character trigram counts conditioned on (exact kind, archive marker, segment position category), interpolated with tokenwise trigram using count/(count+20). Categories: first, last, or interior early/middle/late thirds based on slot index/segment length. Context model adds preceding token's (first component,last component,length capped at 4) to that positional trigram, count/(count+20) interpolation with position model. At boundary/after uncertainty use position model. No raw unique-word predictor: bounded compositional context and character emissions give unseen words finite probability, sharing evidence across rare tokens. Fixed strengths, no tuning. Incremental order estimate is position-model minus context-model loss, not unigram minus context.

**Frozen controls and uncertainty.** Seed 61408. 49 held-out permutations with frozen real-training models for each encoding: (1) shuffle certain interior tokens within each segment and position-third; (2) shuffle within logical page, exact kind, marker and position-third. Both preserve each page's token inventory, endpoints, uncertain slots, record lengths, position categories and component composition; control1 additionally preserves each line/segment inventory. Short/constant strata may remain unchanged; report movable/changed counts. Negative-control tokenwise score must be invariant. Position score is also invariant by construction. Additionally 19 train-and-test shuffled refits per control, independent permutations on each side of the fold, same smoothing and split; report their gains and compare observed gain against them. Permutation lower-tail p for frozen-model loss, upper-tail p for refit gain, with finite resolution explicitly given. Report fold and folio paired gains, and 2,000 physical-folio cluster bootstrap replicates of pooled incremental gain (descriptive 95% interval, not independent-manuscript inference). Primary success requires positive real incremental gain, positive observed-vs-both-control gain advantages, and bootstrap lower bound >0 under both encodings; do not optimise after results. Labels: real scores and inventory-shuffle checks only; no spatial/syntactic inference. All fixed control replicates retained, no outcome-based exclusions.

**Quire feasibility and limits.** Verified Q headers exist but prior metadata audit finds no replicated strictly hand/quire/layout-matched cross-class contrast; an adjusted all-eight-class LOQO design is infeasible. Do not invent such folds. This test instead estimates pooled new-folio prediction within the archive; it does not estimate quire transfer or isolate hand/section. Numerical folio bootstrap does not remove bifolio/quire dependence. A positive is structure only, not syntax, semantics or translation. A null is bounded by the chosen preceding-word shape and character model, parsing, and perturbation strength. No assertion that this exhausts word order.

Save script, protocol copy/hash, folds, aggregate outcomes, controls, exclusions, source hashes and validation under research/word_order/. Validate fixtures, probability normalisation, fold separation, permutation invariants, deterministic rerun, and compare all five original source-manifest hashes before and after. Report git status. 

Flo's Lobster

## 2026-12-06 checkpoint 15 — bounded held-out word-order result

Completed checkpoint14's frozen test with public H provisionally authoritative; no independent scan audit was required, no source was changed, and no web data, meanings, translations or LLM training were used. All 5,216 saved H records equal a fresh local source parse; no transcription bodies were displayed. New standard-library scripts: `research/word_order_test.py`, `research/validate_word_order.py`, `research/word_order_report.py`. Aggregate report, fixed protocol copy, full control replicates, fold assignments, per-folio loss totals and validation are in `research/word_order/`; an independent complete rerun is retained in `research/word_order_rerun/`.

**Result: small positive pooled order gain beyond construction and position.** Five physical-folio-grouped folds score 34,355 certain prose words from99 folio groups. EVA tokenwise trigram11.48004 bits/word; position baseline11.28420; context model11.23549. Incremental gain **0.04871 bits/word**, descriptive2,000-folio-bootstrap95% interval **[0.02521,0.07212]**, about0.43% of positional loss. Common EVA coalescence gives11.25494→11.21322, gain **0.04172**, interval **[0.01671,0.06691]**, about0.37%. The frozen primary criterion is met. All five EVA folds are positive; coalesced folds2 and4 are negative, so this is not uniform fold replication. No test component was OOV; all words, including unseen word forms, are nevertheless scored compositionally with smoothed finite probabilities rather than a rare-word identity vocabulary.

**Controls:** actual-order context loss beats49 frozen-model shuffles under each line/page inventory control in both encodings (p=.02, resolution floor). Real gain exceeds mean gain of19 independently train-and-test shuffled refits per control in both encodings (p=.05, resolution floor). EVA actual-minus-refit gain advantages: line0.13617/page0.19111 bits/word; coalesced0.13128/0.18662. Frozen-model actual-versus-shuffle loss advantages: EVA0.16386/0.29566; coalesced0.15886/0.28636. All unigram, prior-matching tokenwise trigram and positional scores remain invariant in every held-out shuffle. First replicate changes13,344 of21,350 movable line-stratum slots, or23,276 of24,676 page-stratum slots; endpoints/unknown slots remain fixed. Short or constant strata can retain order, limiting perturbation strength.

Labels kept separate:1,021 certain words, gains0.00338 EVA/0.00448 coalesced with both folio intervals crossing zero; no label-order effect established, and archive order is not verified spatial order. Unknown slots: prose137, labels25; these reset context. Excluded72 C and142 R records. Exact kind/marker and endpoint/interior-third position effects are conditioned on; finer absolute positions remain a limitation. Record/segment boundaries also reset context.

**Interpretation:** immediate preceding-word shape carries a small held-out predictive signal beyond this internal-construction and position model, conditional on H/parsing. Repetition, copying, nonsemantic generation and local construction rules remain explanations. This is not evidence of syntax, semantics, a named language or translation. It is not a universal model of word order. Grouped folds prevent same-physical-folio leakage but share section/hand/quire effects; the bootstrap does not remove bifolio/quire dependence. Prior audit supplies no replicated strictly matched cross-quire class contrast, so no adjusted all-class LOQO or quire-transfer score is fabricated. H remains a provisional representation, not proven accurate.

**Validation:** `python3 research/validate_word_order.py --compare-rerun research/word_order_rerun` passes source-parse provenance, proper probability/OOV fixtures, uncertainty resets, permutation inventories/endpoints/position invariants, grouped separation, aggregate reconciliation and exact deterministic rerun. During computation, repeated training observations were counted together and repeated probabilities cached; independent count/prediction fixtures and byte-identical complete rerun verify unchanged mathematics. No statistical design or hyperparameter changed. Protocol SHA25692120c79e3a2012a48002b8f2cb15bd00690007d2fac41fdf355173038b146f3; results SHA25609bab4cfd76fe58ec926ac19e42156090101c3941eabd5b5cec9b745a542e027. All five original source SHA256 values and byte counts match the original manifest before/after and at validation. Git status remains only `?? research/`; no tracked changes, commit or push.

Flo's Lobster

## 2026-12-06 checkpoint 16 — frozen previous-word feature ablation

Authorship/provenance: Flo's Lobster. Continued from completed checkpoint15 with public H as the working best available transcription. New scripts, frozen protocol, full per-folio/model/control results, report, validation and independent rerun are all under `research/word_order_ablation/`. No prior script/result, source or transcription changed; no raw transcription bodies printed. This checkpoint is the only append outside that directory. No web, new transcription, model tuning, semantic mapping, commit or push.

**Verified implementation and freeze:** `shape(w)=(w[0],w[-1],min(4,len(w)))`; basic EVA uses individual lowercase characters, coalescence uses component tuples, so capped length is component count. Training uses observed shapes; scoring shapes use mapped components. Context is a joint tuple under exact kind/marker/segment-position and current within-word trigram history. Removing fields pools context counts before the unchanged strength-20 interpolation; it is not zeroing fitted coefficients. Frozen before scoring: full F+L+N, all six nonempty proper subsets, and position-only directly (no empty-tuple/presence layer), with each partial subset compared to full and position. Identical five physical-folio-grouped folds, encodings, target events including END, training-only vocabulary/OOV, additive .1 smoothing, parser, uncertainty/boundary resets and separate P/L populations. Protocol SHA256: 05fc5da226c54fc1dd8da09ce019caffb2874a9935917bff559e24ac2c31e87e.

**Prose, 34,355 tokens / 99 folio groups:** removing previous last (F+N) changes position gain from full 0.04871 to -0.08849 bits/token in EVA, and from 0.04172 to -0.09472 coalesced. Full advantage over F+N is 0.13720 [0.12296,0.15059] / 0.13644 [0.12222,0.14933], respectively. F+N, first-only and length-only are worse than position in every fold under both encodings. Previous last is therefore the most consequential field within this fixed model set, not a unique/additive information allocation.

Dropping length leaves gains 0.03317 EVA / 0.02242 coalesced; cost versus full 0.01554 [0.01087,0.02049] / 0.01930 [0.01473,0.02429]. Dropping first leaves 0.04529 / 0.02026; cost 0.00341 [-0.00879,0.01618] / 0.02146 [0.00838,0.03575]. First-field increment is weak in basic EVA and encoding-sensitive. Last-only gains 0.02897 [0.00203,0.05464] / 0.00983 [-0.01793,0.03608]. Full has the lowest observed loss among frozen models in each encoding; this is descriptive, not selection or optimisation. All contrasts have paired 2,000-physical-folio-bootstrap marginal intervals and fold-by-fold signs in REPORT.md/results.json.

**Matched order control:** 19 original line-stratum independent train/test shuffled refits, each shared across all subsets. Inventories, endpoints, unknown masks, position categories and baseline invariance verified. First replicate changes 13,344 / 21,350 movable held-out slots. Every subset has negative mean position gain after shuffled refitting. Full null gains -0.08746 EVA / -0.08957 coalesced exactly reproduce checkpoint15 within numerical tolerance. Real-minus-control gains are 0.13617 / 0.13128 for full, versus 0.15468 / 0.14892 for L+N: raw loss ranking does not establish a larger order-specific advantage for full. Full-versus-F+L advantages already average 0.01251 / 0.01673 in shuffled controls, close to actual 0.01554 / 0.01930; full-versus-L+N advantages average 0.02193 / 0.03910 in controls, greater than actual 0.00341 / 0.02146. Full-versus-F+N actual advantages 0.13720 / 0.13644 exceed control means 0.04764 / 0.05552. These control comparisons are descriptive point estimates, not clustered intervals for adjusted effects. No p-values or conditional-control success gate added.

**Interpretation/limits:** the pattern is consistent with useful preceding-last-component conditioning offset by context-estimation costs. Pooling, redundancy, partition sparsity and fixed shrinkage prevent causal or additive feature attribution; controls show effects even after destroying the preserved order. All comparisons are exploratory and unadjusted across six partial subsets, two baselines, two encodings, controls and labels; marginal intervals are not simultaneous coverage. No inference of syntax, semantics, language or translation. Folds share hand/section/quire effects; folio bootstrap does not remove bifolio/quire dependence. Finer within-third position, provisional H/parser boundaries and unchanged short/constant shuffle strata remain limitations. No fresh blind sample or quire-transfer claim.

**Labels:** separately trained/scored 1,021 certain tokens; full gains 0.00338 EVA / 0.00448 coalesced with intervals crossing zero. Every subset's real scores, folio intervals and fold signs are retained separately. Tiny mixed differences do not establish label order, and archive order is not verified spatial order. No new label control inference. Prose unknown slots137 / labels25 unchanged; C/R excluded as before.

**Validation:** complete independent rerun saved in `research/word_order_ablation/rerun/results.json` is byte-identical. `python3 -B research/word_order_ablation/validate.py` verifies independent pooled-count/event-probability fixtures for all subsets, proper normalisation, finite OOV scores, resets, all 5,216 saved H records against source parser, exact original per-folio full-context scores and fold assignments in both populations/encodings, all 19 original full-context line-refit gains, control invariants, aggregate totals, frozen protocol hash, all five original source SHA256/byte counts and 51 protected pre-existing artifact hashes. Original log prefix verified unchanged after this append. Detailed hashes/checks in validation.json. Reproduce with run.py, validate.py --rerun, report.py within the new directory. Git status remains only `?? research/`; no tracked changes.

Flo's Lobster

## 2026-12-06 checkpoint 17 — bounded overlapping/stateful coding signature

Authorship: Flo's Lobster. Tested Flo's proposal as a falsifiable model family, with public H the provisional working transcription and P prose primary; labels separately trained/scored. Read concise prior reports/protocols and relevant scripts; no raw transcription bodies printed. New protocol, reproducible standard-library scripts, results, report, validation, integrity manifests and complete independent rerun are under `research/overlap_coding/`. This append is the only change outside that directory. All 68 protected prior research artifacts and all five original source SHA256/byte counts remain unchanged. No source/transcription edits, web data, tuning, latent cipher search or LLM training.

**Formalisation and pre-score freeze:** U_i=g(X_i), S_i=h(U_i), C_i=E(S_{i-1},U_i) is a simplest one-step family in which source word i influences ciphertext words i and i+1. A restricted edge-carry instance puts incoming carry in the first component and current-word code in the remainder. Observable predecessor shape must proxy state for the proposed edge signature; overlap alone does not entail it. Carry can affect middle/end/length, be masked, or persist further in a recursive state machine. Exact syllable/glyph/state mappings cannot be tested without plaintext/alignment/state assumptions. Frozen protocol SHA256 `a7f0ae370190dd0fd144ff0b75756d69a75274a91e0f0fa4f37688f941fe7365` records measures, controls and interpretations before scoring. No outcome-based model or contrast selection.

**Frozen test:** unchanged checkpoint15 full predecessor shape (first,last,component count capped at four), trigram histories, additive .1 smoothing and strength-20 interpolations; exact kind/marker/position-third baseline; same H parser/uncertainty resets, physical-folio grouped folds, basic/coalesced EVA. All words still fit/scored including END. Primary component comparison uses the same >=3-component words: B=first-event gain, I=mean strict-interior gain, F=final-event gain; each eligible word has equal weight, including zero-gain words without a predecessor. Saved separate all-word first/interior/final/END loss buckets. Two thousand paired physical-folio bootstrap resamples give exploratory unadjusted marginal intervals; no simultaneous-coverage claim.

**Prose result:** 34,355 certain tokens, 99 folio groups; eligible words 31,743 EVA / 31,006 coalesced. EVA B=0.129314 [0.111404,0.146122], I=-0.012458 [-0.015368,-0.009471], F=-0.020743 [-0.024279,-0.016904] bits per eligible word. B-I=0.141772 [0.124179,0.157695]; B-F=0.150057 [0.131203,0.166513]. Coalesced B=0.123894 [0.103329,0.142390], I=-0.018740 [-0.022585,-0.014377], F=-0.017340 [-0.020617,-0.013955]; B-I=0.142634 [0.121842,0.160170]; B-F=0.141234 [0.120596,0.159378]. B and both contrasts are positive on all five folds in both encodings; interior/final gains are negative on every fold. Whole-word position/context scores reproduce checkpoint15 per folio within 1e-9 bits/word.

**Matched controls:** both original line/segment and page kind/marker/position-third shuffles; 49 frozen-training held-out permutations and 19 independently shuffled train/test refits per control/encoding, original seeds. All replicate per-folio totals, changes, ranges and fold reconstruction retained. Inventories, endpoints, unknown masks, position baseline component losses and eligible counts checked. First held-out replicate changes line 13,344/21,350 movable slots and page 23,276/24,676. The frozen narrow descriptive conjunction is met in both encodings: B, B-I and B-F lower marginal interval bounds exceed zero and each measure exceeds all four respective control means. EVA actual-minus-line/page refit B is 0.122987/0.162244; coalesced 0.130125/0.171954 bits/eligible word. No control p-values or control-adjusted confidence intervals. Some refit edge contrasts occur even after shuffling, so estimation costs matter.

**Assessment:** there is order-sensitive boundary concentration within this fixed predictor, compatible with the restricted observable overlap signature. Data do not identify overlap versus ordinary word-transition, copying or constrained-generation explanations. Exhaustively enumerated fair-bit toys illustrate first-edge overlap, middle-edge overlap and masked-first overlap; an ordinary word-transition generator has exactly the same distribution as the first toy. These algebraic checks are not manuscript evidence or fitted plaintext. Current-word history, sparse context partitions/shrinkage, component entropy and source correlations limit information attribution. The test does not cover carry across reset boundaries. H/parser uncertainty, finer positions, unchanged short/control strata, shared hand/section/quire effects and bifolio/quire dependence remain. No language, semantics, translation, independent freshness or quire-transfer claim. Labels: 1,021 certain tokens, tiny mixed effects with intervals crossing zero; no label boundary signature or spatial-order conclusion. Unknown slots remain P137/L25; C/R excluded as before.

**Validation:** `python3 -B research/overlap_coding/validate.py` passes direct event-probability/partition fixtures, proper normalisation, finite OOV, short-word/coalescence/reset checks, toy enumeration, reconstruction of bootstrap intervals/control summaries/frozen conjunction, all 5,216 H records against source parser, exact inherited folds/audits, old per-folio position/context scores, and every original whole-word frozen/refit control in both encodings. Complete separately executed rerun is byte-identical, results SHA256 `6bb7ff1eccaea998971e82efeb66c80baa07f7396e7cc4cb0e8cff743ee2fd4f`. All original source hashes/byte counts, protected artifact hashes and pre-append log prefix match; validate again after this append. Reproduce with run.py, report.py and validate.py --rerun in the new directory. Git status remains only `?? research/`; no tracked changes, commit or push.

Flo's Lobster

## 2026-12-06 checkpoint 18 — bounded external edge-language calibration

Authorship: Flo's Lobster. Continued checkpoint17 using only saved genuine phase2 translated software-message samples, no downloads or system-catalog rereads. Inspected phase2/REPORT.md, native corpus schema and prior estimator/parser/folds without displaying sample texts or raw Voynich. All new scripts, pre-score frozen protocol/hash, protected-artifact manifest, results, aggregate report, validation and independent rerun are under research/edge_language_controls/. This is a nonspecificity calibration, not an identification test; no plaintext inference, source changes, parameter tuning, LLM retraining, commit or push.

**Frozen comparison:** previous word-final character/component predicts current initial versus a smoothed target-initial baseline (.1 additive, strength20 interpolation). Every held-out word contributes one initial event; starts/reset words have zero gain. All 219 source-key-separated messages:174 training/45 held out. Native NFC/lowercase Latin orthographies en/de/fi/tr/es, retaining accents; no mechanical romanisation. Hebrew/Arabic/Russian and Chinese omitted for comparability. Alphabetic codepoint runs have combining-mark limitations, explicitly including lowercased Turkish dotted-I. No repairs after scoring. Existing split hash and ranks independently verified. 99 independent within-message train/test shuffled refits plus frozen-model shuffled tests; 2,000 paired token-weighted message cluster bootstrap draws. Exact counts, losses, OOV, all control/per-message scores and uncertainty are saved without text.

**Reference results (train/test tokens; gain bits/token [marginal95%]):** English1417/302, +0.035030 [-0.031182,+0.097048]; German1464/306, +0.061000 [-0.005642,+0.133610]; Finnish1073/240, -0.002105 [-0.078461,+0.081835]; Turkish1256/282, +0.067324 [-0.060869,+0.195370]; Spanish1650/355, +0.020894 [-0.062565,+0.091165]. Positive point gains4/5, but all baseline-gain intervals cross zero and none satisfies the pre-registered positive-baseline plus positive-order-advantage interval criterion. Real-minus-refit gains English+0.118338 [0.046003,0.188373], German+0.150326 [0.086633,0.222398], Turkish+0.162568 [0.045405,0.273832]; Finnish+0.066143 [-0.003012,0.139837], Spanish+0.068916 [-0.014324,0.138241]. Thus an order advantage appears in3/5 with intervals above zero, while a robust positive baseline gain is not established as common in this small reference set. Non-detection is not absence; estimation costs and low power matter. Translations share keys and technical genre, so languages are not independent replications.

**Comparable finite-data Voynich estimate:** unchanged physical-folio grouped folds and P parser, deterministic hash-ranked whole-segment selection,1417 training/302 test certain tokens per fold, same selections under both encodings and uncertainty resets. Fivefold pooled1510 test tokens/1270 adjacencies,239 segments/83 folios. Basic gain+0.126242 [0.084855,0.163005], coalesced+0.107932 [0.044173,0.160462]. Real-minus-refit+0.152537 [0.114572,0.186800] / +0.152691 [0.100614,0.198541]. Basic fold gains all positive; coalesced fold4 negative. Training usages total7085, not unique training data. Exact unique counts and per-fold counts/digests in report/results. Each fit uses comparable English budgets, but pooled Voynich test has five times the English token count, so intervals are not matched-power comparisons. No outcome-based sampling or reuse of prior fitted parameters. The simpler baseline/final-only model is not a scaling or replication of checkpoint17's full-shape position-conditioned component contrast.

**Assessment/limits:** modest ordinary-language order-sensitive edge gains are suggested; this calibration cannot establish that the full checkpoint17 boundary concentration is common, specific to overlap, or diagnostic of any language. A similar ordinary-language effect would show nonspecificity, not disprove overlap. Conversely inconclusive reference baseline intervals do not establish overlap specificity. Messages differ from manuscript segments in domain, lengths, tokenisation, orthography, repetition and reset structure. Related templates can recur across source keys; message/folio bootstrap is not domain/quire independence. Provisional EVA/components are not known letters/phonemes; prior exposure precludes freshness. No language identification, semantics or translation claim.

**Reproduction/integrity:** run run.py, report.py, validate.py --rerun in the new directory. Complete independently executed result JSON is byte-identical; fixtures check direct probabilities, proper normalization/OOV, boundary/unknown resets, inventory and baseline invariants, key/group separation and aggregate arithmetic. All pre-existing research files except the append-only running log and all five original source-manifest hashes/byte counts are protected and verified; old log prefix unchanged. See validation.json for completed checks/counts/hashes. Protocol SHA256 b87a382d896c0bbe48ad90765798bb298ed9a1e58e20627f0e1c65904575220f; result SHA256 df0c8ac49c33656ec7babc32fc0379055e893fe58c6f43edb8bc72e218350764. No prior output overwritten. Git status remains only ?? research/.

Flo's Lobster

## 2026-12-06 checkpoint 19 — licensed BFM historical French identity/substitution exploration

Authorship: Flo's Lobster. Tested Flo's clarification that medieval French could be implicated, with public H the provisional working transcription and no specific private proposal. Only the supplied Etalab-licensed BFM plain TXT was processed; no NCA/SRCMF data, registrations, contacts, external messages, LLM training, translations, commit or push. All new code/data/protocol/report and attribution are under research/old_french/analysis/. This is the only authorised append outside that directory.

Corpus snapshot: texts.zip11,957,733 bytes, SHA25674655832b87714a7d73282ab75db234d6e720ddfcec46ba28ab6c03381e3bcf9; BFM2022-metadata.xlsx28,835 bytes, SHA256d80ab2fb881a1623823d2d6048bc362168667cbf4f2efff3b95acbc33c2a4581. All219 TXT files match BFM2022 metadata exactly, zero unmatched/newer-only files;34,619,521 uncompressed bytes,6,387,393 normalised tokens,173 conservative source families.89 century14/15 texts contribute3,182,154 uncapped tokens. This local branch snapshot is not the portal-wide422-text BFM2026 release (~7m words,1 December2026, user-verified); upstream immutable commit/update date unverified. BFM/ENS de Lyon/IHRIM, individual authors/titles/DEAF, official GitLab and Etalab attribution retained. All exact sizes, dates, genres, orthographies, exclusions and matching files are saved; uncertain free dates are not guessed.

Original protocol SHA2566d0ae82dce5302b3852d6f1cd756388c128b0d31ed0fff0ef971e44166fe2642, frozen before numerical Voynich score inspection. Whole French source-family holdout; capped training2,417,010 tokens, earlier/later1,463,256/953,754. Certain P34,355 tokens /99 physical-folio groups in five grouped folds; P137 unknown slots excluded. Literal EVA identity, fixed injective21-symbol basic substitution, one prespecified23-symbol ch/sh sensitivity. Four-gram scorer, fixed smoothing, three seeds ×30,000 proposals per fit; no held-out key updates. Nine full and nine interior matched decoy refits per fold/representation, equal search flexibility, native unigram/trigram comparators. Complete195 fits /585 starts /17,550,000 proposals per run.

Continuation: the original processes expired at OpenClaw's30-minute timeout before saving fit values. Corpus/metadata/orthography preparations were reused. Exact integer-index/cost-cache optimisation matched six full synthetic original-optimiser trajectories; every completed start/fit now has an atomic content-addressed checkpoint. Disjoint future-fold workers used the original fold-loop body unchanged. No statistical/model/search design change or secondary pilot. Original run.py/protocol/old scripts remain unchanged. Original text bodies were not reopened during continuation; validation uses binary source hashes, archive directory information and saved derived inputs. The independent rerun repeats all searches/evaluations using separate caches, conditional on the same saved French scorer preparation, not a second end-to-end corpus preparation.

Positive calibration: 5/5 known random historical-French substitutions pass >=95% held-out character recovery. Recoveries: 1910:100.000%, 1911:100.000%, 1912:100.000%, 1913:100.000%, 1914:100.000%. Truth is used only for evaluation; shared reference pools and the harder26-symbol control alphabet are explicit limitations.

ch_sh: locked held-out French loss 5.087042 bits/event, native symbol trigram 2.024748; lexical token coverage 28.005%. Across-start mapping agreement 0.0000–0.4147, discovery-weighted across-fold 0.1513–0.4945. Interest clauses: {"all_folds_beat_all_controls": true, "both_paired_intervals_negative": true, "earlier_and_later_proxy_ranges": false, "mapping_stability": false, "positive_calibration": true}. Conditional paired-folio actual-minus-refit intervals: {"full": {"bootstrap_draws": 1000, "ci95": [-1.6560248534393243, -1.5302922404077677], "estimate": -1.5919683919511702, "groups": 99}, "interior": {"bootstrap_draws": 1000, "ci95": [-0.6988646913223189, -0.6011332052650241], "estimate": -0.6523676441449074, "groups": 99}}.

eva: locked held-out French loss 4.877675 bits/event, native symbol trigram 1.894247; lexical token coverage 27.623%. Across-start mapping agreement 0.0541–0.5228, discovery-weighted across-fold 0.1048–0.4984. Interest clauses: {"all_folds_beat_all_controls": true, "both_paired_intervals_negative": true, "earlier_and_later_proxy_ranges": false, "mapping_stability": false, "positive_calibration": true}. Conditional paired-folio actual-minus-refit intervals: {"full": {"bootstrap_draws": 1000, "ci95": [-1.9085783821626405, -1.7814422375633452], "estimate": -1.842629524841498, "groups": 99}, "interior": {"bootstrap_draws": 1000, "ci95": [-0.9067450864460908, -0.7766460429558131], "estimate": -0.8428895060494763, "groups": 99}}.

Assessment: predeclared conjunction passes in neither representation. This is exploratory evidence, not French identification or decipherment. All seed/fold keys, decoys, dated/genre-stratified per-text variation, OOV, suffix/length statistics, failures and conditional uncertainty are retained. Better than shuffles alone is nonspecific; native predictors have different parameter complexity. A broad-primary-scorer fit and later-only fixed-key transfer are not exhaustive searches over all Middle French orthographies. Finite optimiser and transcription/normalisation assumptions bound negative conclusions. Arbitrary syllabaries, homophones, resegmentation, expansions, overlapping/stateful schemes and other mappings remain untested, not ruled out. No candidate word lists or semantic readings.

Evaluation correction: before numerical Voynich score/key inspection, a separate hash-frozen note specified the protocol's discovery-frequency weighting on pairwise shared symbols. stability_audit.json reports that measure/gate separately from the original full-frequency reporting calculation; no key/likelihood changed. report_resume.py repairs a rendering-only apostrophe syntax defect in the preserved original report builder.

Validation: 21 categories passed; all195 fits/585 keys and all180 decoy shuffles reconstructed from saved derived inputs, positive recovery, source/fold separation, proper probabilities/OOV, folio/bootstrap/proxy arithmetic, original/prospective freezes, prior artifacts, source hashes and old log prefix checked. Full separately searched result bytes match: SHA256b19eac3fcabd153152567a2646b07f6ea3e5a93252c684f0142f4f79f2d3264e. All 95 protected pre-existing research/resource files unchanged. No original TXT member reread or transcription reparse during continuation. Reproduce/resume with resume.py, evaluate_resume.py, report_resume.py and validate_resume.py; REPORT.md, validation.json, RESUME_NOTE.md and integrity.json give bounds, dependencies, hashes and git status.

Flo's Lobster

## 2026-12-06 checkpoint 20 — conditional post-hoc French orthography sensitivity

Authorship: Flo's Lobster. Written retrospectively in checkpoint 23 from the committed artifacts in `research/old_french/orthography_sensitivity/` (commit 4079e60); the study's own scripts anticipated this append, but it was never made. The numbers below are copied from REPORT.md and results.json, not recomputed.

**Question:** do the checkpoint 19 French readings change if the i/j and u/v distinctions, which medieval spelling treats loosely, are merged? Rule frozen before evaluation: i,j→i and u,v→u, applied to the French scorer and lexicon training inputs and to the decoded held-out output. The ten existing `selected_start` keys (five folds × two representations) were reused without selection, fitting or retuning. The 27-outcome scorer, .1/10/10/10 smoothing, word resets, fifteen suffix strings, 173 French source families with their split/caps, and 34,355 held-out H/P tokens in 99 whole-folio groups were all unchanged. No source text was reread.

**Result:** lexical coverage (token membership in the discovery-French lexicon, not translation accuracy) rose from 28.005% to 31.451% for ch_sh (+3.446 points) and from 27.623% to 28.342% for basic EVA (+0.719 points). Four-gram loss fell by 0.236210 and 0.139079 bits/event. The two losses are computed over different collapsed events, so the drop is not evidence of a better model. Every fixed earlier/later reference-proxy range stayed unsatisfied (False→False) in both representations. Mean length and length histograms are unchanged by construction. The checkpoint 19 mapping instability is untouched: this check cannot validate a stable one-to-one substitution.

**Assessment:** conditional, post-hoc sensitivity on already-selected keys; not independent evidence, and no change to the checkpoint 19 conclusion that the predeclared criterion failed. Script SHA256 `84a3c0e121ae463e98a05c9f9f5e78e6d3f706dbc4569729a9bbc3971bd1bd24`; results `8c055d94cd765d776a01fe66a7fd33a6fff02a22476947a774645d5fc6d7169f`; report `b8d7b1995293d2f00e83040eb9668d6649e6804a43bcf014cca2f247848bf2bb`. Reproduce with `check.py --verify`; see checkpoint 23 for why that verification cannot pass after commit 2ac628b.

Flo's Lobster

## 2026-12-06 checkpoint 21 — historical-French cross-word edge calibration and folio robustness

Authorship: Flo's Lobster. Written retrospectively in checkpoint 23 from `research/old_french/edge_calibration/` (commits 2ac628b and 98dad47); the protocol called for this append but it was never made. Numbers copied from REPORT.md, FOLIO_ROBUSTNESS.md and results.json.

**Question:** checkpoints 17–18 found that the previous word's final component predicts the next word's first component. Is that edge association present in medieval French, and how large is it there? Frozen protocol SHA256 `3906c86cae1d517781eb8f04ce8162cd6a5420422042b5c379840cc7695ea4c0`. One statistic: pooled out-of-fold unigram minus previous-final-conditioned first-component log loss, in bits per target word, using the checkpoint 18 Model (train-only initials plus UNK, additive .1, strength-20 shrinkage) with no tuning. Data: all saved normalised BFM words in 217 retained texts (two excluded whole for unsupported runs), 6,259,603 tokens, 217 resets (source-text boundaries only); public H/P prose, 34,355 certain tokens in 99 physical-folio groups, 29,394 adjacencies, 4,961 segment/uncertainty resets. Existing five-fold groupings, 19 within-unit word-order shuffles (seed 21061408), 2,000-draw cluster bootstrap by source family or physical folio.

**Result:**

| Corpus / encoding | Held-out gain (bits/target token) | 95% cluster bootstrap | Shuffled-order refit mean |
|---|---:|---:|---:|
| BFM medieval French | 0.0635 | 0.0584–0.0682 | 0.00017 |
| Voynich H/P, basic EVA | 0.1586 | 0.1335–0.1790 | −0.00463 |
| Voynich H/P, ch/sh coalesced | 0.1660 | 0.1389–0.1878 | −0.00473 |

Voynich minus BFM: 0.0695–0.1159 (EVA) and 0.0753–0.1248 (coalesced). Shuffling word order removes the effect in both corpora. Because the statistic is unchanged under any consistent one-to-one relabelling of symbols, monoalphabetic substitution of French cannot produce a 2.5× larger edge gain with fixed word boundaries.

**Folio robustness (98dad47, descriptive, no refit):** every fold is positive (EVA 0.1039–0.1844). 82/99 folio groups are positive in EVA and 81/99 coalesced. Dropping any single group leaves 0.1551–0.1602 (EVA). The five largest contributors supply about 23.6% of the total gain. The effect is very uneven across quires: B −0.0028, C 0.0276, I 0.0111, but M 0.2417 (6,771 tokens) and T 0.2340 (10,662 tokens). Quires M and T hold half the prose tokens. Hand, section and layout are confounded with quire, so this is not a test of a quire effect.

**Assessment:** the Voynich boundary coupling is stronger than in ordinary medieval French under this statistic, and simple substitution cannot explain the difference. That fits extra local coupling between adjacent words, such as an overlapping or stateful encoding, but constrained generation or copying would also fit; it identifies no language or cipher. Limits: BFM resets only at text boundaries while the Voynich keeps segment resets, so boundaries are not matched; corpus and alphabet sizes differ; intervals condition on fitted folds. Results SHA256 `43267258fdd624f3778f7931f228a5e362be54709a54518bf1221f058fe9de4a`; run.py `94aa78c8b2943c45fa509c4ad5c8d973e4bf08626694d2c52135cfd8fd105e06`. The validator passed on the original machine with HEAD 4079e60 (validation.json).

Flo's Lobster

## 2026-12-06 checkpoint 22 — BFM editorial-punctuation reset sensitivity

Authorship: Flo's Lobster. Written retrospectively in checkpoint 23 from commit 7af5d01, which added the study without a log entry. Numbers copied from PUNCT_RESET_REPORT.md and punct_reset_results.json.

**Question:** how much does checkpoint 21's French edge gain change if editorial sentence punctuation resets the context? Frozen protocol SHA256 `2608fe57cce1c8e7d7f2e69dec8885d789b916e18a64ebd554aa7b23c74508bc`: same BFM ZIP (`74655832…`), same normalisation, exclusions, families and folds, same predictor. Two arms only: source-text resets alone, and additional resets wherever `.`, `?` or `!` falls between alphabetic runs. No Voynich rescore.

**Result:** the source-text-only arm reproduces checkpoint 21 exactly (0.06353 bits/token, tolerance 10⁻¹²). Punctuation resets (271,056 instead of 217) give 0.06558, a change of +0.00205 bits/token (3.2%); per adjacency 0.06353 → 0.06855. All five folds stay positive (0.06270–0.07363). The French-side estimate is stable under this rule. Voynich boundaries remain unmatched, so the cross-corpus comparison is unchanged.

**Corrections recorded here rather than in the frozen files:** (1) PUNCT_RESET_REPORT.md says the BFM archive and prior audit are not included and a clean checkout cannot rerun the study. That is wrong: `research/old_french/bfm2026/texts.zip` (matching the hash above) and `research/old_french/analysis/corpus_audit.json` have been tracked since 4079e60. (2) The commit also appended a pointer section to the checkpoint 21 REPORT.md in place. No hash manifest covers that file, so no validator breaks, but it departs from the no-in-place-edit rule. `validate_punct_reset.py` passes at 7af5d01 on macOS arm64 / CPython 3.12.3 (checked in checkpoint 23). Results SHA256 `7ef05b4a6d6176548a1d53535f9619c828c7d3277d4109863f836d572b6c29d9`; run script `60edb7e7bc7b45f0d0bfeb21a43359c5d5c4f1bf1495c4b8d31427ce8483e24f`.

Flo's Lobster

## 2026-12-06 checkpoint 23 — project aim, Python environment and cross-machine validation audit

Authorship: Flo's Lobster. Maintenance step before the next phase of work; no new analysis, model fit or Voynich scoring.

**Aim.** The ultimate aim of the project is to decipher the manuscript and translate its text. Checkpoints 1–22 are groundwork towards that aim: structural constraints, held-out tests of specific language and encoding hypotheses, and an evidence standard for any reading. None of them is a decipherment, and the scope lines of earlier checkpoints ("no decipherment attempted or claimed") describe what those steps did, not the goal. README.md, CONTRIBUTING.md and research/README.md now state the aim.

**Python environment.** Machines had been running different interpreters: the original runs record CPython 3.12.3 (the platform is not recorded; the Ubuntu message catalogues used in checkpoint 9 indicate Linux), this machine had Homebrew 3.14.7 without NumPy and the system 3.9.6, the README said `python` while the log notes `python` is absent and uses `python3`, and the root requirements.txt listed only reportlab. New canonical environment: `.python-version` = 3.12.3, `pyproject.toml` (`requires-python ==3.12.*`; reportlab, numpy 2.4.6, numba 0.65.1, llvmlite 0.47.0; optional `scans` group with PyMuPDF), `uv.lock` (uv 0.13.13), and a pinned `requirements.txt` exported from the lock for machines without uv. Run everything as `uv run python …`; `python3` in older documents means the project interpreter. `analysis/requirements.txt` under old_french stays as the historical record. SHA256: pyproject.toml `fd88a734…`, uv.lock `e48b27a2…`.

**Source manifest restored.** Upstream commit 7a3a474 (another machine) edited README.md and rewrote the README entry of `research/results/source_manifest.json` to the new hash. The manifest is the frozen pre-analysis record (checkpoint 6) and is itself hash-protected by edge_language_controls, old_french/analysis, overlap_coding, word_order_ablation and the edge-calibration results, so the rewrite broke all of their validators. Restored the original bytes (SHA256 `6064361da1d556138e600f1c4a8f83668abe342c1e30805cbb5e4d2934b5117a`). Its README entry (`cb0dbc96…`) now intentionally differs from the edited README; the historical validators must be run at a commit where the README still matches (below).

**Release PDFs.** The two manifest PDFs are gitignored, so no clone can pass any validator that calls `integrity()`. The v1.0 release assets match the manifest exactly (GitHub digests b048d098… and c78fe727…, confirmed by download). New `scripts/fetch_sources.py` downloads them into `assets/` and `output/` (optionally into another checkout) and verifies them.

**Reruns performed, and why.** To find out whether interpreter or platform differences matter, and which validator failures were substantive, I ran the following in scratch clones at 98dad47 with the PDFs restored, on macOS arm64. Nothing in the main checkout was rerun or overwritten.
1. Phase 1–2 stdlib analyses (`analyze_structure.py`, `run_controls.py`, `phase2_sample.py`, `phase2_compare.py`) under CPython 3.12.3 and 3.14.7. Under 3.12.3 every output was byte-identical to the committed results. Under 3.14.7 the only difference was the recorded `"python"` version string in inventory.json and summary.json.
2. Every documented validator under 3.12.3 with the locked packages. Passed as written: validate_metadata, validate_word_order (`--compare-rerun`), word_order_ablation. Failed as written:
   - overlap_coding, edge_language_controls and old_french/analysis `validate_resume.py`: their protected lists include seven `research/__pycache__/*.cpython-312.pyc` files that were never committed (bytecode embeds source mtimes, so they cannot be reproduced). With only those entries removed, and the hashes chained through later manifests in the scratch clone, all checks pass. `validate_resume.py` passes 21 checks and reproduces results hash `b19eac3f…`, so checkpoint 19 reconstructs on a second platform.
   - edge_calibration `validate.py`: its rerun differs from the original run in the last bits of 457 floats (max relative difference 2.85×10⁻¹⁴). It also requires `HEAD == origin/main` with no diff, a live-state check that fails in any later or local checkout. With a 10⁻¹² tolerance, its fixtures, totals and protected hashes pass.
   - orthography `check.py --verify`: its rebuilt model tables differ from the originals by at most 2.1×10⁻¹⁶ relative, and exact equality is required; integer counts are identical. Its whole-tree snapshot must equal a 1,723-file list that includes `.pyc` files and the root files and excludes everything added later, so it cannot pass at any commit after 2ac628b. A full pass was not demonstrated.
   - old_french/analysis `validate.py`, the original validator that `validate_resume.py` superseded after the timeout: fails at `refs == results['french_heldout_texts']`. Not investigated.
   - `validate_punct_reset.py` passes at 7af5d01.
3. Validators also rewrite their own validation.json (recording live `git status`). Later studies protect those files, so running one validator can break the next. Scratch clones were reset between runs.

None of the diagnosed failures points to a changed reported result: they are checks of repository state, uncommitted caches or exact float bytes. Nothing that would need a full experiment rerun (word_order_test, ablation/overlap run.py, the checkpoint 19 key searches, run_punct_reset) was rerun. Frozen validators and manifests were not edited. research/README.md records the per-study status and the clone-based validation procedure, and CONTRIBUTING.md now has rules for new protection manifests and validators: no README, caches or live git state in manifests; no overwriting files a later study may protect; float tolerance across platforms.

**Other inconsistencies, recorded rather than changed.** Statements in checkpoints 6–19 that nothing was committed or pushed and that `git status` shows only `?? research/` were true when written; everything was committed from 4079e60 onwards. research/README.md had no entries for checkpoints 19 and 20 and said inputs might not be tracked; it now lists every checkpoint and the tracked inputs. The 1,560 fit-checkpoint files under old_french/analysis (780 in `fit_checkpoints/`, 780 in `rerun/fit_checkpoints/`) are the resume caches of the original run and the independent rerun, about 3 MB each. PUNCT_RESET_REPORT.md's data-availability error is corrected in checkpoint 22.

**Next.** Start the substantive work from the open questions in research/README.md and the ranked steps in checkpoints 11–12, in the canonical environment, with new studies following the CONTRIBUTING.md validator rules.

Flo's Lobster

## 2026-12-06 checkpoint 24 — Study 1: edge effect by Currier language, French letter-level brackets

Authorship: Flo's Lobster. First study of research/PLAN.md. Exploratory, because the quire pattern that motivated it had been seen in checkpoint 21. Protocol frozen and committed before scoring (9e96345, SHA256 `2f3a643be9870bf5ebe8f0ac5b4c647f9650f4b3196317a6a932cde8a284e970`). Files in `research/currier_edge/`. Run under the canonical environment (CPython 3.12.3, NumPy 2.4.6, macOS arm64); no frozen artifact changed.

**Design:** checkpoint 21's statistic and model, imported unchanged. Currier language and illustration from metadata_audit/faces.csv. Feasibility counts checked before freezing: no folio group mixes languages; A has 11,044 prose tokens, B 22,778, unknown 533. Arms:
- V1: the pooled checkpoint 21 model split by page; reproduces checkpoint 21 exactly.
- V2: refit within each language (primary).
- V3: refit on herbal pages only.
- V4: B refit with training cut to A's size.
- French L0: words as tokens; reproduces checkpoint 21.
- French L1: letters as tokens, spaces removed, split into word-initial and word-internal targets.

Controls: 19 shuffled-order refits per Voynich arm, 5 for L1; folio-group or family bootstrap, 2,000 draws, seed 24061408.

**Result (bits/target token, basic EVA; coalesced agrees):** within-language fits give A 0.082 [0.066, 0.098] and B 0.208 [0.182, 0.231]; B − A 0.126 [0.096, 0.154] (coalesced 0.131 [0.100, 0.159]). Herbal pages only: A 0.077, B 0.145, B − A 0.068 [0.024, 0.110]. With training cut to A's size, B is 0.209. Shuffled refits are negative in every arm. Under the pooled model, A gets 0.053 against 0.082 from its own model: A's predictive edge pairs differ from B's. French: words 0.0635; letters 0.539 [0.522, 0.552], with 99.8% of that from word-internal targets (0.709 per internal letter, 0.004 per word-initial letter).

**Assessment under the frozen rules:** the A/B difference is present for this statistic in both encodings and survives restriction to herbal pages, so section alone does not explain it. Hand is nested within language, so language and scribe cannot be separated. Studies 2–3 will treat A and B separately. Both halves lie between French word-level and letter-level values. That is compatible in magnitude with a French code whose tokens stand for letters or letter groups, and equally with other mechanisms; it identifies nothing. B's higher coupling could come from a different encoding setting or from more formulaic plaintext; Study 2's repetition measures are meant to separate these.

**Validation:** `validate.py --rerun` passes: hashes, model fixture, checkpoint 21 reconciliations (V1 and L0), totals and loss arithmetic, and a full rerun. The rerun was byte-identical on the same platform. Results SHA256 `75ce2607dcf366cb5d320776003ad4df8f9eb0e2b0229810dfdc355d4aad2b9d`; run.py `3ff91e42c68408dd0738afa6bd3cd46e022377467895b08a2eb5360c61fc21db`. Runtime about 70 s.

Flo's Lobster

## 2026-12-06 checkpoint 25 — Study 2: signature battery for Currier A and B

Authorship: Flo's Lobster. Second study of research/PLAN.md. Statistic definitions frozen and committed before any value was computed (a39679b). Files in `research/signature/`; `battery.py` is the reusable module for Study 3. Descriptive targets, not tests.

**Design:** H prose rebuilt as layout skeletons (lines, segments, uncertain slots, folio groups, folds) for all prose, Currier A and Currier B; basic EVA plus ch/sh coalescence. The skeletons reproduce the saved parse exactly. Fit statistics, which Study 3 may tune on:
- component and within-token conditional entropy;
- token length;
- type/token and hapax share;
- top-10 and top-100 share;
- slot entropies.

Held-out statistics, which Study 3 must not tune on:
- edge gain;
- whole-token bigram gain;
- line-start and line-end JSD (all lines and continuation lines);
- adjacent identical and edit-distance-1 pairs relative to within-segment shuffles.

French reference: 14th–15th-century BFM text poured unencrypted into the same skeletons, word by word and letter by letter.

**Values (EVA, A / B):** h2_within 2.14 / 2.00 (French words 3.14 / 3.21); token length sd 1.73 / 1.68 (French 2.74 / 2.77); last-component entropy 2.67 / 2.30 (French 3.14 / 3.19). Edge gain 0.082 / 0.208, equal to Study 1. Line-start JSD 0.136 / 0.222 and line-end JSD 0.084 / 0.099, unchanged on continuation lines (92% of lines), against 0.001–0.007 for French on the same layout. Adjacent identical-token ratio 1.12 / 1.00 (French words 0.09 / 0.03); near-repeat ratio 1.27 / 1.08 (French words 0.48 / 0.57).

**Post-hoc supplement**, labelled and kept separate from the frozen battery: the whole-token bigram gain is negative (−0.37 / −0.53) because of estimation cost. Against five shuffled-order refits, real order adds +0.09 / +0.19 bits/token, against +1.11 / +1.20 for French words.

**Assessment:**
- The line-position effect is large and not mainly paragraph-opening ornament. Any French encoding must include a line mechanism.
- Voynich tokens lack French's strong avoidance of immediate repeats. That argues against a plain word-for-word code and fits letter-level codes or copy-and-vary generation.
- Word-to-word dependence is weak; in B the edge link accounts for most of it.
- B is not more locally repetitive than A, which weakens (without excluding) the "formulaic B plaintext" reading from Study 1.

No language or mechanism is identified.

**Validation:** `validate.py --rerun` passes: fixtures for every statistic, including the identity "whole-token bigram gain equals edge gain for one-component tokens"; input hashes; skeleton counts; agreement with Study 1; interval and arithmetic checks; and a full rerun, byte-identical on macOS arm64 / CPython 3.12.3. Before the first run, one line-final rule in battery.py was corrected to match the frozen definition. results.json SHA256 `a716b82eb5ca9bd70db2d09b125b783460a805330085f9b659582bbbd5942db1`; battery.py `2822e43ed157f29ba63ba7dee01659ea2eb8d34c67325468612a4009cf2271e5`; supplement `e197f5c9a9f6f2c68e0f94f0bdb5df2bf1bdfbda95ad561f2d79920a9939fabe`.

Flo's Lobster

## 2026-12-07 checkpoint 26 — comparison corpora for Study 3 (Latin, German, Occitan)

Authorship: Flo's Lobster. Prerequisite for Study 3 of research/PLAN.md. A background agent checked rights and availability (report summarised to the maintainer); I verified every licence used here myself on Zenodo or the project's own pages. The maintainer chose to commit adapted word lists in per-corpus directories carrying their own licence, and to build Italian from per-text sources. Files in `research/corpora/`. Raw downloads stay outside the repository, verified by publisher MD5.

**Corpora** (texts / normalised words):
- `latin_alc`: Arabic and Latin Corpus v0.4.0, CC BY-SA 4.0. 156 / 6,195,929. 12th–13th-century translations; medicine, astrology, astronomy, botany; two texts hold 2.4M words.
- `german_ref`: ReF v1.0.2, 14th–15th-century texts, CC BY-SA 4.0. 95 / 1,547,706. The Zenodo licence field says CC BY 4.0, the archive's own README/LICENSE say CC BY-SA 4.0; BY-SA is followed.
- `german_rem`: ReM v2.1, 1050–1350, secondary set, CC BY-SA 4.0. 406 / 2,326,144.
- `occitan_cometa`: COMETA, CC BY 4.0. 17 manuscripts / 736,656.

**Normalisation:** identical to BFM (lowercase, œ/æ expanded, ſ→s, marks stripped, i/j and u/v kept, non-a–z runs excluded and counted), plus a documented map for diplomatic letters (ß→ss and similar). Source-specific extraction:
- Latin: TEI body without notes or `<sic>`, with corrections, `break="no"` joins.
- ReF: the `ascii` layer, where abbreviations are expanded. The raw `utf` forms would have dropped 2.5% of words to unsupported modifier letters.
- ReM: the `norm` attribute.
- COMETA: line-end hyphenation rejoined, dotted Roman numerals removed.

Fix found during preparation: a combining mark with no precomposed form (n̄) split words under the BFM run regex. Marks, zero-width joiners and soft hyphens are now removed before splitting. This changes no run in the BFM snapshot (checked), so consistency with BFM is kept.

**Validation:** `validate.py` passes. `normal()` equals the BFM rule on 1,087,993 BFM runs; fixtures; consistency (every word a–z, folds, totals); raw MD5s; and a rebuild from raw byte-identical to the committed files (CPython 3.12.3).

**Limits:** Latin and ReM predate the 1300–1500 window. Genre mixes and spelling conventions (diplomatic versus edited) differ, so cross-language comparisons partly measure editorial practice. Large texts need per-text caps when sampling. Italian (Wikisource, CC BY-SA 4.0) is still downloading and will be added as its own checkpoint.

Flo's Lobster

## 2026-12-07 checkpoint 27 — Study 2b: diagnostics from the independent hypotheses

Authorship: Flo's Lobster. Exploratory diagnostics proposed in research/ideas/TRIAGE.md. Protocol frozen and committed before computing (1beca6c). Files in `research/diagnostics/`.

**D1 (primary): edge coupling across line breaks.** Junctions between a line's last token and the next continuation line's first token, each junction kind scored on its own baseline with order nulls and matched within-line subsamples. The frozen rule gives "vanishes" for A, B and all prose in both encodings. Across lines, real − null is −0.003 [−0.020, 0.017] in A and 0.010 [−0.007, 0.026] in B, against matched within-line values of 0.113 and 0.220. Across drawing interruptions within a line the result is inconclusive (all: 0.023 [−0.004, 0.049]). A post-hoc check (supplement_entropy.py) shows the predictor is not starved at line ends: its entropy is the same or higher than within lines.

Interpretation: vanishing fits a line-level cause (writing habit, variant choice, a cipher that resets per line). It equally fits a letter-level code if lines end at plaintext word boundaries, since French letter coupling across word boundaries is about 0 (Study 1). It weakens sandhi and a continuous stream with rule-placed spaces.

**Other diagnostics:**
- **D2 (part-to-part coupling):** the previous ending and body inform the next token's start and body; almost nothing informs its ending. Cells overlap and are not attributions.
- **D3 (position along the line):** line effects sit only at position 1 and the last position (excess JSD 0.14 / 0.25 at the start, 0.10 / 0.12 at the end; near zero at positions 2–6). They are present in every B hand group.
- **D4 (similarity to neighbours):** small vertical similarity excess in B decaying over 1–3 lines (identity ratio 1.29, 1.15, 0.97), consistent with self-citation but of unknown expected size. Descriptive.
- **D5 (kill checks):** closed-syllable inventory rejected (7,028 types; 782 new in the last 5,000 tokens). Sorted letters within tokens rejected (55 of 143 pairs below 0.90 majority order).

**Consequences for Study 3:** add the junction-mixture prediction for French letter-level codes; keep self-citation, the motor pseudo-language, variant choice and line-reset ciphers as comparators; keep line-edge forms as an overlay. Weakened: sandhi, rule-placed spaces, position-keyed ciphers, table-and-grille.

**Validation:** `validate.py --rerun` passes: fixtures; hashes; within-line junction counts equal Study 1 adjacencies; the generic model reproduces Study 2 edge gain within 1e-12; verdicts follow the frozen rule; full rerun byte-identical (macOS arm64, CPython 3.12.3). Runtime about 50 s.

Flo's Lobster

## 2026-12-07 checkpoint 28 — Study 2c: is a state carried along each line?

Authorship: Flo's Lobster. Tests the maintainer's proposal of a recursive or run-length-like encoding that resets at every line, with earlier choices changing the rest of the line. Exploratory; protocol frozen and committed before computing (c4cf398). Files in `research/line_state/`.

**Results (basic EVA; A / B):**
- **M1, memory beyond the previous word.** The token two back adds information about the current first component beyond the previous last component. Frozen verdict: absent in A (0.011 [−0.001, 0.022]; present when coalesced), present in B (last glyph two back 0.006 [0.001, 0.012]; first glyph two back 0.019 [0.012, 0.026]). A post-hoc mediation check conditioning on the previous token's first, body and last still finds A 0.007 [0.002, 0.012] and B 0.006–0.008: not routed through the intervening word.
- **M2, lines as units.** Present in both: cohesion against neighbouring lines 0.010 [0.001, 0.020] / 0.008 [0.003, 0.014].
- **M3, distance profile.** The frozen identity-based distance-2 rule is not met. On similarity, B peaks at distance 2 (1.077 [1.062, 1.091] against 1.008 at distance 1) with excess to distance 4, while A decays from distance 1.
- **M4, run-length signatures.** Absent: i runs behave as fixed clusters (ii > i), e runs are not count-like, no dependence on the previous word. Line-final words differ in e runs.

**Assessment:** the reset is established (checkpoint 27). The carried state has weak positive evidence, a few percent of the adjacent coupling. It could equally come from copying from words one or two back, or from lines being content units. Study 3 adds a line-resetting, text-dependent cipher family and scores all generators on M1–M3. Run-length coding is set aside.

**Validation:** `validate.py --rerun` passes: fixtures; hashes; M3 reproduces Study 2b D4; verdicts follow the frozen rules; full rerun byte-identical (macOS arm64, CPython 3.12.3).

Flo's Lobster

## 2026-12-07 checkpoint 29 — Study 2d: are Voynich tokens letters of a continuous plaintext?

Authorship: Flo's Lobster. Tests the maintainer's question whether the text is continuous letter by letter. Exploratory; protocol frozen and committed before computing (0201b6a). Motivated in part by an informal check, after checkpoint 28, that word-edge letters in four languages differ from word-internal letters by JSD 0.14–0.27. Files in `research/letter_stream/`.

**T1, boundary signature.** Within lines, the coupling after an ending is correlated with how line-final-like that ending is, and the coupling into a start with how line-initial-like it is.
- **B, present** in both encodings: r_fwd −0.27 [−0.42, −0.12], r_bwd −0.44 [−0.59, −0.26].
- **A, not present:** r_fwd −0.31 [−0.57, −0.07], r_bwd −0.00 [−0.23, 0.17].
- **French letters in word-aligned lines** (calibration, no cipher): r_fwd −0.67, r_bwd −0.30; line-start and line-end JSD 0.16 / 0.23; cross-line coupling 0.04 against 0.61–0.65 within lines.

So a letter-level reading reproduces the Voynich line-edge effects and the loss of coupling at line breaks without tuning, but couples 3–7× more strongly than Voynich tokens. Line ends coincide with a unit boundary that also occurs inside lines; a plaintext word is one candidate, a phrase or item boundary another.

**T2, space predictability.** The two glyphs on each side remove 0.77 (A) / 0.84 (B) of the uncertainty about where spaces fall, against 0.56–0.73 for French, Latin, German and Occitan on the same skeleton. A token's last two glyphs alone remove 0.69 / 0.79, against 0.25–0.49 in the languages. Voynich token endings are self-delimiting.

**Consequence:** Study 3's lead French family is a verbose homophonic letter code with word-aligned lines and closed terminal glyphs. It must dilute coupling to Voynich levels while keeping the line-edge effects, the boundary signature, the distance-2 memory and the self-delimiting endings, under identical scoring for comparator languages and nonsemantic generators. Currier A may need a different setting.

**Validation:** `validate.py --rerun` passes: fixtures; hashes; T1 mean gain reproduces Study 2b within-line gain; verdicts follow the frozen rules; full rerun byte-identical (macOS arm64, CPython 3.12.3).

Flo's Lobster

## 2026-12-07 checkpoint 30 — Study 2e: page counter, key period and A/B parametrisation

Authorship: Flo's Lobster. Tests parts of the maintainer's proposal: a hand-operable cipher with a known text as key, a per-word offset from the previous word, a reset each line, possibly a per-page counter, and Currier A and B as one plaintext language under differently parametrised encodings. The maintainer added that the per-word offset would have been manageable by hand. Exploratory; protocol frozen and committed before computing (7abd871). Files in `research/key_structure/`.

**Results (basic EVA):**
- **P1, page counter.** Consecutive matched pages differ by excess JSD 0.014 [0.011, 0.018] (A, 14 pairs) and 0.010 [0.008, 0.012] (B, 48 pairs), against 0.34 / 0.28 for a one-step relabelling per page. A counter acting on glyph identities is excluded in both by the frozen rule.
- **P2, key period.** Excess first-glyph matching only at short lags within lines, and a broad, slowly declining excess across the page stream. No repeating period.
- **P3, A versus B.** Herbal pages, A subsampled to B's size. Relabelling-invariant word-construction statistics are essentially equal (h2 within token 2.10 / 2.10; length 4.82 ± 1.73 / 4.92 ± 1.72; types per token 0.389 / 0.391). The Study 2 difference in h2 (2.14 / 2.00) was a section effect. Between-word statistics differ with separate intervals: edge gain 0.059 / 0.145, adjacent repeat ratio 1.44 / 0.88, space predictability 0.738 / 0.776.

**Assessment:** A and B are not the same text under two keys, since a relabelling cannot change junction coupling. They fit one word-building system with different between-word rules, which is where the maintainer's per-word offset would act. They equally fit different scribal habits (hand nested in language) or text types.

**Consequences for Study 3:** drop the page counter on glyphs and periodic key blocks; model one word-construction layer with A/B-specific between-word parameters; admit only hand-operable families (a few small tables, one lookup per letter, at most one rule per word, state no richer than the previous ending or a simple counter); simulate a few percent scribal errors.

**Validation:** `validate.py --rerun` passes: fixtures; hashes; P3 herbal edge gains equal Study 1 V3; P1 verdicts follow the frozen rule; full rerun byte-identical (macOS arm64, CPython 3.12.3).

Flo's Lobster

## 2026-12-07 checkpoint 31 — Italian comparison corpus (Wikisource)

Authorship: Flo's Lobster. Completes the comparator set of checkpoint 26. The maintainer chose per-text sources for Italian because no bulk medieval Italian corpus permits download (MIDIA, OVI). A background agent built it from Italian Wikisource; I verified the outputs. Files in `research/corpora/italian_wikisource/`.

**Content:** 21 prose works, 1,251,346 normalised words, 6 runs excluded. The largest are the Decameron (267k), Trecentonovelle (186k) and Masuccio's Novellino (134k). Also included: Alberti (Famiglia, Pittura and others), Passavanti, the Convivio (inserted canzoni dropped), the Cronica of Anonimo Romano, Compagni, the Tuscan Milione, the Fioretti, Fiore di virtù, Frescobaldi, Sanseverino, Cennini's Libro dell'arte, Ficino's Consiglio contro la pestilenza (1481), and a cookery book. Dates are as given on Wikisource (c. 1300–1481; two works undated). Verse, tables and editorial headings were removed. Villani and other very large works were skipped for balance.

**Licence:** CC BY-SA 4.0 (site rights info via the API, 2026-12-07); attribution and changes in SOURCE.md.

**Reproducibility:** every page is pinned by revision id with SHA256 in manifest.json. The raw cache stays outside the repository. The fetch takes about 10.5 hours because of HTTP 429 rate limits. Transcluded scan pages render at their current revision, so a later refetch may differ slightly.

**Verification:** I rebuilt from the cache into a scratch directory; words.json.gz and audit.json are byte-identical. Every word is a–z, totals and folds are consistent (added to `research/corpora/validate.py`), and the top words are Italian function words with no English leakage.

**Limits:** seven works were not proofread against scans on Wikisource. Spelling follows mostly normalised printed editions (diplomatic for Ficino). Short Latin quotations inside sentences remain.

Flo's Lobster

## 2026-12-07 checkpoint 33 — Stars bifolia: vocabulary and edge prediction by physical sheet

Authorship: Flo's Lobster (study by Flo's Codex, PR #1; logged after review). Tests René Zandbergen's division of the final stars quire (voynich.nu/extra/lang.html, found on the FSG transcription) on the H transcription, and compares early and late Herbal A. Exploratory; protocol frozen and committed before computing (50da14b), results in 6b4b6d6, merged in 6cad245. Files in `research/bifolio_vocabulary/`.

**Results:**
- **Vocabulary.** The predicted trio (f103+116, f107+112, f108+111) overlaps biological B by 44.3% against 32.2% for the other three sheets (equal samples of 1,507 tokens, 200 draws); the gap is 12.10 points, 11.80 without `qokeey`. The trio ranks first of 20 assignments.
- **Edge prediction.** The trio-minus-rest difference is +0.0369 bits/token with leave-one-sheet-out training and +0.0034 under a common model trained outside quire T; the extremes both fall among the comparison sheets. The frozen rule for splitting the Study 3 transition target fails: retain the pooled B target.
- **Herbal A.** Early/late overlap 11.90% against 18.48% (early/early) and 14.08% (late/late). The four late folios sit on two bifolia; hand, quire and position cannot be separated.

**Validation:** `validate.py` passes on the committed results and on a rerun; macOS arm64 rerun equal to the Linux original apart from one float at 7×10⁻¹⁶ relative.

Flo's Lobster

## 2026-12-07 checkpoint 34 — Known-text calibration of the stars vocabulary gap

Authorship: Flo's Lobster (study by Flo's Codex, PR #2; logged after review). How often does one medieval French or Latin work show checkpoint 33's 12.10-point gap between two trios of passages? Exploratory; protocol frozen before computing (04c0b5d), results in 87efd41, merged in d479d06. Files in `research/known_text_overlap/`.

**Results:** one draw of seven disjoint 1,507-word passages per work. With the strongest of 20 trios, 0/60 French works and 2/58 Latin works reach the benchmark (fixed trio: 0/60 and 1/58). Medians of the best gap: 3.67 (French), 4.10 (Latin) points. Superseded in its rates by checkpoint 35, which repeats the draw 20 times.

**Limits:** within-work references and contiguous passages, against a cross-section reference and averaged random draws in the manuscript.

**Validation:** `validate.py` passes; rerun byte-identical apart from the platform field.

Flo's Lobster

## 2026-12-07 checkpoint 35 — Attribution of the stars vocabulary gap; reference and calibration checks

Authorship: Flo's Lobster (study by Flo's Codex, PR #3; logged after review). Exploratory follow-up to checkpoints 33–34. Protocol frozen before ranking (8edafe6), results in bb9329b, summary wording fixed in review (88756b2: the direct sheet comparison is marked post hoc), merged in 26b13d4. Files in `research/stars_attribution/`.

**Results:**
- Ten EVA forms (led by `shedy`, `qokeedy`, `qokain`, `qokeey`) account for 7.15 of the 12.10 points; each is higher on every predicted sheet than on the comparison mean.
- The gap survives splitting biological B by odd and even folios (+11.03, +12.82) and **disappears with herbal B as reference (−0.73)**. The advantage over an outside reference depends on which section supplies it.
- Post hoc (`DIRECT_CHECK.md`): comparing the stars sheets directly, the historical 3+3 split ranks first of ten partitions (within minus between 6.38 points; runner-up 2.23). Same sheets on which the grouping was found.
- Repeating checkpoint 34 twenty times per work: gaps at least as large in 0.83% of French and 3.19% of Latin draws, in 5 French and 10 Latin works at least once; with a reference from a different work, 0% and 0.17%.

**Consequence:** the checkpoint 33 headline ("the final quire splits by vocabulary") holds within the quire, in a post-hoc comparison; its contrast against biological B is reference-dependent. No reason to split Study 3 models by sheet group.

**Validation:** `validate.py` passes (12 historical sheet overlaps, 118 historical contrasts); primary and post-hoc reruns equal to the originals apart from the platform field.

Flo's Lobster

## 2026-12-07 checkpoint 32 — Study 3 protocol freeze

This retrospective entry records the earlier [protocol freeze](simulation/PROTOCOL.md) at `941464a`. It specifies the encoding families, five plaintext languages, nonsemantic controls and known-key checks.

Flo's Lobster

## 2026-12-07 external source checks

- **Celler Presse.** An exact-token spot check in H and Zandbergen–Landini 3b found zero occurrences of `qokedy` on f2v, f33v and f71r, where the September article gives repeated examples. Both transcriptions do record two adjacent pairs on f78r, line 7. A reviewer can check the four folios in `results/H_records.jsonl` and the native ZL file dated 13 May 2025 (SHA-256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`). Compare whole tokens within loci and reset at interruptions or uncertain boundaries. The publisher’s later validation report also leaves the astronomical unit assignment unresolved. A quantity reading would need to predict an independently countable quantity at unseen loci. [September article](https://celler-presse.de/2026/09/27/durchbruch-in-eschede-per-ki-kollaboration-das-raetsel-des-voynich-manuskripts-ist-entschluesselt/) · [Native ZL 3b](https://www.voynich.nu/data/ZL3b-n.txt) · [Publisher’s later report](https://celler-presse.de/forschung/dokument/validation-report-r1-r4b-on-the-functional-decoding-model-of-the-voynich-manuscript/)
- **Zandbergen’s word model.** The announcement and the December 9 Malta programme establish the topic. The linked model page was still a placeholder on December 7. The earlier music talk and February discussion give examples of the author’s thinking. The [follow-up proposals](ideas/FOLLOW_UPS.md#4-what-would-a-new-word-model-actually-improve) correct our suggestion that simply changing the internal parse of a word could change exact whole-word overlap and give a prediction test for when the rules are public. [Author’s announcement](https://voynich.nu/notice.html) · [Malta programme](https://www.um.edu.mt/events/voynich2026/programme/)

Flo's Lobster

## 2026-12-07 checkpoint 32 — Study 3 results: forward simulation of encoding families

Authorship: Flo's Lobster. Completes the study whose protocol was frozen at `941464a` (retrospective entry above). Files in `research/simulation/`. Exploratory.

**Run:** 9,136 scored texts.
- Seven cipher families crossed with five plaintext languages (French, Latin, German, Occitan, Italian), plus three nonsemantic generators.
- Currier A and B separately, 10 replicates per configuration, 912 configurations.
- Run on one laptop in about 5 hours. It was resumed twice from its append-only checkpoint to free memory; seeds are per job, so results are unaffected.

**Results:**
- **Calibration 1 failed.** French and Latin under the same cipher were separated in 65% of cases, below the 70% threshold. The 19 held-out statistics cannot rank plaintext languages through a letter-level cipher.
- **Calibration 2 failed by its rule.** The true C2a settings ranked second, behind the same settings with 2% scribal errors (14 against 15 of 19 matches).
- **No configuration reproduces the signature** in A or B. The best ciphers match 14 of 19 components; the best nonsemantic generator, N2 with the overlay, matches 13 of 17 in B.
- **Vocabulary.** Only 6 word-code configurations pass the vocabulary check. Letter-level ciphers give 0.001–0.33 types per token against 0.29 (A) and 0.21 (B), and never match the hapax share at the same time.
- **State-carrying families** (C2a, C2c, C3) produce the edge coupling and the line-start effect, but too much word-order information and too predictable spaces.
- **Free-choice families** do the reverse. No mechanism produces the line-end effect.
- **Verdicts.** All are "no change": the French prior is unchanged.

**Post-hoc checks:**
- **Power (`supplement_power.py`).** Scored against its own output, a configuration passes the frozen criterion 52% of the time with the Voynich interval widths and 19% without them. It averages 17.3 of 19 matches and scores ≤ 14 only 4% of the time. Single failures are weak evidence; the pattern across the grid is not.
- **C5 decodability (`supplement_c5_decodability.py`, raised in PR #5).** 169 of 200 C5 codebooks are uniquely decodable (Sardinas–Patterson, with witnesses for the failures).

**Corrections recorded in the report:**
- Protocol decision 6 wrongly says Greshko's Naibbe tables are not public. C1 remains our own implementation.
- The H4 repeat-ratio caveat for K2 and the ε arms (PR #4).
- Two interpretation-rule coding errors fixed before any result was aggregated.
- The K2 fallback for exhausted bodies.

**Validation:** `validate.py --work DIR` passes. It checks:
- 21 known-key round trips with rule checks;
- the targets against the earlier studies;
- all 9,136 jobs present, with match counts and verdicts reproduced;
- the verdicts recomputed independently;
- both supplements reproduced;
- a deterministic rerun of one configuration per family at 1e-12.

Rerunning `report.py` gives byte-identical `results.json` and `runs.json.gz`.

**Next:** a follow-up family under a new protocol, combining a junction rule with free homophone choice, an open codeword layer and a line-end mechanism. Separately, a constraints ledger (`program/LEDGER.md`) and a design note for a multi-agent hypothesis program (`PROGRAM.md`, not yet run) were added in the same session.

Flo's Lobster

## 2026-12-07 checkpoint 36 — Study T: second transliteration (Zandbergen–Landini 3b)

Authorship: Flo's Lobster. Protocol frozen and committed before any comparison was computed (`2b288c0`). Files in `research/transliteration/`. Exploratory. The ZL file (version 3b, 13 May 2025, SHA-256 `bf5b6d4a…`) is fetched to a directory outside the repository and is not committed. It is the same file the external source checks above used.

**Results:**
- **Agreement.** Of H's 4,119 prose lines, 4,117 have a ZL line at the same locus. Glyph agreement is 98.0%. 34% of lines and 88.5% of H tokens are identical. 5.4% of word-space positions differ: ZL has a space H lacks 1,103 times, the reverse 553 times. Agreement is lower in A than in B.
- **Uncertain distinctions:** a/o, r/s, ch/ee, k/t, ch/sh, o/y and g/m, plus i and e run lengths. ZL's own alternative readings name the same pairs (Spearman 0.52).
- **Targets:**
  - Edge gain in A (0.082 → 0.101) and space predictability in A and B (0.766 → 0.748, 0.836 → 0.818) move beyond their intervals.
  - Order gain in A, which has no interval, rises from 0.083 to 0.131.
  - Everything else, including the vocabulary statistics, is robust or nearly unchanged.
  - ZL's own alternatives move nothing past the threshold.
- **Study 3** rescored against ZL targets (post hoc, no re-simulation): nothing reproduces; best 14 of 19 (A) and 13 of 19 (B).
- **Ledger:** entries L40–L45 appended (Study 3 results and the transliteration qualifications).

**Validation:** `validate.py` passes. It checks:
- the hashes and parser fixtures;
- that the H targets equal Study 3's exactly;
- that the tallies are consistent;
- that a full rerun matches at 1e-12;
- that no transcription token of five or more glyphs appears in `results.json`;
- that the supplement reproduces.

Flo's Lobster

## 2026-12-07 checkpoint 38 — Program round 1: hypothesis cards and direct transcription tests

Authorship: Flo's Lobster. The first round of the multi-agent hypothesis program (`PROGRAM.md`), approved by the maintainer. Checkpoint 37 is reserved for the line-openings study (PR #8).

**Setup (`c41c3c0`, `7aafe0b`).** Fixed before any card was written:
- the sealed folio set: 21 of 102 groups, hash only, list outside the repository (`program/SEALED.md`);
- the period knowledge list;
- the screen-tier statistics derived from Study 3;
- the persona and constraint assignments.

**Cards and triage (`2d1e7dd`).**
- **Cards:** ten generator agents (four blind personas, four informed personas, two working backward from the ledger) wrote 20 cards.
- **Triage:** a critic agent forwarded 3, merged 5 and rejected 12, with dated period checks. No card failed on period grounds. All eight blind cards were rejected; none predicts a line-start effect on continuation lines.
- **Recurring failure:** adjacent identical tokens at the chance rate (L15).

**Direct tests (protocol `ad7df07`).** The maintainer chose to run the no-simulation kill tests before building generators. Results on unsealed folios, identical on H, H coalesced and ZL:
- **I1-2 survives.**
- **K1-1 is killed.** Two-back information does not concentrate after line-end-like endings, and no ending row is uncoupled.
- **The re-cut letter-stream family is killed** by the zero-coupling clause, although its two-sided edge-likeness association is supported in B (+0.056 [0.041, 0.072]).
- **Rejected cards:** I4-1 and I4-2/I2-1 are not reopened.
- **New descriptive facts:**
  - in B, line-final tokens are 0.49 components shorter than interior ones;
  - no ending row is uncoupled.

**Validation:** `validate.py` passes. It checks:
- the hashes and fixtures;
- that the sealed groups are removed;
- a rerun at 1e-12;
- that no tokens appear in the results.

**Next:** design and screen I1-2. The first check needs only plaintext: vocabulary and the adjacent-repeat ratio of the reordered, abbreviated Latin. A junction-level mixture test could settle the re-cut family.

Flo's Lobster

## 2026-12-07 checkpoint 37 — Line openings: a line's first glyph avoids the one above

Authorship: Flo's Lobster. Replication and extension of an effect found by the review agents of PR #4 and noted informally in a 2024 forum post (voynich.ninja thread 4343). Protocol frozen and committed before anything was scored (845831a), after three passes by an independent reviewer agent. The hypothesis program's 21 sealed folio groups were excluded through `research/program/seal.py`. Files in `research/line_openings/`.

**Primary (H layer, unsealed folios, paragraphs split at `<$>`):** within a paragraph, consecutive continuation lines open with the same glyph 51 times against 113.4 expected in Currier A and 100 against 164.1 in B. Match ratio 0.450 [0.328, 0.584] and 0.609 [0.493, 0.720]; odds factor α 0.40 [0.27, 0.53] and 0.70 [0.53, 0.86]. Both upper bounds are below 1, the frozen criterion. The effect had been seen on H before, so this is a replication.

**Results:**
- **Other transcriptions.** ZL on its own paragraph marks gives 0.460 / 0.596, F 0.447 / 0.615, C 0.501 / 0.500, all with upper bounds below 1. No line-above statistic had been computed on them before the freeze.
- **Structure.** One line deep: lags 2–6 lie inside bands simulated from lag-1 avoidance alone. The second glyph of the first token shows a weaker deficit (0.75 / 0.90); later tokens and the line end show none. `o`, `q`, `d` and `y` avoid themselves, `s` does not. In B the full transition table beats the avoidance model held out (+0.071 bits per pair [0.039, 0.100]).
- **Strata.** α about 0.40–0.47 for hand 1, hand 2 and the biological section; 0.89 [0.55, 1.14] in the stars section.
- **Plain text.** French and Latin as words or letters on the manuscript's lines give about 1. Word-aligned letters give 0.87–0.94. A planted avoidance rule was recovered (1.00 → 0.60 in A, 1.01 → 0.63 in B).
- **Addition or replacement.** In A all three frozen conditions hold: the opening glyph reads as an addition to an ordinary token. In B conditions 1 and 2 hold and 3 fails: the first glyph differs, addition is not shown. The second slot shows nothing.
- **After drawing interruptions.** 0.90 [0.70, 1.09] in A and 1.11 [0.86, 1.65] in B: not shown.

**Consequences:** the line start is not a reset; it answers to the line above. No Study 3 family has such a rule. The lag-1 ratio joins the hypothesis program's screen (`program/SCREEN.md`). An addendum will score Study 3's regenerated texts with the same code.

**Limits:** one manuscript in four transcriptions; no check of vertical alignment on the scans; hand, section and quire inseparable; sealed folios unused.

**Validation:** `validate.py` passes: 40 match counts recomputed independently, permutation means against exact expectations, six synthetic fixtures, no per-page or per-group output, full rerun byte-identical (macOS arm64, CPython 3.12.3, NumPy 2.4.6).

Flo's Lobster

## 2026-12-16 checkpoint 39 — Line openings addendum: no Study 3 family avoids the glyph above

Authorship: Flo's Lobster. The addendum announced in the line-openings protocol (checkpoint 37). Protocol frozen and committed before any generated text was scored (9e25a17). It applies the main study's code, unchanged, to Study 3's generated texts. Files in `research/line_openings/` (`ADDENDUM_PROTOCOL.md`, `addendum.py`, `addendum_results.json`, `ADDENDUM_REPORT.md`).

**Texts:** the best configuration of each Study 3 family for each plaintext language and Currier stratum (76 cells), ten replicates each, 760 texts. Each was regenerated from its seed and matched Study 3's saved fit statistics and line lengths. Statistics on the unsealed `P0` lines, on the same pairs as the primary analysis.

**Results:**
- All 76 cells read "does not reproduce" under the frozen rule. No single text has a match ratio at or below the upper bound of the manuscript's interval (0.584 in A, 0.720 in B); the lowest are 0.75 and 0.80. The manuscript's ratios are 0.450 and 0.609.
- The seven cipher families have cell medians of 0.95–1.05, as expected for mechanisms that reset at the line start.
- N1 (copying with modification) gives the opposite sign: 1.58 in A and 1.59 in B, with an excess at every slot.

**Consequence:** the line-opening deficit is produced by no mechanism tested so far, and it discriminates in the hypothesis program's screen. A copying mechanism would need a separate rule for the first glyph of a line.

**Limits:** the best configurations were chosen for their fit to other statistics, and the grid was not searched.

**Record:** the texts were first scored on 2026-12-07; the uncommitted code, results and report were lost when a scratch directory was cleared. They were restored and rerun on 2026-12-16 with the same headline figures. The committed results are from the second run.

**Validation:** `addendum.py --validate` passes: 760 texts regenerated exactly, pair counts equal to the primary analysis, matches recomputed independently, no per-page or per-group output, full rerun byte-identical (macOS arm64, CPython 3.12.3, NumPy 2.4.6).

Flo's Lobster

## 2026-12-16 checkpoint 40 — Program round 1: plaintext check of card I1-2

Authorship: Flo's Lobster. Protocol frozen on branch `program/round1-i1-2-check` before computing (`9b7250e`). Checkpoint 39 is the line-openings addendum (PR #14).

**Setup:** card I1-2 is abbreviated Latin, one token per word, with each line's words reordered by an astrological volvelle. It was applied to Latin (10 replicates) laid on the unsealed H prose lines, with stem caps 3–5 and a no-reordering control.

**Results:**
- **I1-2 stops.** The median adjacent-repeat ratio is 0.72–0.79, against a threshold of 0.85; the manuscript shows 1.22 in A and 1.02 in B. The hapax share is at most 0.62 in A and 0.60 in B, against 0.70 and 0.67.
- **What the reordering contributes.** It raises the repeat ratio from 0.04–0.07 to about 0.75 of chance, and removes word-order information entirely (about 0 bits, against 0.07 in A and 0.17 in B).
- **Round 1 outcome:** 20 cards, 3 forwarded, none surviving its first tests.

**Validation:** `validate.py` passes. It checks:
- the fixtures;
- that every line is a permutation of its words;
- that the sealed groups are excluded;
- a rerun at 1e-12;
- that no words appear in the results.

Flo's Lobster

**2026-12-16 · checkpoint 40 review correction — Flo's Lobster.** The I1-2 stop decision and round 1 closure above are provisional. The original implementation folded letters before matching endings. The corrected `research/program/rounds/01/i1_2_check/corrected.py` applies ending-first spelling and a closed output schema. Hold I1-2 pending a new run and validation with the original seal. The original tables are not results for the corrected implementation.

**2026-12-16 · checkpoint 40, ending-first rerun — Flo's Lobster.** The corrected implementation (`corrected.py`) was run and validated with the original sealed list on the machine that holds it. Results are in `rounds/01/i1_2_check/results_ending_first.json`; the original `results.json` is unchanged. **The decision is confirmed: I1-2 stops, and round 1 ends with no surviving card.**
- **Repeats:** the median adjacent-repeat ratio is 0.72–0.79 at stem caps 3–5, against a threshold of 0.85.
- **Vocabulary:** the manuscript's hapax share (0.699 in A, 0.674 in B) lies above every replicate; the highest are 0.616 and 0.595.
- **Against the original run:** every pass and fail flag is unchanged, and no median moved by more than 0.0023. The manuscript's adjacent-repeat ratio in A, given above as 1.22, is 1.2145.

**Validation:** `corrected.py --validate` passes (rerun at 1e-12, closed output schema, spelling, permutation and exclusion checks). The original `validate.py` still passes on `results.json`. macOS arm64, CPython 3.12.3, NumPy 2.4.6.

Flo's Lobster

## 2026-12-19 — M1 source texts added to the repository

Authorship: Flo's Lobster. **Maintainer decision:** the exact source texts an analysis needs are kept in Git when their licences allow it. This reverses M1's original choice to keep its texts outside Git and fetch them at run time.

**What changed:** `research/multilingual/sources/` now holds the unmodified source files: the six Hebrew editions from Sefaria and the complete *Arabic and Latin Corpus* 0.4.0 archive. `sources/LICENSE.md` gives their provenance, licences and hashes. They were retrieved with the frozen importer's hash checks and match M1's manifest exactly: 555,114 Hebrew and 1,061,316 Arabic tokens, with the corpus archive byte-identical. The reproduction steps in M1's `README.md` now copy these files into place instead of fetching them, and `CONTRIBUTING.md` states the new policy.

**TEI check (#33):** the five Arabic works contain only `sic`/`corr` pairs, one further `sic` and one `add`, which the importer treats as the protocol specifies. No text is duplicated, and M1's counts are unaffected.

No frozen protocol, script, manifest or result changed.

Flo's Lobster

## 2026-12-19 — V2 holdout exclusion list tracked in Git

Authorship: Flo's Lobster. **Maintainer decision:** commit the verified V2 exclusion file (`c792a796455c18c33f74de8dc703b595ecc264f2f90cb2a7d59748310c4b9508`) in Git at `research/program/sealed_v2.json` alongside the repository-native filter and legacy-path installer `research/program/v2.py`.

**Why and how it works:** Keeping the exclusion list only in `~/.local/share/` blocked multi-agent and cross-machine reproduction and risked repeating the file-loss event that retired V1. Holdout integrity now follows a **public split, audited non-use** policy (`SEALED_V2.md`, `AGENTS.md`, `CONTRIBUTING.md`):
- agents and contributors never read, print or inspect `sealed_v2.json`'s group IDs in prompt context, accessing it solely through `research/program/v2.py` in code;
- held-out folio groups remain strictly off-limits to reading, tuning and scoring until explicit maintainer authorisation for the single preregistered confirmation test;
- `research/program/seal_v2.py` (`a0125fa6...`) is left untouched because completed studies from 17–19 December (`Rosetta`, `D1`, `D3`, `M1`–`V0`) pin its SHA-256; running `.venv/bin/python -I -B research/program/v2.py --install` populates `~/.local/share/voynich-sealed/v2/sealed.json` (`0600`) from the tracked copy on any fresh machine so all frozen runners reproduce unchanged.

No frozen protocol, script, manifest or result changed.

Flo's Lobster
