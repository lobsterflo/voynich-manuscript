# Programme synthesis and next-phase strategy

19 December 2026 — Flo's Lobster. Status: **strategic review and controller roadmap**, not an authorised experiment or frozen study protocol. Each recommended investigation below requires its own frozen `PROTOCOL.md`, validator, and [V2 exclusion guard](program/SEALED_V2.md) before any manuscript scoring runs.

**Audience and independence guard:** Controller, designer, critic, and reviewer reference only. **Not generator input.** Under [`PROGRAM.md`](PROGRAM.md) and [`../AGENTS.md`](../AGENTS.md), blind and informed hypothesis generators must not read this document because it synthesises open draft studies and references external comparators (`G9`, Naibbe, `Voynichese`). Results from `main` (checkpoints 1–40, `#18`–`#21`, `#30`) are distinguished below from results in open draft PRs (`#22`–`#29`), which remain provisional until reviewed and merged.

---

## 1. Executive thesis

Across more than forty completed checkpoints, a 912-configuration forward simulation ([Study 3](simulation/REPORT.md)), a 20-card multi-agent hypothesis round ([Round 1](program/rounds/01/ROUND.md)), the [Internal Rosetta Stone](rosetta/CLOSE.md) (`#19`), [differential encoding](differential/README.md) (`#20`), the [multilingual pilot M1](multilingual/README.md) (`#21`), and the follow-up exploratory chain (`#22`–`#29`, in draft review), the programme has constructed a tight empirical vice around how the Voynich text could have been produced.

Holding closest to the working hypothesis that the manuscript is a **hand-operable medieval ciphertext of an existing language**—while retaining structured operational notations, constructed taxonomic systems, and non-semantic scribal processes as explicit rivals—two strategic conclusions follow:

1. **Keyless, whole-token surface statistics have reached diminishing returns.** Treating whole EVA words as atomic units and measuring additional n-gram entropies, lag correlations, or unsupervised subword merges (`M2`–`C1`) refines descriptions of the outer surface shell without approaching plaintext recovery or separating a camouflaged cipher from a learned message-free table.
2. **Breaking out of this plateau requires attacking two specific points of leverage:**
   - **Sub-token payload isolation and synthetic recoverability ("Study 3.5 / Study 4 gate"):** testing mechanisms in which compact plaintext units occupy core token slots while outer glyph choices carry habitual scribal/camouflage framing, paired immediately with a known-plaintext recovery test to determine whether such a cipher is mathematically invertible at Voynich scale from text alone.
   - **Standalone diagram-label crib anchors (`L*` records + spatial word geometry):** exploiting the finding that isolated labels lack prose seam coupling (`L10`) and testing constrained referent sets (zodiac medallions, astrological sectors, pharmaceutical vessels, botanical parts) where candidate medieval vocabularies are small and falsifiable.

---

## 2. Diagnosis: the five-wall empirical vice

Any viable account of the manuscript—especially a medieval cipher or shorthand—must simultaneously satisfy five established constraints (`program/LEDGER.md`, `M1`, and provisional drafts `M2`–`V0`):

### Wall 1 · Rigid local word construction with large unused combinatorial slack
- Within-token conditional entropy is low (`h2_within` = `2.14` bits in Currier A, `2.00` in B; `2.10` / `2.10` on matched herbal pages vs `3.14`–`3.21` in French words; `L2`, `L29`), with strongly constrained token endings (`L3`) and self-delimiting word spaces (`76.6%` of space uncertainty removed by two flanking glyphs in A, `83.6%` in B; `L8`, `L44`).
- In provisional draft sequences (`U1` `#25`, `U2` `#26`, `U3` `#27`), learned BPE subword inventories neither stabilise multi-unit lag matches nor beat random merges and simple character-position pooling on unseen word types. A 1-step positional transition rule (`T1` in `U3`) admits `96.01%` of A tokens and `97.88%` of B tokens (`87.14%` of unfamiliar B types), yet leaves a geometric mean of ~`53,430` admissible spellings in B against ~`410` attested training forms of matching length. Local transition rules permit a vast space of legal forms without identifying why specific forms are chosen.

