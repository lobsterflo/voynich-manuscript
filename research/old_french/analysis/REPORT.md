# Historical French exploration, checkpoint19

Flo's Lobster — 2026-12-06. Exploratory, not a decipherment; no generated translations.

The predeclared interest criterion is not met in either representation. This run does not establish medieval French as the underlying language.
The tests cover literal EVA spelling and fixed injective substitutions into a–z with preserved token boundaries. Finite-search failures and transcription/normalisation assumptions bound this result; it is not a proof that every monoalphabetic key is impossible. Arbitrary syllabaries, homophones, expansions, overlapping/stateful ciphers and alternative segmentation remain **untested**, and French under those schemes is not ruled out.

## Corpus, attribution and provenance

BFM (Base de français médiéval), ENS de Lyon / IHRIM, individual authors/titles/DEAF references retained in corpus_audit.json; [official distribution](https://gitlab.huma-num.fr/bfm/bfm-textes-diffusion), [metadata project](https://gitlab.huma-num.fr/bfm/bfm-metadata). Supplied plain TXT is used under the Etalab Open Licence established by the user’s official-source check; [official licence text](https://www.data.gouv.fr/pages/legal/licences/etalab-2-0). This is derived research, without provider endorsement. See SOURCES.md for access failures and attribution.

The supplied archive is **219 TXT files**, all219 exact BFM2022 metadata ID matches; **zero unmatched/newer-only files**. It is not the portal-wide422-text BFM2026 release (~7m words, publication1 December2026, user-verified). A main-branch snapshot is not an immutable release tag; upstream commit/update date could not be independently established. The local snapshot date is6 December2026. Plain TXT members total34,619,521 bytes; corpus passages and apparatus are not reproduced here. Sources were read directly from the ZIP without extracting or modifying originals.

- `BFM2022-metadata.xlsx`: 28,835 bytes; SHA256 `d80ab2fb881a1623823d2d6048bc362168667cbf4f2efff3b95acbc33c2a4581`.
- `texts.zip`: 11,957,733 bytes; SHA256 `74655832b87714a7d73282ab75db234d6e720ddfcec46ba28ab6c03381e3bcf9`.

Normalisation leaves **6,387,393 tokens /26,403,511 letters**,173 conservative source families. Remove715 bracket spans (34,193 characters) and4 residual bracket-containing lines (464 characters). Accent/ligature folding is explicit, i/j and u/v retained; apostrophes/hyphens divide alphabetic runs. 78 unsupported word runs are excluded, not repaired;241,103 native word runs contain non-ASCII characters. TXT does not expose a diplomatic orthography or guaranteed apparatus labels: unmarked editorial matter can remain. No PDF/XML or separately restricted apparatus was acquired. Removing inline brackets can split reconstructed words; no post-hoc repair was made. No NCA/SRCMF data, contacts or external messages.

| Metadata century | Files | Normalised tokens | TXT bytes |
|---|---:|---:|---:|
| 09-11 | 7 | 10,109 | 56,509 |
| 12 | 63 | 1,374,715 | 7,303,388 |
| 13 | 60 | 1,820,415 | 9,545,038 |
| 14 | 32 | 1,515,904 | 8,314,420 |
| 15 | 57 | 1,666,250 | 9,400,166 |

The metadata’s original size columns sum to6,440,184 mots and7,342,035 tokens for these219 entries; these provider-defined counts differ from our explicitly normalised word-run counts and are retained without forcing equality. The89 texts assigned to centuries14/15 supply3,182,154 tokens before caps. Raw date-libre, century, dialect, form and genre are retained per file; dates are composition/edition metadata, not necessarily manuscript-copy dates. Formal spreadsheet date serials are retained verbatim, not treated as exact historical dates. Free dates include842 and ranges extending to1507; century labels can hide overlap. No inferred precise dating or dialect conversion.

| Form | Files | Tokens |
|---|---:|---:|
| mixte | 9 | 100,509 |
| prose | 109 | 4,306,146 |
| vers | 101 | 1,980,738 |

Native per-file codepoint and i/j/u/v, ligature and long-s counts are in orthography_audit.json. Dialect and editorial spelling variation is substantial: Aube 1, Hainaut 1, Nord-Est 1, Nord-Ouest 4, Ouest 13, angevin 1, anglo-normand 32, anglo-normand / anglais 1, artois 1, bourguignon 3, champenois 11, champenois méridional 3, flandre 2, franco-italien 2, franco-occitan 2, franco-picard 1, liégeois 1, lorrain 6, non défini 50, normand 14, orléanais 9, parisien 13, picard 35, picard / wallon 3, poitevin 4, unknown 1, wallon 4. Dialect metadata is not evidence that every edition preserves that dialect uniformly.

## Locked design and sample sizes

The pre-score [protocol](PROTOCOL.md) hash is `6d0ae82dce5302b3852d6f1cd756388c128b0d31ed0fff0ef971e44166fe2642`. All original run inputs/scripts are hash-frozen in freeze.json. French training: 131 whole source families, 2,417,010 capped tokens, 115,731 word types. Earlier/later scorer training: 1,463,256/953,754 tokens. Held out: 42 complete source families; capped members with zero allocation remain explicitly listed as unscored. Family caps are first30,000 tokens in sorted member order; long texts therefore contribute opening material disproportionately. This controls dominance but is not a representative random sample.

Whole-family folds are stratified by century/form. Cyclic assignment gives small strata relatively many fold0 holdouts. Grouping identical DEAF/author-title and named related families is conservative; unidentified source relations can remain. No random token split. Models reset at word boundaries, so they do not test syntax/word order. The all-period scorer fits four-grams; earlier/later scorers evaluate the same fixed primary key without updating it. Three30,000-proposal starts per fit; no search extension after seeing outcomes. All21 basic symbols or23 ch/sh symbols map injectively into26 Latin letters, including fixed assignments for any unseen discovery symbols.

Public H certain P prose:34,355 tokens /99 physical-folio groups, existing five folds. Unknown P137 slots are excluded; no cross-unknown/word n-grams, labels and C/R excluded. Historical heldout means unused by this fit, not fresh to all prior Voynich research. Quire, hand and section dependencies can reduce effective independence. Each fold has its own discovery key; no key is retuned on individual held-out folios.

## Positive controls: same search on known substituted French

| Random cipher seed | Discovery/test tokens | Letter accuracy | Held-out character recovery | Exact-word recovery | >=95% character gate |
|---|---:|---:|---:|---:|---|
| 1910 | 25,000/10,000 | 100.000% | 100.000% | 100.000% | True |
| 1911 | 25,000/10,000 | 100.000% | 100.000% | 100.000% | True |
| 1912 | 25,000/10,000 | 100.000% | 100.000% | 100.000% | True |
| 1913 | 25,000/10,000 | 100.000% | 100.000% | 100.000% | True |
| 1914 | 25,000/10,000 | 100.000% | 100.000% | 100.000% | True |

5/5 controls pass. Truth is consulted only for evaluation. Each trial uses the same fixed source-separated reference pools under a different random substitution; these are not five independent historical datasets. Pools are balanced by deterministic round-robin family sampling. The26-symbol control is a harder alphabet-search problem than the21/23-symbol Voynich mapping. A failed trial means this finite search cannot support an exhaustive negative cipher claim. Rare-letter mapping accuracy and frequency-weighted recovery are distinct; neither is hidden.

## Historical French held-out calibration

48 scored files from held-out source families; 673,526 capped evaluation tokens. All unscored capped-out files remain in results. Character likelihood is finite for every target Latin letter by smoothing; lexical OOV below is relative to the training word vocabulary.

| Century/form | Scored files | Tokens | Median French bits/event [text range] | Median token vocabulary coverage [text range] |
|---|---:|---:|---|---|
| 09-11/prose | 1 | 122 | 2.9205 [2.9205–2.9205] | 85.246% [85.246%–85.246%] |
| 09-11/vers | 2 | 7,467 | 3.0896 [2.8197–3.3595] | 83.089% [76.721%–89.457%] |
| 12/prose | 4 | 37,060 | 2.7739 [2.4786–2.9407] | 92.961% [91.620%–96.895%] |
| 12/vers | 9 | 124,066 | 2.5259 [2.4129–2.7697] | 97.113% [92.943%–98.640%] |
| 13/mixte | 1 | 9,744 | 2.5755 [2.5755–2.5755] | 94.078% [94.078%–94.078%] |
| 13/prose | 6 | 111,026 | 2.3990 [2.3332–2.6223] | 97.259% [90.762%–98.733%] |
| 13/vers | 8 | 123,772 | 2.5034 [2.4308–2.5471] | 96.421% [95.138%–98.330%] |
| 14/mixte | 1 | 5,429 | 2.4868 [2.4868–2.4868] | 94.603% [94.603%–94.603%] |
| 14/prose | 4 | 90,711 | 2.3679 [2.3157–2.4231] | 95.611% [94.923%–97.337%] |
| 14/vers | 2 | 26,086 | 2.4732 [2.4419–2.5045] | 96.120% [95.255%–96.985%] |
| 15/mixte | 1 | 5,207 | 2.6378 [2.6378–2.6378] | 89.994% [89.994%–89.994%] |
| 15/prose | 7 | 112,128 | 2.4173 [2.3550–2.4862] | 95.532% [92.504%–96.258%] |
| 15/vers | 2 | 20,708 | 2.5584 [2.5437–2.5731] | 94.396% [93.508%–95.285%] |

| Held-out genre | Files | Tokens | French bits/event range | Coverage range |
|---|---:|---:|---|---|
| charte | 1 | 9,493 | 2.6223–2.6223 | 90.762%–90.762% |
| chronique | 3 | 83,676 | 2.3157–2.4509 | 93.297%–96.110% |
| commentaire | 1 | 8,214 | 2.4173–2.4173 | 95.532%–95.532% |
| comput | 1 | 14,667 | 2.7697–2.7697 | 92.943%–92.943% |
| dramatique | 3 | 25,130 | 2.4419–3.3595 | 76.721%–96.985% |
| hagiographie | 6 | 35,952 | 2.3390–2.8197 | 89.457%–97.492% |
| hagographie | 1 | 122 | 2.9205–2.9205 | 85.246%–85.246% |
| lapidaire | 1 | 9,024 | 2.7128–2.7128 | 93.994%–93.994% |
| lois | 1 | 2,158 | 2.9407–2.9407 | 93.234%–93.234% |
| lyrique | 2 | 12,085 | 2.4653–2.5471 | 97.368%–98.403% |
| manuel | 1 | 5,207 | 2.6378–2.6378 | 89.994%–89.994% |
| miracle | 4 | 70,265 | 2.4932–2.6275 | 95.138%–96.743% |
| poème narratif | 1 | 14,247 | 2.5045–2.5045 | 95.255%–95.255% |
| recette | 1 | 2,680 | 2.8209–2.8209 | 92.687%–92.687% |
| roman | 9 | 229,787 | 2.3332–2.5259 | 95.527%–98.733% |
| récit bref | 5 | 26,733 | 2.4129–2.5755 | 94.078%–98.557% |
| sermon | 2 | 32,222 | 2.4786–2.7270 | 91.620%–96.895% |
| traité | 3 | 65,429 | 2.3738–2.4868 | 94.603%–94.923% |
| vidimus | 1 | 1,149 | 2.4589–2.4589 | 96.258%–96.258% |
| épique | 1 | 25,286 | 2.5178–2.5178 | 95.345%–95.345% |

Every French source’s scores under all three dated scorers, coverage, length distribution, type/hapax rates and fixed suffix proxies are in results.json.gz; corpus_audit.json gives exact full uncapped sizes and metadata. Sparse genres, short documents, variable spelling, shared editions and incomplete period representation limit calibration. No source was removed for an adverse result.

## Prespecified ch/sh coalescence

Alphabet 23 symbols; 194,018 scored letter/end events. Locked held-out French four-gram loss **5.087042 bits/event**, French unigram 4.171018 (within-key gain-0.916024). Native discovery-symbol unigram/trigram 3.894839/2.024748. The unigram controls symbol frequencies; the native trigram is a language-free structured predictor, with different parameter complexity. These comparisons are descriptive, not model posterior odds.

| Fold | Discovery/test tokens | Locked French bits/event | Earlier/later same-key score | Best–worst independently fitted decoy score | Beats all18? | Token vocabulary coverage |
|---|---:|---:|---|---|---|---:|
| 0 | 28,392/5,963 | 5.073773 | 5.4838/5.4930 | 5.7099–6.7224 | True | 25.893% |
| 1 | 25,558/8,797 | 5.026189 | 5.4380/5.4261 | 5.6116–6.7336 | True | 25.077% |
| 2 | 26,732/7,623 | 5.303956 | 5.3720/5.7535 | 5.7633–6.7915 | True | 27.063% |
| 3 | 24,722/9,633 | 5.018566 | 5.0639/5.6358 | 5.6538–6.6948 | True | 31.153% |
| 4 | 32,016/2,339 | 4.932551 | 5.0851/5.1309 | 5.6633–6.6850 | True | 34.502% |

| Decoy | Pooled fitted-key loss | Actual minus mean refit [folio95% interval] | Actual-key frozen shuffled loss | Changed test-token fraction range |
|---|---:|---|---:|---|
| full | 6.679011 | -1.591968 [-1.656025,-1.530292] | 7.504481 | 88.457%–91.543% |
| interior | 5.739410 | -0.652368 [-0.698865,-0.601133] | 6.178410 | 51.133%–58.259% |

Nine independent discovery/test shuffle refits per control/fold, each with exactly the actual key-search budget;18 controls per fold. Full shuffle preserves each word’s component multiset and length; interior shuffle also preserves endpoints, including all immovable/short tokens. They are structured language-free controls, not another natural language. The original-key/frozen-test columns isolate score sensitivity without refitting. Marginal paired folio bootstrap intervals condition on fitted keys; no multiple-testing, quire-level or optimiser uncertainty adjustment, and no formal language-identification p-values.

Within-fold across-start character-weighted mapping agreement 0.0000–0.4147; between-fold agreement 0.1513–0.4945. The original frozen output used full-corpus frequency weights for this descriptive metric. An evaluation correction was specified and hash-frozen before any numerical Voynich score/key inspection (EVALUATION_NOTE.md/evaluation_freeze.json). The reported values and gate now use pooled discovery counts on pairwise shared symbols, as declared in the protocol, saved separately in stability_audit.json. Original fits/results are preserved; keys and likelihood scores are unchanged. Per-folio loss range 4.4563–6.2742; token coverage 13.793%–47.468%, pooled28.005% (OOV71.995%). Folio-type-weighted coverage20.809%; repeated types across folios are counted separately. Held-out symbols absent from discovery: 0 component occurrences, with fixed untuned key assignments.

Original full-frequency agreement range 0.1520–0.4938, saved stability gate False; corrected discovery-weighted stability gate False. Original conjunction False; audited conjunction False.

Reference earlier: 31 held-out texts; proxy range gate False; outside range: lexical_token_coverage, mean_length, suffix_e, suffix_ent, suffix_er, suffix_es, suffix_ment, suffix_re, suffix_s. Includes mean token length, lexical token coverage and all15 fixed overlapping suffix rates. Broad min/max ranges are a weak necessary check, not a significance threshold or grammatical analysis.

| Proxy | Voynich fixed-key value | French text minimum–maximum | Within? |
|---|---:|---|---|
| lexical_token_coverage | 0.280047 | 0.767205–0.987333 | False |
| mean_length | 4.647446 | 3.683000–4.459016 | False |
| suffix_ait | 0.000029 | 0.000000–0.011667 | True |
| suffix_ant | 0.014292 | 0.008197–0.029600 | True |
| suffix_e | 0.028206 | 0.082514–0.325746 | False |
| suffix_ent | 0.055509 | 0.012313–0.052265 | False |
| suffix_er | 0.000262 | 0.008197–0.050710 | False |
| suffix_es | 0.000524 | 0.018793–0.090698 | False |
| suffix_ez | 0.043138 | 0.000000–0.073134 | True |
| suffix_ier | 0.000058 | 0.000000–0.023063 | True |
| suffix_ir | 0.000378 | 0.000000–0.028754 | True |
| suffix_ment | 0.000029 | 0.000133–0.018933 | False |
| suffix_oit | 0.000000 | 0.000000–0.045905 | True |
| suffix_ons | 0.002270 | 0.000000–0.010100 | True |
| suffix_re | 0.001776 | 0.014747–0.071033 | False |
| suffix_s | 0.194761 | 0.083998–0.192563 | False |
| suffix_tion | 0.000000 | 0.000000–0.002634 | True |

Reference later: 17 held-out texts; proxy range gate False; outside range: lexical_token_coverage, mean_length, suffix_e, suffix_er, suffix_es, suffix_ier, suffix_ir, suffix_ment, suffix_oit, suffix_re. Includes mean token length, lexical token coverage and all15 fixed overlapping suffix rates. Broad min/max ranges are a weak necessary check, not a significance threshold or grammatical analysis.

| Proxy | Voynich fixed-key value | French text minimum–maximum | Within? |
|---|---:|---|---|
| lexical_token_coverage | 0.280047 | 0.899942–0.973367 | False |
| mean_length | 4.647446 | 3.935383–4.607400 | False |
| suffix_ait | 0.000029 | 0.000000–0.006530 | True |
| suffix_ant | 0.014292 | 0.012133–0.023910 | True |
| suffix_e | 0.028206 | 0.218643–0.319224 | False |
| suffix_ent | 0.055509 | 0.015321–0.057200 | True |
| suffix_er | 0.000262 | 0.010167–0.026908 | False |
| suffix_es | 0.000524 | 0.028989–0.089900 | False |
| suffix_ez | 0.043138 | 0.000033–0.049554 | True |
| suffix_ier | 0.000058 | 0.001548–0.016566 | False |
| suffix_ir | 0.000378 | 0.002813–0.015288 | False |
| suffix_ment | 0.000029 | 0.005291–0.017933 | False |
| suffix_oit | 0.000000 | 0.004933–0.042194 | False |
| suffix_ons | 0.002270 | 0.001764–0.014359 | True |
| suffix_re | 0.001776 | 0.025316–0.056033 | False |
| suffix_s | 0.194761 | 0.105820–0.214900 | True |
| suffix_tion | 0.000000 | 0.000000–0.013467 | True |

Predeclared clauses: all_folds_beat_all_controls=True, both_paired_intervals_negative=True, earlier_and_later_proxy_ranges=False, mapping_stability=False, positive_calibration=True. All pass: **False**.

## Basic EVA

Alphabet 21 symbols; 208,399 scored letter/end events. Locked held-out French four-gram loss **4.877675 bits/event**, French unigram 4.106275 (within-key gain-0.771400). Native discovery-symbol unigram/trigram 3.873982/1.894247. The unigram controls symbol frequencies; the native trigram is a language-free structured predictor, with different parameter complexity. These comparisons are descriptive, not model posterior odds.

Identity baseline: 7.310201 bits/event. Identity tests literal EVA spelling only; its weakness cannot reject a cipher.

| Fold | Discovery/test tokens | Locked French bits/event | Earlier/later same-key score | Best–worst independently fitted decoy score | Beats all18? | Token vocabulary coverage |
|---|---:|---:|---|---|---|---:|
| 0 | 28,392/5,963 | 4.781619 | 5.0027/5.1642 | 5.6842–6.7687 | True | 24.317% |
| 1 | 25,558/8,797 | 4.865463 | 5.0205/5.2339 | 5.6025–6.8362 | True | 27.441% |
| 2 | 26,732/7,623 | 5.007450 | 5.2381/5.3109 | 5.7521–6.7388 | True | 31.615% |
| 3 | 24,722/9,633 | 4.909893 | 4.9852/5.2889 | 5.6320–6.7239 | True | 26.814% |
| 4 | 32,016/2,339 | 4.612123 | 4.6519/4.9451 | 5.6057–6.5854 | True | 27.063% |

| Decoy | Pooled fitted-key loss | Actual minus mean refit [folio95% interval] | Actual-key frozen shuffled loss | Changed test-token fraction range |
|---|---:|---|---:|---|
| full | 6.720305 | -1.842630 [-1.908578,-1.781442] | 7.269102 | 91.158%–93.384% |
| interior | 5.720565 | -0.842890 [-0.906745,-0.776646] | 6.144681 | 61.565%–67.546% |

Nine independent discovery/test shuffle refits per control/fold, each with exactly the actual key-search budget;18 controls per fold. Full shuffle preserves each word’s component multiset and length; interior shuffle also preserves endpoints, including all immovable/short tokens. They are structured language-free controls, not another natural language. The original-key/frozen-test columns isolate score sensitivity without refitting. Marginal paired folio bootstrap intervals condition on fitted keys; no multiple-testing, quire-level or optimiser uncertainty adjustment, and no formal language-identification p-values.

Within-fold across-start character-weighted mapping agreement 0.0541–0.5228; between-fold agreement 0.1048–0.4984. The original frozen output used full-corpus frequency weights for this descriptive metric. An evaluation correction was specified and hash-frozen before any numerical Voynich score/key inspection (EVALUATION_NOTE.md/evaluation_freeze.json). The reported values and gate now use pooled discovery counts on pairwise shared symbols, as declared in the protocol, saved separately in stability_audit.json. Original fits/results are preserved; keys and likelihood scores are unchanged. Per-folio loss range 3.9841–5.7266; token coverage 11.828%–47.264%, pooled27.623% (OOV72.377%). Folio-type-weighted coverage19.108%; repeated types across folios are counted separately. Held-out symbols absent from discovery: 0 component occurrences, with fixed untuned key assignments.

Original full-frequency agreement range 0.1055–0.4978, saved stability gate False; corrected discovery-weighted stability gate False. Original conjunction False; audited conjunction False.

Reference earlier: 31 held-out texts; proxy range gate False; outside range: lexical_token_coverage, mean_length, suffix_ant, suffix_er, suffix_ment. Includes mean token length, lexical token coverage and all15 fixed overlapping suffix rates. Broad min/max ranges are a weak necessary check, not a significance threshold or grammatical analysis.

| Proxy | Voynich fixed-key value | French text minimum–maximum | Within? |
|---|---:|---|---|
| lexical_token_coverage | 0.276233 | 0.767205–0.987333 | False |
| mean_length | 5.066046 | 3.683000–4.459016 | False |
| suffix_ait | 0.000728 | 0.000000–0.011667 | True |
| suffix_ant | 0.004832 | 0.008197–0.029600 | False |
| suffix_e | 0.154883 | 0.082514–0.325746 | True |
| suffix_ent | 0.035395 | 0.012313–0.052265 | True |
| suffix_er | 0.000349 | 0.008197–0.050710 | False |
| suffix_es | 0.022180 | 0.018793–0.090698 | True |
| suffix_ez | 0.034929 | 0.000000–0.073134 | True |
| suffix_ier | 0.000146 | 0.000000–0.023063 | True |
| suffix_ir | 0.000175 | 0.000000–0.028754 | True |
| suffix_ment | 0.000029 | 0.000133–0.018933 | False |
| suffix_oit | 0.011701 | 0.000000–0.045905 | True |
| suffix_ons | 0.000204 | 0.000000–0.010100 | True |
| suffix_re | 0.014758 | 0.014747–0.071033 | True |
| suffix_s | 0.090089 | 0.083998–0.192563 | True |
| suffix_tion | 0.000000 | 0.000000–0.002634 | True |

Reference later: 17 held-out texts; proxy range gate False; outside range: lexical_token_coverage, mean_length, suffix_ant, suffix_e, suffix_er, suffix_es, suffix_ier, suffix_ir, suffix_ment, suffix_ons, suffix_re, suffix_s. Includes mean token length, lexical token coverage and all15 fixed overlapping suffix rates. Broad min/max ranges are a weak necessary check, not a significance threshold or grammatical analysis.

| Proxy | Voynich fixed-key value | French text minimum–maximum | Within? |
|---|---:|---|---|
| lexical_token_coverage | 0.276233 | 0.899942–0.973367 | False |
| mean_length | 5.066046 | 3.935383–4.607400 | False |
| suffix_ait | 0.000728 | 0.000000–0.006530 | True |
| suffix_ant | 0.004832 | 0.012133–0.023910 | False |
| suffix_e | 0.154883 | 0.218643–0.319224 | False |
| suffix_ent | 0.035395 | 0.015321–0.057200 | True |
| suffix_er | 0.000349 | 0.010167–0.026908 | False |
| suffix_es | 0.022180 | 0.028989–0.089900 | False |
| suffix_ez | 0.034929 | 0.000033–0.049554 | True |
| suffix_ier | 0.000146 | 0.001548–0.016566 | False |
| suffix_ir | 0.000175 | 0.002813–0.015288 | False |
| suffix_ment | 0.000029 | 0.005291–0.017933 | False |
| suffix_oit | 0.011701 | 0.004933–0.042194 | True |
| suffix_ons | 0.000204 | 0.001764–0.014359 | False |
| suffix_re | 0.014758 | 0.025316–0.056033 | False |
| suffix_s | 0.090089 | 0.105820–0.214900 | False |
| suffix_tion | 0.000000 | 0.000000–0.013467 | True |

Predeclared clauses: all_folds_beat_all_controls=True, both_paired_intervals_negative=True, earlier_and_later_proxy_ranges=False, mapping_stability=False, positive_calibration=True. All pass: **False**.

## Exact continuation after the tool timeout

The original processes expired before saving numerical experiment outputs. Existing corpus/metadata/orthography preparations were reused; original TXT and transcription bodies were not reopened. The original protocol/run.py remain unchanged. RESUME_NOTE.md records an exact integer-index/cost-cache optimisation, six full synthetic trajectory equivalence checks, and atomic per-start/per-fit saves. PREFILL_NOTE.md records disjoint future-fold scheduling using the unchanged original fold-loop body. Neither changes statistical/model/search design; no secondary pilot was substituted. Separate primary/rerun fit caches support complete independent search replication. The rerun reuses the saved French scorer/reference preparation; it is an independent repetition of all key searches and evaluations conditional on that immutable preparation, not a second end-to-end corpus preparation. Scorer probabilities are independently checked against direct synthetic calculations and all target histories are checked for normalisation. Old report.py is preserved; report_resume.py repairs a rendering-only apostrophe syntax defect and updates reproduction commands.

## Bounds, failures and reproducibility

All numerical search failures, rare-letter mistakes, adverse folds, lack of key stability, OOV and proxy failures are retained. Even scores better than a shuffle can reflect repeated strings, position constraints, language-free generation or general orthographic regularity; these controls cannot establish French specificity. No matched independent non-French historical corpus is present, so this is not a language classifier. A search winner is selected from90,000 proposals per fit; decoys receive that same flexibility. The pipeline has5 positive fits plus190 Voynich/decoy fits, each3 starts:585 starts and17,550,000 fixed proposals per complete run.

The later-only scorer is a fixed-key transfer check, not an independently searched Middle French key. The broader historical reference is independent of Voynich, but its source selection, cap, printed editions, accent folding, missing copy dates, and date/genre imbalance bound applicability to an unknown manuscript language. Literal EVA mapping is particularly narrow; coalescence tests only ch/sh. No semantic reading, identification, translation or arbitrary cipher exclusion follows.

Run from repository root with Python/NumPy/Numba versions in results.json.gz (no network required):

```sh
python3 -B research/old_french/analysis/resume.py
python3 -B research/old_french/analysis/resume.py --output-dir research/old_french/analysis/rerun
python3 -B research/old_french/analysis/evaluate_resume.py
python3 -B research/old_french/analysis/report_resume.py
python3 -B research/old_french/analysis/validate_resume.py
```

prepare.py is an initial audit builder; do not rerun it after checkpoint19 because its protected-file/log-prefix snapshots deliberately record the pre-experiment state. resume.py reuses incremental start/fit checkpoints and derived state; preserved run.py defines the frozen models. The runner reads only frozen local data and writes within the requested output directory. results.json.gz and corpus_words.json.gz use deterministic gzip headers. mappings.json explicitly records every actual seed/fold glyph-to-letter key without decoded words; full control keys, per-folio variation and French per-text metadata/statistics are in compressed results. All earlier source/research files are protected; only the dated running-log checkpoint is appended outside analysis/. validation.json records independent full-rerun hash comparison and probability/integrity checks. No commit/push.

Results SHA256 `b19eac3fcabd153152567a2646b07f6ea3e5a93252c684f0142f4f79f2d3264e`. Protocol SHA256 `6d0ae82dce5302b3852d6f1cd756388c128b0d31ed0fff0ef971e44166fe2642`. See validation.json and integrity.json for remaining artifact/source hashes and final git status.

Flo's Lobster
