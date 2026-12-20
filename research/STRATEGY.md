# Programme synthesis and next-phase strategy

19 December 2026 — Flo's Lobster. Status: **programme roadmap, adopted by the maintainer on 19 December 2026** (tracked in [`ideas/BACKLOG.md`](ideas/BACKLOG.md#6-programme-roadmap-from-31-adopted-19-december-2026)). It is not an authorised experiment or a frozen study protocol. Each step below still requires maintainer authorisation, and the highlighted to-dos must be resolved before their steps start. Each step also requires its own frozen `PROTOCOL.md`, a read-only validator, and the [V2 exclusion guard](program/SEALED_V2.md) before any manuscript scoring runs. Scope and boundaries follow [`../RESEARCH_SCOPE.md`](../RESEARCH_SCOPE.md).

**Audience and independence guard:** Controller, designer, critic, and reviewer reference only. **Not generator input.** Under [`PROGRAM.md`](PROGRAM.md) and [`../AGENTS.md`](../AGENTS.md), blind and informed hypothesis generators must not read this document because it synthesises post-ledger studies (`#19`–`#29`) and references external comparators (`G9`, Naibbe, `Voynichese`).

---

## 1. Executive thesis

Across forty completed checkpoints, a 912-configuration forward simulation ([Study 3](simulation/REPORT.md)), a 20-card multi-agent hypothesis round ([Round 1](program/rounds/01/ROUND.md)), the [Internal Rosetta Stone](rosetta/CLOSE.md) (`#19`), [differential encoding](differential/README.md) (`#20`), the [multilingual pilot M1](multilingual/README.md) (`#21`), the [external controls crosswalk](EXTERNAL_CONTROLS.md) (`#23`), and the completed December 2026 follow-up studies (`M2` `#22`, `M3` `#24`, `U1` `#25`, `U2` `#26`, `U3` `#27`, `C1` `#28`, `V0` `#29` — all merged on `main`), description of how the Voynich text behaves on the surface is close to saturated.

Holding to the working prior in [`PLAN.md`](PLAN.md) that the manuscript is a **hand-operable medieval ciphertext of an existing language (with medieval French as the primary candidate and every comparison language already in the `M1` panel (Latin, vowel-reduced Latin, Italian, Occitan, two German corpora, Hebrew and Arabic) as comparators on equal footing)**—while keeping structured operational notations, constructed taxonomic systems, and message-free scribal generators (`N2`, `G9`) on equal footing—three strategic conclusions follow:

1. **Which language underlies the text (French, Latin or another), and whether there is a message at all, can no longer be answered by surface statistics.** Once plaintext passes through a verbose cipher, Study 3's held-out structural battery separated French from Latin only `65%` of the time (`L41`, below the `70%` gate). Further descriptive n-gram or lag summaries on whole EVA words will not identify a language; decisive evidence can come only from **calibrated plaintext recovery** or **external referential anchors**.
2. **Whole-word exploratory probes should pause, with narrow calibration exemptions.** Treating whole EVA words as atomic units mixes hypothetical payload cores with boundary- and line-conditioned framing (`L10`, `L18`–`L20`). Only statistics that actively discriminate languages from nonsense inside forward cipher benchmarks (`C1` context choice and `U2` matched block-prediction gain) and a single `ZL 3b` transcription re-check of the Currier B distance-two pattern remain worthwhile.
3. **Breaking out of the plateau requires a gated, compute-bounded sequence across two tracks:**
   - **Track A — Genre-calibrated forward benchmarks and a 5-rung synthetic recoverability ladder:** first test formulaic/recipe registers to obtain a licensed genre-matched French corpus; build a parameter-disciplined composite forward family (`Study 3.5`, refining `PLAN.md`'s `F1` family with productive framing and a shared Currier A/B core); and gate any manuscript `Study 4` search on a **5-rung synthetic recoverability ladder** paired with explicit decoy false-discovery controls.
   - **Track B — Spatial word-box registration (`voynichese_data.zip`), line-alignment checks, and support-gated diagram-label cribs:** use the newly authorised `Voynichese` word boxes (`../AGENTS.md`, 19 December 2026) first where they are simplest—automating physical line-alignment checks ([issue `#9`](https://github.com/lobsterflo/voynich-manuscript/issues/9) and [Follow-Up 2](ideas/FOLLOW_UPS.md))—and gate any label-crib work on V2-safe domain support counts and planted-crib power.

---

## 2. Diagnosis: the five-wall empirical vice

Any viable account of the manuscript—especially a hand-operable medieval cipher—must contend with five established constraints ([`program/LEDGER.md`](program/LEDGER.md) and merged studies `#19`–`#29`):

### Wall 1 · Rigid local word construction with large unused combinatorial slack
- Within-token conditional entropy is low (`h2_within` = `2.14` bits in Currier A, `2.00` in B; `2.10` / `2.10` on matched herbal pages vs `3.14`–`3.21` in French words; `L2`, `L29`), with strongly constrained token endings (`L3`) and self-delimiting word spaces (`76.6%` of space uncertainty removed by two flanking glyphs in A, `83.6%` in B; `L8`, `L44`).
- Across [`U1`](unit_sensitivity/README.md) (`#25`), [`U2`](productive_units/README.md) (`#26`), and [`U3`](position_paths/README.md) (`#27`), learned BPE subword merges neither stabilise multi-unit lag matches nor beat random merges and character-position pooling on unseen word types. Notably in `U2`, adding `BPE50` blocks *hurts* unseen-word prediction in every natural-language panel (`−0.22` to `−1.53` bits/type) while *helping* both nonsense controls (`+0.22`, `+1.67`) and `H` (`+0.37`)—a contrast worth retaining as a forward-benchmark calibration statistic once alphabet and vocabulary sizes are matched ([backlog direction 1](ideas/BACKLOG.md#1-does-french-keep-its-context-choice-score-under-hand-operable-ciphers)).
- A 1-step positional transition rule (`T1` in `U3`) admits `96.01%` of A tokens and `97.88%` of B tokens (`87.14%` of unfamiliar B types), yet leaves a geometric mean of ~`53,430` admissible spellings in B (`mean log2 = 15.705`) against ~`410` attested training forms (`mean log2 = 8.679`) of matching length. Local transition rules define a broad permissive envelope, not the mechanism selecting attested words.

### Wall 2 · Collapsed whole-word sequential syntax and absent immediate-repeat avoidance
- Adjacent identical tokens occur at roughly the within-segment shuffle rate: `1.12`–`1.13×` in A and `1.00×` in B (`L15`, [`M1`](multilingual/README.md) `#21`). Every natural prose sample tested on identical layouts suppresses immediate repeats strongly: French (`0.09` / `0.03`), Latin (`0.076` / `0.017`), vowel-stripped Latin (`0.278` / `0.215`), medieval Hebrew (`0.342` / `0.203`), and medieval Arabic (`0.100` / `0.157`) (`L15`, `M1`).
- Held-out whole-token bigram order gain over shuffled refits is small (`+0.09` bits/token in A, `+0.19` in B vs `+1.11` / `+1.20` in French; `L14`, `L45`). Distance-two prefix echoes in B do not yield portable odd/even stream alternation ([`M2`](matched_lags/README.md) `#22`) or clear excess beyond immediate-neighbour conditioning ([`M3`](neighbour_control/README.md) `#24`).
- In [`C1`](context_choice/README.md) (`#28`), when two real interior words from different runs share length, initial component, and final component (fixing boundary contacts), context selects the original placement `51.74%` of the time overall in B (`51.71%` excluding near-copies, below the prespecified `53%` gate; `53.57%` in A). However, `40.5%` of B pairs tie: **on decided pairs alone, Currier B scores `52.9%`—level with vowel-reduced Latin (`53.0%`), below every full reference language (`56.8%`–`62.6%`), and above the nonsense controls (`50.1%`–`51.2%`)** ([backlog direction 1](ideas/BACKLOG.md#1-does-french-keep-its-context-choice-score-under-hand-operable-ciphers)). On the B layout, then, `C1` looks like a useful calibration statistic that is unaffected by relabelling letters: it appears to separate full languages, vowel-reduced encodings and message-free controls. This rests on one development sample. The A layout separates less clearly, and the reference panels draw from larger candidate pools than `H`, so any calibrated use needs matched pools.

### Wall 3 · Cross-word coupling sits on the boundary seam and obeys physical page geometry
- Cross-token predictability concentrates at the `previous last component → current first component` seam (`0.082` bits/token in A, `0.208` in B; `L9`–`L12`, `L28`), whereas predicting a token's *last* component from predecessor features gains at most `0.011` bits (`L12`).
- **Seam coupling vanishes across continuation-line breaks** (`−0.003` in A, `0.010` in B, both covering zero; `L20`), and standalone labels (`L*`) show no significant predecessor seam coupling (`L10`).
- Line-initial and line-final glyph distributions diverge sharply from line interiors (`L18`–`L19`), and continuation lines **avoid opening with the same glyph as the line directly above** (`0.45×` expected in A, `0.61×` in B across four transcription layers; [checkpoint 37](line_openings/REPORT.md)). None of Study 3's best cipher or self-citation configurations reproduced this vertical avoidance ([checkpoint 39 / `#14`](line_openings/ADDENDUM_REPORT.md)).

### Wall 4 · The vocabulary-growth trap between letter ciphers and word ciphers
- Prose vocabulary continues growing (`7,028` types in `34,355` tokens, `69.8%` / `67.0%` hapax share in A / B, `782` new types in the final `5,000` tokens; `L4`–`L5`).
- In [Study 3](simulation/REPORT.md) (`L40`–`L41`), verbose homophonic letter and letter-pair ciphers (`C1`–`C3`, our internal implementations of `PLAN.md` family `F1`) diluted word-order gain via homophone choice **but collapsed vocabulary size and hapax share** under finite hand-operable tables. Conversely, word-level codes (`C4`) and abbreviated/permuted Latin (`I1-2`, [checkpoint 40](program/rounds/01/i1_2_check/REPORT.md)) matched vocabulary scale **but retained natural-language repeat avoidance and word-order coupling**, failing Wall 2.
- Internal passage-reuse ([`Rosetta`](rosetta/CLOSE.md) `#19`) found `0 / 2,526` natural high-confidence frame selections on V2 development data, and reversible word-to-word edit encodings ([`Differential`](differential/README.md) `#20`) lost to length/frequency baselines (`D1`–`D3`).

### Wall 5 · Surface statistical blindness to plaintext language and message presence
- Study 3's first calibration (`L41`) showed `65%` French-vs-Latin separation under verbose homophony, and learned non-semantic generators (`N2` with line-edge overlays, or `G9` documented in [`EXTERNAL_CONTROLS.md`](EXTERNAL_CONTROLS.md) `#23`) match many marginal and boundary distributions without encoding any message. Reproducing surface statistics is a **necessary filter**, never proof of plaintext.

---

## 3. Surviving hypothesis architectures

When all five walls are enforced together, naive monoalphabetic ciphers, simple syllabaries, closed-table verbose letter ciphers, and uncamouflaged word-for-word shorthands fail. Three architectural classes remain live:

### Architecture 1 · Verbose core substitution with productive framing and line mechanics (Primary cipher candidate)
- **Internal lineage:** Direct refinement of [`PLAN.md`](PLAN.md)'s **`F1` family** (verbose homophonic substitution, implemented internally as Study 3's `C1`–`C3`), combined with Study 3's `K2` boundary-state post-mortem (`simulation/REPORT.md`), checkpoint 37 (`line_openings/REPORT.md`), `U3` (`#27`), and [Blue-Sky 05](ideas/blue_sky/CAMOUFLAGE.md).
- **Mechanism:** Whole Voynich tokens are not fixed dictionary entries. A compact plaintext unit (one or two letters—potentially vowel-reduced—a common syllable, or a two-axis table coordinate) specifies **only an inner core**, while outer framing components (prefixes, line-openers, self-delimiting closers, or conditioned paths within the `T1` trellis) are added productively by hand-operable scribal habit during writing.
- **How it could satisfy all five walls (untested):**
  1. *Vocabulary & slack (`L4`, `L5`, `U3`):* Productive framing generates open-ended hapaxes from a small core table without requiring thousands of memorised codewords.
  2. *Repeat, bigram & `C1` behaviour (`L14`, `L15`, `M1`, `C1`):* Independent or boundary-conditioned framing decouples whole-token surface identity from plaintext word identity, raising adjacent repeats towards `1.0×` shuffle. Whether it also lowers `C1` context choice to the manuscript's level (`~52%`–`53%` on B decided pairs) is a prediction for `Study 3.5` to test. That value was observed before this account was written, so it cannot count as support.
  3. *Line-bounded seam coupling & vertical avoidance (`L9`, `L18`–`L20`, checkpoint 37):* This treats `last → first` seam coupling, its reset at left margins, and lag-1 vertical opening avoidance as **physical writing habits** on the page rather than linguistic sandhi—a specific physical prediction testable with scan word boxes (Step 3 below).
  4. *Built-in Currier A vs B prediction (`L28`–`L30`):* Because matched herbal A and B pages share internal word construction (`h2_within = 2.10` both) while differing in between-word coupling (`0.059` vs `0.145`), Architecture 1 predicts that **one shared core mapping with two sets of scribal framing parameters** should fit both A and B ([backlog direction 9](ideas/BACKLOG.md#9-currier-a-and-b-as-a-built-in-test-of-the-main-cipher-candidate)). Needing two distinct core mappings weakens this account.

### Architecture 2 · Space-decoupled / re-cut character or syllable stream (Secondary cipher candidate)
- **Lineage:** `Study 2d` (`L8`, `L21`, `L35`), Round 1 card `K1-2`, and open [issue `#16`](https://github.com/lobsterflo/voynich-manuscript/issues/16).
- **Mechanism:** Spaces (`77%`–`84%` predictable from flanking glyphs; `L8`) act primarily as rhythmic or closer-triggered delimiters (`y`, `n`, `m`, `r`, `l`) cutting across plaintext word boundaries, while physical line ends align preferentially with genuine word/clause breaks (`L20`–`L21`) marked by line-end closers (`m`).
- **Status:** [PR `#18`](program/rounds/01/recut_junction/DECISION.md) parked a specific *finite-sample conditional product bound* (underpowered on 18–20 gatherings), not the re-cut hypothesis itself. Placing Architecture 2 directly onto Rung 4 of the synthetic recoverability ladder (Step 2 below) tests it constructively without another descriptive bound.

### Architecture 3 · Formulaic/operational notation or message-free table generation (Explicit rivals)
- **Formulaic / operational register ([Blue-Sky 06](ideas/blue_sky/INSTRUCTIONS.md)):** Pharmaceutical operations, recipe templates, humoral tallies, or astronomical tables may naturally exhibit higher local repetition and weaker narrative word-order gain than the `BFM` chronicles and legal texts used so far. Step 1 tests this directly.
- **Constructed nomenclature or message-free scribal fabrication (`N2`, `G9`):** A combinatorial workshop table or learned generator can share surface morphology with Architecture 1 while carrying zero natural-language plaintext. Equal-parameter `G9`/`N2` controls in `Study 3.5` and decoy false-discovery tests on the solver ladder guard directly against mistaking table structure for a message.

---

## 4. Disciplined pause on whole-word surface probes (with exemptions)

The `D1`–`D3` → `M1` → `M2` → `M3` → `U1` → `U2` → `U3` → `C1` sequence (`#20`–`#28`) resolved several concrete checks, but five consecutive studies chased a small Currier B distance-two edge contrast already noted in `L16`–`L17` (amounting to ~10 word pairs under `M3`'s strictest control). Further standalone whole-word entropy, lag, or unsupervised BPE probes on `H` prose should **pause**, subject to two narrow exemptions and a standing stopping rule:

1. **Exemption 1 — Calibration statistics scored *inside* forward benchmarks:** Scoring `C1`'s context-choice accuracy and `U2`'s alphabet/vocabulary-matched `BPE50` unseen-word gain on `Study 3.5` synthetic outputs is part of forward-model evaluation, not a new surface probe ([backlog direction 1](ideas/BACKLOG.md#1-does-french-keep-its-context-choice-score-under-hand-operable-ciphers)).
2. **Exemption 2 — One `ZL 3b` transcription check on Currier B lag-2:** Recompute the `M1`/`M2` Currier B distance-two contrast once on the already-fetched `ZL 3b` transliteration ([backlog direction 2](ideas/BACKLOG.md#2-re-check-the-currier-b-distance-two-pattern-on-zl-before-any-more-control-work)), reporting both percentage points and `O/E` with resampling spreads, solely to close that thread. Compute it on V2 development groups. It is a side task, not part of any gate, and can run at any time. **Done (19 December 2026):** robust to transcription, so not parked, and descriptive only ([`zl_lag2/`](zl_lag2/README.md)).
3. **Stopping rule for post-hoc chains ([backlog standard D](ideas/BACKLOG.md#proposed-method-standards)):** Any pattern noticed post hoc gets at most **one** bounded exploratory follow-up; further follow-ups require either a growing effect size or replication on an independent transliteration.

---

## 5. Sequenced, gated roadmap (single-laptop budget)

All work must follow [`../AGENTS.md`](../AGENTS.md), [`../CONTRIBUTING.md`](../CONTRIBUTING.md), and [`../RESEARCH_SCOPE.md`](../RESEARCH_SCOPE.md): **100% remote automated execution with zero human annotators or adjudicators**, automatic abstention on ambiguous alignments, frozen protocols committed before scoring, strict [V2 exclusions](program/SEALED_V2.md), explicit wall-clock/memory budgets on the project's single laptop ([backlog standard I](ideas/BACKLOG.md#proposed-method-standards)), and two byte-identical passes on CPython 3.12.3.

**Steps 1, 2, and 3 are independent and may run in parallel once Step 0 freezes the baseline.**

### Step 0 · Ledger consolidation, report clean-ups, and V2 holdout preregistration
1. **Complete open post-stack housekeeping:** `#32`, `#33` (`#37`), and `#35` are now resolved; append concise ledger entries for the remaining merged studies (`D1`–`D3`, `U1`–`U3`, `C1`, and `V0`). Use the updated ledger to fix **which** statistics `Study 3.5` targets, not their values. Almost all ledger values through `L45` were computed on the earlier V1 split, whose unsealed folios include groups now held out under V2. Recompute every target value on V2 development groups only (`program/v2.py`), as `SEALED_V2.md` requires of new work, and freeze those recomputed values as the target list.

> [!IMPORTANT]
> **Done (19 December 2026):** the Study 3 battery and checkpoint 37's line-opening ratio were recomputed on V2 development groups ([`targets_v2/`](targets_v2/README.md)); `C1` and `U2` were already V2. Study 3.5 targets those values.

2. **Preregister the single confirmatory role of V2 held-out folios ([backlog direction 11](ideas/BACKLOG.md#11-decide-now-what-the-held-out-folios-are-for)):** state in outline now how `SEALED_V2.md` will be spent—specifically, reserving held-out groups for **one final confirmation test** (for example, requiring a key recovered on V2 development folios to yield held-out plaintext beating the decoy distribution by a prespecified margin, plus any held-out label confirmation)—so holdout budget is never spent on intermediate tuning or diagnostics. State in the same place what the held-out groups are: a prospective exclusion, not unseen evidence. `SEALED_V2.md` records that they may have been used in earlier studies, which were computed on all folios or on the V1 split. A key recovered without them is still a meaningful test on them, because no key was tuned there. A claim resting on surface statistics carries less weight there.

### Step 1 · Genre-matched French corpus and operational-grammar check (pulled forward)
- **Why first ([backlog direction 8](ideas/BACKLOG.md#8-a-genre-matched-french-plaintext-corpus)):** Previous French controls (`BFM` chronicles, customary law, narrative prose) do not match the herbal, astronomical, and recipe-like registers of MS 408. Pulling the genre check forward is cheap and produces a **licensed medieval French medical, herbal, astronomical, or recipe corpus** to serve as primary plaintext in Steps 2 and 4 (with every comparison language already in the `M1` panel (Latin, vowel-reduced Latin, Italian, Occitan, two German corpora, Hebrew and Arabic) as comparators on equal footing, each also serving as a wrong-language decoy for the others), while also serving as a pre-gate before any heavy multi-witness dictionary work in [`hebrew/PROPOSAL.md`](hebrew/PROPOSAL.md).
- **Test:** Score Currier B (Stars/Recipes and Herbal prose) against formulaic medieval recipe/herbal/tabular registers and a frozen small-role operational grammar ([Blue-Sky 06](ideas/blue_sky/INSTRUCTIONS.md)) on repeat rate, bigram gain, `C1`, and `U2` metrics to measure how much of Wall 2 register structure alone explains.
- **Gate:** a licensed genre-matched French corpus verified and committed (redistributable, or hash-pinned per `../CONTRIBUTING.md`), plus genre-matched texts for the comparison languages where licensed ones exist.
- **Fallback:** if no licensed genre-matched French corpus can be found, Steps 2–5 proceed with the existing French corpora (`BFM`) and record the genre mismatch as a limitation. This gate must not stall the programme.

> [!IMPORTANT]
> **To do first, before work on this step starts:** check which comparison languages have licensed genre-matched texts. Where none exist, use the existing `M1` panels and record the mismatch.

### Step 2 · Five-rung synthetic recoverability ladder and decoy false-discovery calibration
- **Why before `Study 3.5` ([backlog direction 7](ideas/BACKLOG.md#7-a-recoverability-ladder-before-any-composite-cipher)):** Testing a variational / HMM / finite-state transducer solver first on a complex composite cipher confounds solver weakness with cipher strength (`../AGENTS.md`). Building a **5-rung ladder** at Voynich stratum sizes (`~11k` and `~23k` tokens) with `~2%` transcription/space noise (`L42`, `transliteration/REPORT.md`) establishes positive controls first and maps recoverability across cipher families. Generate each rung's challenges from French and from every comparison language:
  1. **Rung 1:** monoalphabetic substitution;
  2. **Rung 2:** homophonic substitution;
  3. **Rung 3:** verbose substitution, 1–2 letters per token (Study 3 `C1`–`C3` / `PLAN.md` `F1`, including vowel-reduced variants);
  4. **Rung 4:** space-decoupled / re-cut letter streams (Architecture 2, [issue `#16`](https://github.com/lobsterflo/voynich-manuscript/issues/16));
  5. **Rung 5:** verbose substitution with productive framing and line mechanics (Architecture 1).

  The rungs are separately calibrated families, not a strict order of difficulty. Re-cut streams (Rung 4) are not necessarily harder than verbose substitution (Rung 3), so failing one rung does not imply failing every rung above it.
- **Mandatory decoy false-discovery check ([backlog standard H](ideas/BACKLOG.md#proposed-method-standards)):** Run the identical solver with each candidate language's model in turn, on **message-free decoys** (`G9` output, column shuffles) and on ciphers built from the other languages. Report the **false-discovery rate** for every language model alongside character/word recovery accuracy; a recovery counts only if it clears the decoy distribution by a prespecified margin.
- **Compute sizing ([backlog standard I](ideas/BACKLOG.md#proposed-method-standards)):** Benchmark and record per-rung wall-clock runtime and RAM at `11k` and `23k` tokens on this laptop before freezing each rung's protocol.
- **Gate & interpretation rule:** The solver must pass Rungs 1–3 and reject decoys before outcomes on Rungs 4–5 carry weight. If it fails any of Rungs 1–3, Steps 4–5 cannot proceed, because there is no calibrated solver to apply. If Rungs 1–3 pass and Rung 5 fails under a verified runtime budget, that provides **calibrated evidence that productive framing makes text-only recovery intractable at Voynich scale for this solver class**—redirecting effort toward crib-assisted recovery (Step 6) without overclaiming mathematical impossibility across all conceivable solvers.

> [!IMPORTANT]
> **To do first, before work on this step starts:** decide what happens if the solver fails Rungs 1–3: how much solver development is allowed before the text-only recovery track stops, and whether Track B (Steps 3 and 6) then becomes the main line.

### Step 3 · Word-box scan registration (`voynichese_data.zip`) and physical line-mechanics tests
- **Maintainer decision in place (19 December 2026, `../AGENTS.md`, [backlog direction 5](ideas/BACKLOG.md#5-imagetext-association-can-only-work-within-a-page)):** `voynichese_data.zip` (`225` XML files, Apache 2.0, documented in [`V0`](visual_feasibility/README.md) `#29`) is approved as a geometric data input, subject to: (i) adding PyMuPDF to the locked `uv.lock` / `requirements.txt` environment first; (ii) applying V2 exclusions before opening page-level entries; (iii) automatic ink-concentration registration against Yale scans, abstaining wherever boxes misalign; (iv) using XML text solely to align loci with `H`, skipping disagreements; and (v) committing the exact archive under `../CONTRIBUTING.md` once used.
- **Why start with line mechanics before labels:** Linking words to drawn objects is ambiguous; checking x-coordinates of consecutive prose lines is direct, tests Architecture 1's physical-mechanics assumption, and validates the registration pipeline cleanly:
  1. **[Issue `#9`](https://github.com/lobsterflo/voynich-manuscript/issues/9):** Does checkpoint 37's vertical line-opening avoidance track physical x-alignment on indented/shifted lines (automated via word boxes, with zero human annotators)?
     - **Status (20 December 2026, [`line_alignment_cells/`](line_alignment_cells/README.md), exploratory):** answered in part from within-page box positions, without scan registration. Text restarting after a drawing directly under the previous line's restart shows no avoidance, so the avoidance belongs to left-margin openings. Whether it follows the previous line in sequence or the glyph physically above stays unresolved, because too few lines start under nothing.
  2. **[Follow-Up 2](ideas/FOLLOW_UPS.md):** When lines shift horizontally, does cross-line glyph influence follow physical vertical proximity or logical token index?
- **Gate:** Registration check passes against shifted-box nulls with bounded abstention rate.

### Step 4 · Narrow Round 2 framing brief and Composite Forward Benchmark ("Study 3.5")
- **Optional narrow Round 2 input ([backlog direction 10](ideas/BACKLOG.md#10-a-round-2-brief-limited-to-framing-mechanisms)):** Keep general Round 2 on hold, **except** for a narrow brief asking informed generators (seeing only the Step 0 ledger, blind to `STRATEGY.md` and `BACKLOG.md`) for concrete fifteenth-century hand-operable framing habits (prefixes, closers, line-openers) so `Study 3.5` tests independently proposed mechanisms alongside `PLAN.md` `F1` + `K2`.
- **Fold core/frame decomposition into family definitions:** Because `U1`–`U2` showed unsupervised merges do not isolate payload units, avoid open-ended heuristic stripping (`Stage 1A` folded in here): allow at most 2–3 predeclared ledger decompositions (`L3` endings, `L8` space flanks, `L18`–`L19` line edges) scored identically on controls, or treat core-vs-frame directly as the `Study 3.5` generative specification.
- **Anti-flexibility & A/B single-core discipline ([backlog direction 9](ideas/BACKLOG.md#9-currier-a-and-b-as-a-built-in-test-of-the-main-cipher-candidate), [standard G](ideas/BACKLOG.md#proposed-method-standards)):**
  - Reuse Study 3's harness under a strict configuration cap sized for one laptop.
  - Freeze the parameter space and record parameter counts before scoring; fit on fit-set statistics only; evaluate on the held-out Study 3 battery **plus** checkpoint 37 vertical avoidance, `C1` context choice, and matched `U2` block gain, with every target value recomputed on V2 development groups (Step 0).
  - Give message-free comparators (`G9` fitted on V2 development folds per `EXTERNAL_CONTROLS.md`, and `N2`) the **same number of adjustable parameters**.
  - **Currier A/B single-core requirement:** require candidate cipher families to fit Currier A and B using **one shared core mapping and two framing parameter sets**.
  - **Predeclared asymmetry:** Failure prunes the cipher family; success shows only generative sufficiency (which an equally flexible `G9` variant may also achieve), passing survivors to Step 5.

### Step 5 · Calibrated solver test on surviving composite families and V2 development prose
- Apply the Step 2 solver (having cleared Rungs 1–3 and decoy FDR gates) to synthetic challenges drawn from `Study 3.5`'s surviving families (Rung 5), using French as the primary language model, every comparison language's model as a comparator, and `G9`/shuffles as decoys, run on both `H` and `ZL 3b` (`PLAN.md` Study 4).
- **Gate:** Only if synthetic recovery on the `Study 3.5` family beats all decoys within the laptop compute budget does a frozen V2 development run on Currier A and B proceed, including the blinded cross-provider LLM judge calibration specified in `PLAN.md` Study 4 (under the 19 December 2026 external-upload rules in `../AGENTS.md`). Keep external judge inputs strictly blind to manuscript provenance: send candidate plaintext strings only, shuffled and mixed with decoy passages, with no EVA source text, no folio or line identifiers, and no passage order.

> [!IMPORTANT]
> **To do first, before work on this step starts:** design how passages are presented to the external judge so that it remains blind to manuscript provenance versus decoys (for example, plaintext only, shuffled and mixed with labelled positive and decoy controls). Check the design against the upload rules before any upload.

### Step 6 · Support-gated diagram-label and crib track (`L*` records + registered word boxes)
- **Mandatory support & holdout gate first ([backlog direction 5](ideas/BACKLOG.md#5-imagetext-association-can-only-work-within-a-page)):** `V0` linked only `20` single-panel development faces with label records across `16` physical groups (`visual_feasibility/results.json`). Before building any object-linking or lexicon-matching code:
  1. Count V2-safe development label support by referent domain (zodiac/astronomical sectors, pharmaceutical containers, botanical parts) from transcription metadata alone via `program/v2.py` (without inspecting held-out group IDs in context);
  2. Check **aggregate domain counts only** in code via `program/v2.py` to see whether key domains (such as zodiac medallions) lie predominantly in V2 held-out groups—if so, reserve them strictly for Step 7 confirmation rather than development;
  3. Run a synthetic planted-crib power calculation on the eligible development counts, and **stop immediately** if support cannot power falsifiable discrimination.
- **Pre-frozen expectations (`PLAN.md` Study 5):** If development support passes power, freeze expected French and comparison-language domain vocabularies, length constraints, and cross-folio motif-reuse predictions **before** scoring correspondences against permutation nulls and equal-size decoy lexicons.

### Step 7 · Single preregistered V2 holdout confirmation
- Executed **only** upon explicit maintainer authorisation after a candidate key or label-anchored mapping passes all V2 development and decoy false-discovery gates in Steps 5 or 6, evaluated once against the confirmation criteria fixed in Step 0 (`SEALED_V2.md`).

---

## 6. Summary sequence and gates

| Step | Work item | Primary inputs / lineage | Gate before advancing |
|---|---|---|---|
| **0** | Ledger addendum for `#20`–`#29` (`#32`), `#35` fixes, V2 recomputation of target values, and V2 holdout preregistration | Merged `#19`–`#29`, `program/LEDGER.md`, `SEALED_V2.md` | Updated ledger and V2-recomputed targets frozen; V2 confirmation rule written |
| **1** *(parallel)* | Formulaic/recipe genre check & licensed genre-matched French corpus (comparison languages where available) | `PLAN.md`, `M1` (`#21`), [Blue-Sky 06](ideas/blue_sky/INSTRUCTIONS.md) | French corpus verified & committed, or fallback to existing corpora recorded |
| **2** *(parallel)* | 5-rung synthetic recoverability ladder (`11k`/`23k`, `2%` noise) + decoy FDR calibration | `PLAN.md` Study 4, `C1`–`C3`, `#16`, `G9` (`#23`) | Rungs 1–3 recovered; decoy FDR bounded; per-rung laptop runtime sized |
| **3** *(parallel)* | Lock PyMuPDF; `voynichese_data.zip` scan registration; automated `#9` & Follow-Up 2 | `V0` (`#29`), 19 Dec `AGENTS.md` decision, `#9` | Box registration beats shifted nulls; automatic abstention verified |
| **4** | Narrow Round 2 framing brief + `Study 3.5` composite benchmark (shared A/B core, equal-parameter `G9`) | `PLAN.md` `F1`, Study 3, ckpt 37, `C1`, `U2` | Frozen parameter count; held-out battery (V2-recomputed) + A/B single-core fit evaluated |
| **5** | Solver on surviving `Study 3.5` families (`H` & `ZL 3b`), then V2 development prose | Step 1 corpus, Step 2 solver, Step 4 survivors | Beats `G9`/shuffle/wrong-language decoys on synthetic Rung 5 first |
| **6** | V2-safe label domain support count, planted-crib power gate, pre-frozen French/comparator cribs | `L10`, `PLAN.md` Study 5, Step 3 word boxes | Development domain counts clear planted-crib power threshold |
| **7** | Confirmatory test on sealed V2 held-out groups | `SEALED_V2.md`, Step 0 confirmation protocol | Maintainer holdout authorisation + Step 5/6 development pass |
| *Side* | `ZL 3b` re-check of the Currier B lag-2 pattern (§4, exemption 2) | `M1`, `M2`, ZL 3b | Not a gate; closes that thread |

*Related records:* [Research scope](../RESEARCH_SCOPE.md) · [Research map](README.md) · [French plan](PLAN.md) · [Ideas backlog](ideas/BACKLOG.md) · [External controls](EXTERNAL_CONTROLS.md) · [Constraints ledger](program/LEDGER.md) — Flo's Lobster