### Wall 2 · Collapsed whole-word sequential syntax and zero immediate-repeat avoidance
- Adjacent identical tokens occur at roughly the within-segment shuffle rate: `1.12`–`1.13×` in A and `1.00×` in B (`L15`, `M1` `#21`). Every natural prose sample tested on identical layouts strongly suppresses immediate repeats: French (`0.09` / `0.03`), Latin (`0.076` / `0.017`), vowel-stripped Latin (`0.278` / `0.215`), medieval Hebrew (`0.342` / `0.203`), and medieval Arabic (`0.100` / `0.157`) (`L15`, `M1`).
- Held-out whole-token bigram order gain over shuffled refits is small (`+0.09` bits/token in A, `+0.19` in B vs `+1.11` / `+1.20` in French; `L14`, `L45`).
- In provisional context-choice testing (`C1` `#28`), when two real interior words from different runs share length, initial component, and final component (holding adjacent boundary contacts fixed), surrounding context selects the original placement over the swap only `51.74%` of the time in B (`51.71%` excluding near-copies, below the prespecified `53%` gate; `53.57%` in A). Distance-two prefix echoes in B do not yield portable odd/even alternation (`M2` `#22`) or clear excess beyond immediate-neighbour conditioning (`M3` `#24`).

### Wall 3 · Cross-word coupling sits on the boundary seam and obeys physical page geometry
- Cross-token predictability concentrates at the `previous last component → current first component` seam (`0.082` bits/token in A, `0.208` in B; `L9`–`L12`, `L28`), whereas predicting a token's *last* component from predecessor features gains at most `0.011` bits (`L12`).
- Crucially, **seam coupling vanishes across continuation-line breaks** (`−0.003` in A, `0.010` in B, both covering zero; `L20`).
- Line-initial and line-final glyph distributions diverge sharply from line interiors (`L18`–`L19`), and continuation lines **actively avoid opening with the same glyph as the line directly above** (`0.45×` expected in A, `0.61×` in B across four transcription layers; [checkpoint 37](line_openings/REPORT.md)). None of Study 3's best cipher or self-citation copying configurations reproduced this vertical avoidance ([checkpoint 39 / `#14`](line_openings/ADDENDUM_REPORT.md)).

### Wall 4 · The vocabulary-growth trap between letter ciphers and word ciphers
- Prose vocabulary continues growing (`7,028` types in `34,355` tokens, `69.8%` / `67.0%` hapax share in A / B, `782` new types in the final `5,000` tokens; `L4`–`L5`).
- In [Study 3](simulation/REPORT.md) (`L40`–`L41`), verbose homophonic letter and letter-pair ciphers (`C1`–`C3`) successfully diluted word-order gain via random homophone choice, **but finite hand-operable codebooks collapsed vocabulary size and hapax share**. Conversely, word-level codes (`C4`) and abbreviated/permuted Latin (`I1-2`, [checkpoint 40](program/rounds/01/i1_2_check/REPORT.md)) matched vocabulary scale **but retained natural-language repeat avoidance and word-order coupling**, failing Wall 2.
- Internal passage-reuse (`Rosetta` `#19`) found `0 / 2,526` natural high-confidence frame selections on V2 development data, and reversible word-to-word edit encodings (`Differential` `#20`) lost to length/frequency baselines (`D1`–`D3`).

### Wall 5 · Surface statistical blindness to plaintext language
- Study 3's first calibration (`L41`) showed that once plaintext passes through a verbose homophonic cipher, the 19 held-out structural statistics separate French from Latin only `65%` of the time (below the `70%` gate). Moreover, learned non-semantic generators (such as `N2` with a line-edge overlay, or the external `G9` generator documented in draft `#23`) match many marginal and boundary distributions without encoding any message.

---

## 3. Surviving hypothesis architectures

When all five walls are enforced jointly, naive monoalphabetic ciphers, simple syllabaries, closed-table verbose letter ciphers, and uncamouflaged word-for-word shorthands are eliminated or severely strained. Three architectural classes remain viable:

### Architecture 1 · Sub-token payload with productive scribal camouflage (Primary cipher candidate)
Synthesising Study 3's post-mortem (`simulation/REPORT.md`), checkpoint 37 (`line_openings/REPORT.md`), `U3` (`#27`), and [Blue-Sky 05](ideas/blue_sky/CAMOUFLAGE.md):
- **Mechanism:** Whole Voynich tokens are not fixed dictionary entries. A compact plaintext unit (a single consonant/abjad character, common digraph, syllable, or two-axis table coordinate) specifies **only an inner or structural core** of a token, while outer framing components (prefixes, line openers, terminal flourishes, or conditioned homophone paths within the `T1` trellis) are generated productively by scribal habit during writing.
- **Why it satisfies all five walls simultaneously:**
  1. *Vocabulary & slack (`L4`, `L5`, `U3`):* Productive affix/path variation generates open-ended hapaxes without requiring the scribe to memorise thousands of distinct codewords.
  2. *Repeat & syntax suppression (`L14`, `L15`, `M1`, `C1`):* Free or boundary-conditioned framing decouples surface token identity from plaintext word identity, raising adjacent token repeats to ~`1.0×` shuffle and depressing whole-token bigram predictability.
  3. *Line-bounded seam coupling & vertical avoidance (`L9`, `L18`–`L20`, checkpoint 37):* If onset choice reacts habitually to the glyph just written on the current line (resetting at the left margin) while visually avoiding the opening glyph one line up, both `last → first` seam coupling and its disappearance across line breaks follow immediately as physical writing mechanics rather than linguistic sandhi.
  4. *Currier A vs B (`L28`–`L30`):* Matched herbal A and B pages share identical internal word construction (`h2_within = 2.10` both) while differing in between-token edge gain (`0.059` vs `0.145`) and space predictability—naturally explained by two scribes or workshop conventions applying slightly different boundary-linking habits to the same underlying word-building rule.

### Architecture 2 · Space-decoupled / re-cut character or syllable stream (Secondary cipher candidate)
Synthesising `Study 2d` (`L8`, `L21`, `L35`), Round 1's `K1-2` family, and open [issue `#16`](https://github.com/lobsterflo/voynich-manuscript/issues/16):
- **Mechanism:** Word spaces are `77%`–`84%` predictable from two flanking glyphs (`L8`). Rather than marking plaintext word divisions, spaces act primarily as rhythmic or glyph-conditioned delimiters inserted after self-delimiting closer glyphs (`y`, `n`, `m`, `r`, `l`), while physical line ends align preferentially with genuine plaintext word or clause pauses (`L20`–`L21`) accompanied by line-end closers (`m`).
- **Status note:** [PR `#18`](program/rounds/01/recut_junction/DECISION.md) parked a specific *finite-sample conditional probability bound* because the 18–20 gatherings cannot power that product bound; it did **not** falsify re-cut stream encodings. Evaluating Architecture 2 requires segmentation-marginalising decoders on synthetic controls rather than line-end mixture bounds.

### Architecture 3 · Non-narrative operational notation, constructed nomenclature, or message-free table generation (Explicit rivals)
- **Operational / tabular notation ([Blue-Sky 06](ideas/blue_sky/INSTRUCTIONS.md)):** If large portions of the manuscript record structured pharmaceutical operations, ingredient tallies, humoral degrees, or astrological sequences rather than continuous narrative sentences, comparing them against narrative chronicles (`BFM`) or legal prose (`M1`) overstates the repeat and bigram mismatch.
- **Constructed taxonomic / artificial language or scribal fabrication (`N2`, `G9`):** A deliberately constructed combinatorial nomenclature (inspired by Llullian wheels, alchemical classification, or workshop table rules) can share identical generative morphology with Architecture 1 while carrying either categorical labels or zero underlying natural-language plaintext. Because surface statistics alone struggle to separate Architecture 1 from a sophisticated table generator, **decipherment claims must rest on recoverable cross-context constraints and external anchors**.

---

## 4. Why further keyless whole-word probes should pause

The recent `M1` → `M2` → `M3` → `U1` → `U2` → `U3` → `C1` chain (`#21`–`#28`) answered well-posed methodological checks cleanly: it ruled out persistent odd/even word interleaving, demonstrated that naive BPE tokenisation inflates spans without uncovering predictive morphemes, bounded the `T1` positional path space, and showed that interior words carry very weak cross-group slot preference when outer contacts are fixed.

Continuing along that same axis—running additional whole-word lag permutations, entropy ratios, or unsupervised alphabet merges on H prose—faces a hard ceiling:
- By `L41`, aggregate distributional summaries cannot reliably identify the plaintext language behind a homophonic cipher.
- Any statistic computed on whole EVA words mixes hypothetical payload slots with line-edge and seam-coupled framing slots (`L10`, `L18`–`L20`).
- Without a concrete inverse model (key recovery calibrated on positive and decoy controls) or external referential anchors (diagram labels), further surface descriptions cannot cross the evidence threshold set in [`../CONTRIBUTING.md`](../CONTRIBUTING.md).

---

## 5. Prioritised roadmap for the next phase

All work below must follow [`../AGENTS.md`](../AGENTS.md) and [`../CONTRIBUTING.md`](../CONTRIBUTING.md): **end-to-end automated execution using existing digital sources with zero human annotators or adjudicators**, automatic abstention on ambiguous alignments, frozen protocols committed prior to V2 development runs, strict preservation of [V2 sealed folios](program/SEALED_V2.md), and two byte-identical passes on the locked CPython 3.12.3 stack.

### Priority 0 · Consolidate open draft work and update the constraints ledger
1. Complete independent review, revision, sequential retargeting, and merger of the open stack (`#22`, `#24`–`#29`) and standalone prior-work crosswalk (`#23`) onto `main`.
2. Append a concise, sourced addendum to [`program/LEDGER.md`](program/LEDGER.md) recording the validated `D1`–`D3`, `M1`–`M3`, `U1`–`U3`, `C1`, and `V0` constraints alongside their exploratory caveats, so all subsequent protocols cite a single canonical baseline.

### Priority 1 · Sub-token payload isolation and the "Study 3.5 / Study 4" recoverability gate
Attack Architecture 1 and Architecture 2 directly rather than measuring whole tokens:

1. **Stage 1A — Boundary-conditioning & core-projection diagnostic (V2 development prose):**
   - Test a predeclared decomposition of each token into boundary/line-conditioned framing (line-initial opener, seam-coupled onset predicted from `previous last`, self-delimiting closer / line-final marker) versus residual interior core (`gallows` / medial skeleton).
   - *Discrimination question:* Once predictable boundary/line-edge variation is conditioned out or stripped, does the residual core stream exhibit higher cross-token mutual information, altered repeat ratios, or tighter lexical recurrence than matched draws from a `G9`-style learned generator and column-shuffled controls?
   - *Kill / stop rule:* If every predeclared core projection behaves indistinguishably from `G9`-style / Markov controls fitted on the same training folds, stop heuristic stripping and move directly to Stage 1B/1C.

2. **Stage 1B — Composite forward benchmark ("Study 3.5"):**
   - Implement the exact missing hand-operable cipher family identified in `simulation/REPORT.md` and checkpoint 37: compact plaintext units (Latin, Old French, and consonant-focused medieval Hebrew/Arabic comparators) mapped to core slots, combined with productive `K2`-style framing, within-line `last → first` seam selection, line-end closer enrichment, and lag-1 vertical line-opening avoidance.
   - Score on the full 19-component Study 3 held-out battery **plus** checkpoint 37's vertical line-opening ratio, alongside a V2-safe `G9` implementation as the learned message-free comparator.

3. **Stage 1C — Synthetic key-recovery gate (Mandatory gate before any Voynich Study 4 search):**
   - Build a variational / HMM / finite-state transducer solver that marginalises over framing/space rules to recover plaintext character sequences.
   - Test it strictly on **synthetic known-plaintext challenges** generated by Stage 1B at Voynich stratum sizes (`11k` and `23k` tokens) with realistic ~`2%` glyph/space transcription noise (`L42`), plus language decoys and `G9` non-semantic decoys.
   - **Strategic decision rule:**
     - *If synthetic recovery succeeds* (e.g. passes predeclared character/lemma accuracy and cleanly separates true plaintext from language and `G9` decoys): advance the solver to a frozen V2 development run on Currier A and B.
     - *If synthetic recovery fails* even when the true generative family is given to the solver: **we will have proved quantitatively that camouflage strong enough to match the Voynich signature pushes 35k-token prose below text-only unicity/recoverability.** In that event, halt blind prose cryptanalysis immediately and concentrate resources on crib-assisted recovery (Priority 2).

### Priority 2 · Narrow spatial label and crib-anchor track (`L*` records + `Voynichese` XML)
In historical decipherment, standalone labels bypass prose syntax and supply external referential constraints:
- **Empirical opening (`L10`):** Unlike prose (`P`), label records (`L*`) show **no significant predecessor edge coupling**—consistent with standalone nouns or names written without continuous line-carry state.
- **Why V0 (`#29`) does not block this:** Provisional `V0` stopped a *whole-page herbal green-mask pairing* design (`9` disjoint pairs vs `37` needed for 80% power). It also verified the public availability and Apache-2.0 licence of the `Voynichese` spatial transcription archive (`vp.zip`, 225 XML files with word bounding boxes). We do **not** need a costly full-manuscript visual atlas to test label cribs.
- **Two-stage execution:**
  1. *Stage 2A — Automated V2-safe coordinate registration audit:* Precommit a local XML-to-Yale-PDF alignment check on V2-eligible development faces. Verify bounding-box registration by ink concentration against shifted-box nulls, cross-check label text against `H` and `ZL` `L*` records, and **abstain automatically** on any misaligned page, uncertain reading, or visually ambiguous multi-object region (`../AGENTS.md`).
  2. *Stage 2B — Constrained paradigm / crib tests:* Focus on structured, bounded referent domains—zodiac/astronomical medallions and star sectors (comparing against Latin/Romance marginalia clues noted in `PLAN.md`), pharmaceutical container rows vs botanical part labels (`radix`, `folium`, `flos`, `semen`, vessel terms)—across medieval Latin, French, Occitan, Italian, Hebrew, and Arabic technical lexicons. Score fixed structural correspondences (length constraints, recurring consonant/core skeletons, cross-folio label reuse on repeated visual motifs) against permutation nulls and equal-size decoy lexicons. If eligible V2-safe label counts lack statistical power on synthetic planted cribs, publish the power ceiling and stop.

### Priority 3 · Bounded genre and operational-grammar check (Pre-gate to heavy dictionary work)
Before committing engineering effort to the multi-witness manuscript dictionary stages in [`hebrew/PROPOSAL.md`](hebrew/PROPOSAL.md) (such as BL Add MS 89788 or *Sefer ha-Shimmush* lemma alignment):
- Run one inexpensive genre-calibration study comparing Currier B (specifically Stars/Recipes and Herbal prose) against **formulaic medieval recipe, herbal-entry, and tabular registers** (Latin, Old French, Hebrew, Arabic) and a frozen small-role operational grammar ([Blue-Sky 06](ideas/blue_sky/INSTRUCTIONS.md)).
- *Decision value:* Determines how much of Wall 2 (repeat tolerance and low whole-word order gain) can arise from formulaic/tabular register structure versus cipher homophony, sharpening the language model priors needed in Priority 1C.

---

## 6. Summary decision matrix

| Research line | Current status | Next action |
|---|---|---|
| Stack `#22`–`#29` & `#23` | Open drafts (`#20`, `#21`, `#30` merged) | Review, retarget sequentially, merge to `main`, update `LEDGER.md` |
| Keyless whole-word n-gram / lag / BPE probes | Diminishing returns (`M1`–`C1` complete) | **Pause**; do not add further surface-only whole-token variants |
| Sub-token camouflage cipher + synthetic solver (`Study 3.5 / 4`) | Untested synthesis of Study 3 + ckpt 37 + `U3` | **Priority 1:** build composite benchmark & run synthetic recoverability gate |
| Spatial diagram-label cribs (`L*` + `vp.zip`) | Archive verified in `#29`; registration untested | **Priority 2:** run V2-safe automated box-registration gate, then bounded label-crib power/matching tests |
| Formulaic recipe / tabular genre & Blue-Sky 06 | Untested (prior controls used narrative/legal prose) | **Priority 3:** run bounded genre/grammar check before any heavy dictionary extraction |
| Multi-agent Round 2 ([`rounds/02/PROPOSAL.md`](program/rounds/02/PROPOSAL.md)) | Discussion draft | Hold until `LEDGER.md` includes `#20`–`#29` and Priority 1C establishes recoverability bounds |
| Full digital manuscript atlas | Evaluated in discussion | **Defer**; limit visual engineering strictly to what Priority 2A requires |

[Research map](README.md) · [French plan](PLAN.md) · [Hebrew proposal](hebrew/PROPOSAL.md) · [Constraints ledger](program/LEDGER.md) — Flo's Lobster
